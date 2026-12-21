//! `eden raphael ingest --vault <vault> --archive <archive> --endpoint <C3 base URL>` (D018 §2, C2 0.2.0).
//!
//! Distils archived chats and inbox captures through the C3 alias `curator` into notes, writes them in
//! place, links them inline, moves each distilled capture to `90-archive/inbox/`, writes the run's ingest list
//! and commits the run as one Git commit.
//!
//! What has been ingested is derived from the vault, never kept in a status file: a chat note carries the
//! archive path of its chat (`chat`) and the chat's `updated` time (`chat_updated`). A chat with no note, or
//! whose archive copy is newer, is ingested again. A capture is pending while it sits in `00-inbox/`.
//!
//! Not yet: updating decisions and lessons from a chat (D018 §2, third bullet).

use std::collections::{BTreeSet, HashMap};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};
use std::time::{Duration, SystemTime, UNIX_EPOCH};

use regex::Regex;
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use yaml_serde::{Mapping, Value as Yaml};

use super::archive::read_archived;
use super::import::iso;
use super::link::Linker;
use super::note;
use super::walk;

/// The C3 alias ingest asks for. `EDEN_C3_CURATOR` names the model it maps to; unset, the alias itself is sent.
const ALIAS: &str = "curator";
/// shortcut: a transcript longer than this keeps its first and last halves; split long chats when a vault needs it.
const MAX_CHARS: usize = 24_000;
const SKIP: [&str; 3] = ["_templates", "private", ".git"];

#[derive(Deserialize)]
struct Distilled {
    #[serde(default)]
    title: String,
    #[serde(default)]
    brief: String,
    #[serde(default)]
    topic: String,
    #[serde(default)]
    terms: Vec<Term>,
}

#[derive(Deserialize)]
struct Term {
    name: String,
    #[serde(default)]
    aliases: Vec<String>,
    #[serde(default)]
    definition: String,
}

#[derive(Serialize)]
struct Entry {
    path: String,
    title: String,
    brief: String,
    change: &'static str,
}

/// What the vault already holds, read once at the start of a run.
struct Vault {
    root: PathBuf,
    /// Lowercased note name or alias → vault-relative path.
    by_name: HashMap<String, String>,
    /// (name, aliases) of every note, for the linker.
    linkable: Vec<(String, Vec<String>)>,
    /// Archive path of a chat → (chat note path, `chat_updated`).
    chats: HashMap<String, (String, String)>,
    topics: Vec<String>,
}

enum Job {
    Chat { rel: String, text: String },
    Capture { rel: String },
}

pub fn run(vault: &Path, archive: &Path, endpoint: &str) -> Result<ExitCode, String> {
    if !vault.join(".git").exists() {
        return Err(format!(
            "{} is not a Git repository; ingest commits each run so it can be undone",
            vault.display()
        ));
    }
    let mut v = scan(vault)?;
    let jobs = pending(&v, archive)?;
    if jobs.is_empty() {
        println!("nothing to ingest");
        return Ok(ExitCode::SUCCESS);
    }
    let now = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |d| d.as_secs());
    let run_id = format!(
        "{}{:02}",
        iso(now, "Z")
            .trim_end_matches('Z')
            .replace(['-', ':'], "")
            .replace('T', "-"),
        now % 60
    );
    let agent: ureq::Agent = ureq::Agent::config_builder()
        .timeout_global(Some(Duration::from_secs(600)))
        .build()
        .into();

    let mut entries: Vec<Entry> = Vec::new();
    let mut written: BTreeSet<String> = BTreeSet::new();
    let mut moved: Vec<(String, String)> = Vec::new();
    let (mut failed, mut waiting) = (Vec::new(), 0);
    let total = jobs.len();
    for (i, job) in jobs.into_iter().enumerate() {
        let (label, prompt, title_hint) = match &job {
            Job::Chat { rel, text } => (
                rel.clone(),
                transcript(text),
                header(text)["title"].as_str().unwrap_or("").to_string(),
            ),
            Job::Capture { rel } => {
                let raw = note::normalize(
                    &fs::read_to_string(vault.join(rel)).map_err(|e| e.to_string())?,
                );
                let body = note::split(&raw)
                    .map(|(_, b)| b.to_string())
                    .unwrap_or(raw.clone());
                (
                    rel.clone(),
                    format!("A capture from the owner's inbox:\n\n{body}"),
                    stem(rel),
                )
            }
        };
        let distilled = match ask(&agent, endpoint, &prompt, &v.topics) {
            Ok(d) => d,
            Err(Ask::Unreachable(e)) => {
                waiting = total - i;
                eprintln!("C3 endpoint unreachable ({e}); {waiting} item(s) wait for the next run");
                break;
            }
            Err(Ask::Bad(e)) => {
                failed.push(format!("{label}: {e}"));
                continue;
            }
        };
        let title = clean_name(if distilled.title.trim().is_empty() {
            &title_hint
        } else {
            &distilled.title
        });
        let title = if title.is_empty() {
            "Untitled".to_string()
        } else {
            title
        };
        let brief = distilled.brief.trim().to_string();
        let topic = topic_folder(&v, &distilled.topic);
        match job {
            Job::Chat { rel, text } => {
                let h = header(&text);
                let date = h["started"]
                    .as_str()
                    .unwrap_or("")
                    .get(..10)
                    .unwrap_or("undated")
                    .to_string();
                let (path, change) = match v.chats.get(&rel) {
                    Some((path, _)) => (path.clone(), "changed"),
                    None => (
                        unique(&v, &format!("60-journal/chats/{date} {title}")),
                        "created",
                    ),
                };
                let name = stem(&path);
                let terms = terms(
                    &mut v,
                    &distilled.terms,
                    &topic,
                    &name,
                    h["source"].as_str().unwrap_or("manual"),
                    &mut entries,
                    &mut written,
                )?;
                let mut front = base_front(
                    "chat",
                    h["source"].as_str().unwrap_or("manual"),
                    &captured(h["started"].as_str().unwrap_or("")),
                    "chat",
                );
                front.insert(s("chat"), s(&rel));
                front.insert(s("chat_updated"), s(h["updated"].as_str().unwrap_or("")));
                let body = format!(
                    "# {title}\n\n**Transcript:** `{rel}` in the archive repository.\n\n## Brief\n\n{brief}\n{}",
                    term_list(&terms)
                );
                put(&v.root, &path, &note::join(&front, &body))?;
                v.chats.insert(rel, (path.clone(), String::new()));
                v.remember(&name, &[], &path);
                record(&mut entries, &mut written, &path, &title, &brief, change);
            }
            Job::Capture { rel } => {
                let raw = note::normalize(
                    &fs::read_to_string(vault.join(&rel)).map_err(|e| e.to_string())?,
                );
                let old = note::split(&raw)
                    .ok()
                    .and_then(|(f, _)| f)
                    .unwrap_or_default();
                let source = old
                    .get("source")
                    .and_then(Yaml::as_str)
                    .unwrap_or("manual")
                    .to_string();
                let when = old
                    .get("captured")
                    .and_then(Yaml::as_str)
                    .map_or_else(|| iso(now, "Z"), str::to_owned);
                let own = stem(&rel).to_lowercase();
                if v.by_name.get(&own) == Some(&rel) {
                    v.by_name.remove(&own); // the capture itself is moving, not a name clash
                }
                let archived = unique(&v, &format!("90-archive/inbox/{}", stem(&rel)));
                v.remember(&stem(&archived), &[], &archived);
                let base = if topic.is_empty() {
                    "10-notes".to_string()
                } else {
                    format!("10-notes/{topic}")
                };
                let path = unique(&v, &format!("{base}/{title}"));
                let name = stem(&path);
                let terms = terms(
                    &mut v,
                    &distilled.terms,
                    &topic,
                    &name,
                    &source,
                    &mut entries,
                    &mut written,
                )?;
                let body = format!(
                    "# {title}\n\n{brief}\n\n**Capture:** [[{}]]\n{}",
                    stem(&archived),
                    term_list(&terms)
                );
                put(
                    &v.root,
                    &path,
                    &note::join(&base_front("note", &source, &when, "capture"), &body),
                )?;
                v.remember(&name, &[], &path);
                record(&mut entries, &mut written, &path, &title, &brief, "created");
                move_file(&v.root, &rel, &archived)?;
                moved.push((rel, archived));
            }
        }
    }

    // Inline links in the prose of every note this run created, against every note the vault now holds.
    // The link lists at the bottom (Terms, Mentioned in) are left as they are.
    let linker = Linker::new(&v.linkable);
    let mut links = 0;
    for e in entries.iter().filter(|e| e.change == "created") {
        let text = fs::read_to_string(v.root.join(&e.path)).map_err(|e| e.to_string())?;
        let (_, body) = note::split(&text).map_err(|err| format!("{}: {err}", e.path))?;
        let head = &text[..text.len() - body.len()];
        let cut = ["\n## Terms\n", "\n## Mentioned in\n"]
            .iter()
            .filter_map(|h| body.find(h))
            .min()
            .unwrap_or(body.len());
        let (prose, lists) = body.split_at(cut);
        let (linked, n) = linker.link(prose, &stem(&e.path));
        if n > 0 {
            fs::write(v.root.join(&e.path), format!("{head}{linked}{lists}"))
                .map_err(|e| e.to_string())?;
            links += n;
        }
    }

    if !entries.is_empty() {
        let list = format!("_system/ingest-{run_id}.json");
        let json = serde_json::to_string_pretty(&json!({ "run": run_id, "notes": entries }))
            .map_err(|e| e.to_string())?;
        fs::create_dir_all(v.root.join("_system")).map_err(|e| e.to_string())?;
        fs::write(v.root.join(&list), json + "\n").map_err(|e| e.to_string())?;
        let mut paths: Vec<String> = written.iter().cloned().collect();
        paths.push(list);
        for (from, to) in &moved {
            paths.push(from.clone());
            paths.push(to.clone());
        }
        commit(
            &v.root,
            &paths,
            &format!(
                "ingest {run_id}: {} created, {} changed",
                entries.iter().filter(|e| e.change == "created").count(),
                entries.iter().filter(|e| e.change == "changed").count()
            ),
        )?;
    }
    println!(
        "ingest {run_id}: {} notes created or changed, {} captures archived, {links} inline links; {waiting} waiting, {} failed",
        entries.len(),
        moved.len(),
        failed.len()
    );
    for f in &failed {
        eprintln!("not ingested: {f}");
    }
    Ok(if failed.is_empty() {
        ExitCode::SUCCESS
    } else {
        ExitCode::FAILURE
    })
}

impl Vault {
    fn remember(&mut self, name: &str, aliases: &[String], path: &str) {
        self.by_name.insert(name.to_lowercase(), path.to_string());
        for a in aliases {
            self.by_name
                .entry(a.to_lowercase())
                .or_insert_with(|| path.to_string());
        }
        self.linkable.push((name.to_string(), aliases.to_vec()));
    }
}

fn scan(root: &Path) -> Result<Vault, String> {
    let mut v = Vault {
        root: root.to_path_buf(),
        by_name: HashMap::new(),
        linkable: Vec::new(),
        chats: HashMap::new(),
        topics: Vec::new(),
    };
    let (files, _) = walk(root)?;
    for (rel, path) in files {
        if !rel.ends_with(".md") || SKIP.contains(&rel.split('/').next().unwrap_or("")) {
            continue;
        }
        let text = note::normalize(&fs::read_to_string(&path).map_err(|e| e.to_string())?);
        let front = note::split(&text)
            .ok()
            .and_then(|(f, _)| f)
            .unwrap_or_default();
        let aliases = list(front.get("aliases"));
        if let Some(chat) = front.get("chat").and_then(Yaml::as_str) {
            let updated = front
                .get("chat_updated")
                .and_then(Yaml::as_str)
                .unwrap_or("");
            v.chats
                .insert(chat.to_string(), (rel.clone(), updated.to_string()));
        }
        v.remember(&stem(&rel), &aliases, &rel);
    }
    if let Ok(dirs) = fs::read_dir(root.join("10-notes")) {
        for d in dirs.flatten() {
            let name = d.file_name().to_string_lossy().into_owned();
            if d.path().is_dir() && !name.starts_with(['_', '.']) {
                v.topics.push(name);
            }
        }
    }
    v.topics.sort();
    Ok(v)
}

/// Archived chats with no note or a newer copy, then every capture in `00-inbox/`.
fn pending(v: &Vault, archive: &Path) -> Result<Vec<Job>, String> {
    let mut jobs = Vec::new();
    if archive.is_dir() {
        let (files, _) = walk(archive)?;
        for (rel, path) in files {
            if !rel.ends_with(".jsonl.zst") {
                continue;
            }
            let text = read_archived(&path)?;
            let updated = header(&text)["updated"].as_str().unwrap_or("").to_string();
            if v.chats.get(&rel).is_some_and(|(_, seen)| *seen == updated) {
                continue;
            }
            jobs.push(Job::Chat { rel, text });
        }
    } else {
        return Err(format!("{} is not a folder", archive.display()));
    }
    let (files, _) = walk(&v.root)?;
    for (rel, _) in files {
        if rel.starts_with("00-inbox/") && rel.ends_with(".md") {
            jobs.push(Job::Capture { rel });
        }
    }
    Ok(jobs)
}

enum Ask {
    Unreachable(String),
    Bad(String),
}

fn ask(
    agent: &ureq::Agent,
    endpoint: &str,
    content: &str,
    topics: &[String],
) -> Result<Distilled, Ask> {
    let system = format!(
        "You file an owner's AI chats and notes into an Obsidian vault. Reply with one JSON object only:\n\
         {{\"title\": \"a short title\", \"brief\": \"2 to 4 sentences: what it was about and what came out of it\", \
         \"topic\": \"one short topic name\", \"terms\": [{{\"name\": \"a concept\", \"aliases\": [\"plural, other language or abbreviation\"], \
         \"definition\": \"one or two sentences\"}}]}}\n\
         At most 8 terms: concepts worth their own note, not everyday words. Reuse an existing topic when one fits: {}.",
        if topics.is_empty() {
            "none yet".to_string()
        } else {
            topics.join(", ")
        }
    );
    let model = std::env::var("EDEN_C3_CURATOR").unwrap_or_else(|_| ALIAS.to_string());
    let request = json!({
        "model": model,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
        // Thinking only slows a JSON answer; read by llama-server and vLLM chat templates (Qwen3 and later).
        "chat_template_kwargs": {"enable_thinking": false},
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": content}],
    });
    let url = format!("{}/chat/completions", endpoint.trim_end_matches('/'));
    let mut response = agent
        .post(&url)
        .header("Content-Type", "application/json")
        .send(request.to_string())
        .map_err(|e| match e {
            // 5xx: the server is up but its model is not (still loading, overloaded); try again next run.
            ureq::Error::StatusCode(code) if code >= 500 => {
                Ask::Unreachable(format!("HTTP {code}"))
            }
            ureq::Error::StatusCode(code) => Ask::Bad(format!("endpoint answered HTTP {code}")),
            other => Ask::Unreachable(other.to_string()),
        })?;
    let reply: Value = serde_json::from_str(
        &response
            .body_mut()
            .read_to_string()
            .map_err(|e| Ask::Unreachable(e.to_string()))?,
    )
    .map_err(|e| Ask::Bad(format!("reply is not JSON: {e}")))?;
    let text = reply["choices"][0]["message"]["content"]
        .as_str()
        .unwrap_or("");
    let text = text
        .trim()
        .trim_start_matches("```json")
        .trim_start_matches("```")
        .trim_end_matches("```");
    serde_json::from_str(text.trim())
        .map_err(|e| Ask::Bad(format!("the model's answer is not the expected JSON: {e}")))
}

/// Writes or updates each term's note and returns the names to list in the source note.
fn terms(
    v: &mut Vault,
    terms: &[Term],
    topic: &str,
    from: &str,
    source: &str,
    entries: &mut Vec<Entry>,
    written: &mut BTreeSet<String>,
) -> Result<Vec<String>, String> {
    let mut names = Vec::new();
    for t in terms {
        let name = clean_name(&t.name);
        if name.is_empty() || name.to_lowercase() == from.to_lowercase() {
            continue;
        }
        let known = std::iter::once(&t.name)
            .chain(&t.aliases)
            .find_map(|n| v.by_name.get(&n.to_lowercase()).cloned());
        match known {
            Some(path) => {
                names.push(stem(&path));
                if path.starts_with("50-decisions/accepted/") || path.starts_with("90-archive/") {
                    continue; // never edited; an archived note only gets the link
                }
                let text = fs::read_to_string(v.root.join(&path)).map_err(|e| e.to_string())?;
                let mention = format!("- [[{from}]]");
                if text.contains(&mention) {
                    continue;
                }
                let updated = if text.contains("\n## Mentioned in\n") {
                    format!("{}\n{mention}\n", text.trim_end())
                } else {
                    format!("{}\n\n## Mentioned in\n\n{mention}\n", text.trim_end())
                };
                put(&v.root, &path, &updated)?;
                record(
                    entries,
                    written,
                    &path,
                    &stem(&path),
                    &format!("Mentioned in {from}"),
                    "changed",
                );
            }
            None => {
                let base = if topic.is_empty() {
                    "10-notes".to_string()
                } else {
                    format!("10-notes/{topic}")
                };
                let path = format!("{base}/{name}.md");
                let aliases: Vec<String> = t
                    .aliases
                    .iter()
                    .map(|a| a.trim().to_string())
                    .filter(|a| !a.is_empty() && a.to_lowercase() != name.to_lowercase())
                    .collect();
                let mut front = base_front("term", source, &iso(now(), "Z"), "term");
                if !aliases.is_empty() {
                    front.insert(
                        s("aliases"),
                        Yaml::Sequence(aliases.iter().map(|a| s(a)).collect()),
                    );
                }
                let definition = t.definition.trim();
                put(
                    &v.root,
                    &path,
                    &note::join(
                        &front,
                        &format!("# {name}\n\n{definition}\n\n## Mentioned in\n\n- [[{from}]]\n"),
                    ),
                )?;
                v.remember(&name, &aliases, &path);
                record(
                    entries,
                    written,
                    &path,
                    &name,
                    definition.lines().next().unwrap_or(""),
                    "created",
                );
                names.push(name);
            }
        }
    }
    names.dedup();
    Ok(names)
}

fn record(
    entries: &mut Vec<Entry>,
    written: &mut BTreeSet<String>,
    path: &str,
    title: &str,
    brief: &str,
    change: &'static str,
) {
    written.insert(path.to_string());
    if entries.iter().any(|e| e.path == path) {
        return; // a note created earlier in this run stays "created"
    }
    entries.push(Entry {
        path: path.into(),
        title: title.into(),
        brief: brief.into(),
        change,
    });
}

fn base_front(kind: &str, source: &str, captured: &str, tag: &str) -> Mapping {
    let mut m = Mapping::new();
    m.insert(s("type"), s(kind));
    m.insert(s("source"), s(source));
    m.insert(s("captured"), s(captured));
    m.insert(s("human_check"), s("pending"));
    m.insert(s("tags"), Yaml::Sequence(vec![s(tag)]));
    m
}

fn term_list(names: &[String]) -> String {
    if names.is_empty() {
        return String::new();
    }
    let items: Vec<String> = names.iter().map(|n| format!("- [[{n}]]")).collect();
    format!("\n## Terms\n\n{}\n", items.join("\n"))
}

/// The first line of an archived chat.
fn header(text: &str) -> Value {
    text.lines()
        .next()
        .and_then(|l| serde_json::from_str(l).ok())
        .unwrap_or(Value::Null)
}

/// The chat as plain turns for the model, cut to its first and last halves when long.
fn transcript(text: &str) -> String {
    let turns: Vec<String> = text
        .lines()
        .skip(1)
        .filter_map(|l| serde_json::from_str::<Value>(l).ok())
        .map(|m| {
            format!(
                "{}: {}",
                m["role"].as_str().unwrap_or(""),
                m["text"].as_str().unwrap_or("")
            )
        })
        .collect();
    let all = format!(
        "A chat between the owner (user) and an AI (assistant):\n\n{}",
        turns.join("\n\n")
    );
    if all.chars().count() <= MAX_CHARS {
        return all;
    }
    let half = MAX_CHARS / 2;
    let head: String = all.chars().take(half).collect();
    let tail: String = all
        .chars()
        .rev()
        .take(half)
        .collect::<Vec<_>>()
        .into_iter()
        .rev()
        .collect();
    format!("{head}\n\n[… middle of the chat left out …]\n\n{tail}")
}

/// A C1 date-time from an archive timestamp: seconds and fractions dropped.
fn captured(at: &str) -> String {
    static AT: std::sync::LazyLock<Regex> = std::sync::LazyLock::new(|| {
        Regex::new(r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2})(?::\d{2}(?:\.\d+)?)?(Z|[+-]\d{2}:\d{2})?$")
            .unwrap()
    });
    AT.captures(at).map_or_else(
        || iso(now(), "Z"),
        |c| format!("{}{}", &c[1], c.get(2).map_or("Z", |m| m.as_str())),
    )
}

/// An existing topic folder that matches the model's topic, or a new folder name made from it.
fn topic_folder(v: &Vault, topic: &str) -> String {
    let wanted = clean_name(topic);
    v.topics
        .iter()
        .find(|t| t.to_lowercase() == wanted.to_lowercase())
        .cloned()
        .unwrap_or(wanted)
}

/// A file name Obsidian and every OS accept: no path separators, link syntax or reserved characters.
fn clean_name(name: &str) -> String {
    let cleaned: String = name
        .chars()
        .map(|c| {
            if "\\/:*?\"<>|#^[]".contains(c) || c.is_control() {
                ' '
            } else {
                c
            }
        })
        .collect();
    let words: Vec<&str> = cleaned.split_whitespace().collect();
    words
        .join(" ")
        .chars()
        .take(100)
        .collect::<String>()
        .trim_end_matches('.')
        .trim()
        .to_string()
}

/// `base.md`, or `base (2).md`, ... if a note of that name already exists anywhere in the vault.
fn unique(v: &Vault, base: &str) -> String {
    let name = stem(&format!("{base}.md"));
    let mut candidate = format!("{base}.md");
    let mut n = 2;
    while v.by_name.contains_key(&stem(&candidate).to_lowercase())
        || v.root.join(&candidate).exists()
    {
        candidate = format!(
            "{}/{name} ({n}).md",
            base.rsplit_once('/').map_or("", |(d, _)| d)
        );
        n += 1;
    }
    candidate
}

fn put(root: &Path, rel: &str, text: &str) -> Result<(), String> {
    let path = root.join(rel);
    fs::create_dir_all(path.parent().unwrap()).map_err(|e| e.to_string())?;
    fs::write(&path, text).map_err(|e| format!("cannot write {rel}: {e}"))
}

fn move_file(root: &Path, from: &str, to: &str) -> Result<(), String> {
    fs::create_dir_all(root.join(to).parent().unwrap()).map_err(|e| e.to_string())?;
    fs::rename(root.join(from), root.join(to)).map_err(|e| format!("cannot move {from}: {e}"))
}

/// One commit with exactly the paths this run touched; anything else the owner has staged stays staged.
fn commit(root: &Path, paths: &[String], message: &str) -> Result<(), String> {
    let git = |args: &[&str]| -> Result<String, String> {
        let out = Command::new("git")
            .arg("-C")
            .arg(root)
            .args(args)
            .output()
            .map_err(|e| format!("cannot run git: {e}"))?;
        if out.status.success() {
            Ok(String::from_utf8_lossy(&out.stdout).into_owned())
        } else {
            Err(format!(
                "git {} failed: {}",
                args[0],
                String::from_utf8_lossy(&out.stderr).trim()
            ))
        }
    };
    // A moved capture that was never committed has no history to record; skip its old path.
    let tracked: BTreeSet<String> = git(&["ls-files", "-z"])?
        .split('\0')
        .map(str::to_owned)
        .collect();
    let paths: Vec<&str> = paths
        .iter()
        .filter(|p| root.join(p).exists() || tracked.contains(*p))
        .map(String::as_str)
        .collect();
    let mut add = vec!["add", "-A", "--"];
    add.extend(&paths);
    git(&add)?;
    let mut commit = vec!["commit", "-q", "-m", message, "--"];
    commit.extend(&paths);
    git(&commit).map(|_| ())
}

fn list(v: Option<&Yaml>) -> Vec<String> {
    match v {
        Some(Yaml::Sequence(items)) => items
            .iter()
            .filter_map(|x| x.as_str().map(str::to_owned))
            .collect(),
        Some(Yaml::String(t)) => t
            .split(',')
            .map(|x| x.trim().to_string())
            .filter(|x| !x.is_empty())
            .collect(),
        _ => vec![],
    }
}

fn stem(rel: &str) -> String {
    let name = rel.rsplit('/').next().unwrap_or(rel);
    name.strip_suffix(".md").unwrap_or(name).to_string()
}

fn s(x: &str) -> Yaml {
    Yaml::String(x.to_string())
}

fn now() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |d| d.as_secs())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn archive_times_become_c1_dates() {
        assert_eq!(captured("2026-12-18T10:00:00.000Z"), "2026-12-18T10:00Z");
        assert_eq!(
            captured("2026-12-20T07:30:00-03:00"),
            "2026-12-20T07:30-03:00"
        );
        assert_eq!(captured("2026-12-10T14:00:00.000000Z"), "2026-12-10T14:00Z");
    }

    #[test]
    fn names_are_safe_file_names() {
        assert_eq!(clean_name("  C/C++: a [[guide]]?  "), "C C++ a guide");
        assert_eq!(clean_name("Ends with dots..."), "Ends with dots");
    }

    #[test]
    fn long_transcripts_keep_both_ends() {
        let long = format!(
            "{{}}\n{}\n{}",
            json!({"role": "user", "at": "", "text": "START ".repeat(5000)}),
            json!({"role": "assistant", "at": "", "text": "END".repeat(10)})
        );
        let t = transcript(&long);
        assert!(
            t.chars().count() < MAX_CHARS + 100 && t.contains("START") && t.ends_with("ENDENDEND"),
            "{}",
            t.len()
        );
    }
}
