//! `eden raphael archive --source <source> --from <file or folder> --to <archive>` (D018 §1).
//!
//! Reads chats from one source, redacts them, and keeps each as one compressed file in the archive
//! repository: `<archive>/<source>/<YYYY-MM>/<chat id>.jsonl.zst`. Archiving the same chat again rewrites the
//! same file only if the chat changed. Keeps the conversation text (user and assistant), not tool traffic or
//! model thinking.
//!
//! The file's first line is a header, every other line one message:
//!
//! ```text
//! {"chat":"<id>","source":"claude-code","title":"…","started":"<date-time>","updated":"<date-time>"}
//! {"role":"user","at":"<date-time>","text":"…"}
//! ```
//!
//! `source` uses C1's values. Gabriel writes its own chats in this same format, uncompressed.

use std::collections::BTreeMap;
use std::fs;
use std::io::Read as _;
use std::path::Path;
use std::process::ExitCode;

use serde::{Deserialize, Serialize};
use serde_json::Value;

use super::redact::redact;
use super::walk;

#[derive(Clone, Copy, clap::ValueEnum)]
pub enum Source {
    /// The claude.ai data export (`conversations.json`)
    ClaudeAi,
    /// Claude Code session files (`~/.claude/projects/*/*.jsonl`)
    ClaudeCode,
    /// omp session files
    Omp,
    /// Gabriel's chat log, already in the archive format
    Gabriel,
}

impl Source {
    fn dir(self) -> &'static str {
        match self {
            Source::ClaudeAi => "claude-ai",
            Source::ClaudeCode => "claude-code",
            Source::Omp => "omp",
            Source::Gabriel => "gabriel",
        }
    }
    /// The C1 `source` value of notes distilled from this source.
    fn c1(self) -> &'static str {
        match self {
            Source::ClaudeAi => "claude",
            Source::ClaudeCode => "claude-code",
            Source::Omp => "omp",
            Source::Gabriel => "telegram",
        }
    }
}

#[derive(Serialize, Deserialize, PartialEq, Debug)]
struct Header {
    chat: String,
    source: String,
    title: String,
    started: String,
    updated: String,
}

#[derive(Serialize, Deserialize, PartialEq, Debug)]
struct Message {
    role: String,
    at: String,
    text: String,
}

struct Chat {
    header: Header,
    messages: Vec<Message>,
}

#[derive(Default)]
struct Tally {
    new: usize,
    updated: usize,
    unchanged: usize,
    empty: usize,
    failed: Vec<String>,
    redacted: BTreeMap<&'static str, usize>,
}

pub fn run(source: Source, from: &Path, to: &Path) -> Result<ExitCode, String> {
    let files = inputs(source, from)?;
    let mut t = Tally::default();
    for file in files {
        let chats = match read(source, &file) {
            Ok(c) => c,
            Err(e) => {
                t.failed.push(format!("{}: {e}", file.display()));
                continue;
            }
        };
        for chat in chats {
            if chat.messages.is_empty() {
                t.empty += 1;
                continue;
            }
            store(source, chat, to, &mut t)?;
        }
    }
    let redacted: Vec<String> = t.redacted.iter().map(|(k, n)| format!("{k} {n}")).collect();
    println!(
        "archived into {}: {} new, {} updated, {} unchanged, {} empty skipped; redacted: {}",
        to.display(),
        t.new,
        t.updated,
        t.unchanged,
        t.empty,
        if redacted.is_empty() {
            "nothing".into()
        } else {
            redacted.join(", ")
        }
    );
    for f in &t.failed {
        eprintln!("not archived: {f}");
    }
    Ok(if t.failed.is_empty() {
        ExitCode::SUCCESS
    } else {
        ExitCode::FAILURE
    })
}

/// The files to read: `from` itself, or every matching file under it.
fn inputs(source: Source, from: &Path) -> Result<Vec<std::path::PathBuf>, String> {
    if from.is_file() {
        return Ok(vec![from.to_path_buf()]);
    }
    if !from.is_dir() {
        return Err(format!("{} is not a file or folder", from.display()));
    }
    let (files, _) = walk(from)?;
    Ok(files
        .into_iter()
        .filter(|(rel, _)| match source {
            Source::ClaudeAi => rel.ends_with("conversations.json"),
            _ => rel.ends_with(".jsonl"),
        })
        .map(|(_, path)| path)
        .collect())
}

fn read(source: Source, file: &Path) -> Result<Vec<Chat>, String> {
    let text = fs::read_to_string(file).map_err(|e| e.to_string())?;
    let stem = file
        .file_stem()
        .map_or_else(String::new, |s| s.to_string_lossy().into_owned());
    match source {
        Source::ClaudeAi => claude_ai(&text),
        Source::ClaudeCode => Ok(vec![claude_code(&text, &stem)]),
        Source::Omp => Ok(vec![omp(&text, &stem)]),
        Source::Gabriel => gabriel(&text).map(|c| vec![c]),
    }
}

fn s(v: &Value) -> String {
    v.as_str().unwrap_or_default().to_string()
}

/// The visible text of a message: a plain string, or its `text` blocks joined.
fn blocks_text(content: &Value) -> String {
    match content {
        Value::String(t) => t.clone(),
        Value::Array(blocks) => blocks
            .iter()
            .filter(|b| b["type"] == "text")
            .map(|b| s(&b["text"]))
            .filter(|t| !t.trim().is_empty())
            .collect::<Vec<_>>()
            .join("\n\n"),
        _ => String::new(),
    }
}

fn lines(text: &str) -> impl Iterator<Item = Value> + '_ {
    text.lines()
        .filter_map(|l| serde_json::from_str::<Value>(l).ok())
}

fn chat(
    id: String,
    source: Source,
    title: String,
    started: String,
    messages: Vec<Message>,
) -> Chat {
    let title = if title.trim().is_empty() {
        let first = messages
            .iter()
            .find(|m| m.role == "user")
            .map_or("", |m| m.text.as_str());
        first
            .lines()
            .next()
            .unwrap_or("")
            .chars()
            .take(80)
            .collect()
    } else {
        title
    };
    let started = if started.is_empty() {
        messages.first().map(|m| m.at.clone()).unwrap_or_default()
    } else {
        started
    };
    let updated = messages
        .last()
        .map(|m| m.at.clone())
        .unwrap_or_else(|| started.clone());
    Chat {
        header: Header {
            chat: id,
            source: source.c1().into(),
            title,
            started,
            updated,
        },
        messages,
    }
}

fn claude_code(text: &str, stem: &str) -> Chat {
    let (mut id, mut custom, mut ai) = (String::new(), String::new(), String::new());
    let mut messages = Vec::new();
    for v in lines(text) {
        if id.is_empty() {
            id = s(&v["sessionId"]);
        }
        match v["type"].as_str().unwrap_or("") {
            "custom-title" => custom = s(&v["customTitle"]),
            "ai-title" => ai = s(&v["aiTitle"]),
            role @ ("user" | "assistant") => {
                // Subagent turns and injected meta messages are not the owner's conversation.
                if v["isSidechain"] == true || v["isMeta"] == true {
                    continue;
                }
                let body = blocks_text(&v["message"]["content"]);
                if !body.trim().is_empty() {
                    messages.push(Message {
                        role: role.into(),
                        at: s(&v["timestamp"]),
                        text: body,
                    });
                }
            }
            _ => {}
        }
    }
    let id = if id.is_empty() { stem.to_string() } else { id };
    let title = if custom.is_empty() { ai } else { custom };
    chat(id, Source::ClaudeCode, title, String::new(), messages)
}

fn omp(text: &str, stem: &str) -> Chat {
    let (mut id, mut title, mut started) = (stem.to_string(), String::new(), String::new());
    let mut messages = Vec::new();
    for v in lines(text) {
        match v["type"].as_str().unwrap_or("") {
            "session" => {
                id = s(&v["id"]);
                title = s(&v["title"]);
                started = s(&v["timestamp"]);
            }
            "message" => {
                let role = s(&v["message"]["role"]);
                if role != "user" && role != "assistant" {
                    continue;
                }
                let body = blocks_text(&v["message"]["content"]);
                if !body.trim().is_empty() {
                    messages.push(Message {
                        role,
                        at: s(&v["timestamp"]),
                        text: body,
                    });
                }
            }
            _ => {}
        }
    }
    chat(id, Source::Omp, title, started, messages)
}

fn claude_ai(text: &str) -> Result<Vec<Chat>, String> {
    let all: Value = serde_json::from_str(text).map_err(|e| format!("not JSON: {e}"))?;
    let conversations = all.as_array().ok_or("expected a list of conversations")?;
    Ok(conversations
        .iter()
        .map(|c| {
            let messages = c["chat_messages"]
                .as_array()
                .into_iter()
                .flatten()
                .filter_map(|m| {
                    let role = match m["sender"].as_str() {
                        Some("human") => "user",
                        Some("assistant") => "assistant",
                        _ => return None,
                    };
                    let mut body = blocks_text(&m["content"]);
                    if body.trim().is_empty() {
                        body = s(&m["text"]);
                    }
                    (!body.trim().is_empty()).then(|| Message {
                        role: role.into(),
                        at: s(&m["created_at"]),
                        text: body,
                    })
                })
                .collect();
            chat(
                s(&c["uuid"]),
                Source::ClaudeAi,
                s(&c["name"]),
                s(&c["created_at"]),
                messages,
            )
        })
        .collect())
}

fn gabriel(text: &str) -> Result<Chat, String> {
    let mut rows = text.lines().filter(|l| !l.trim().is_empty());
    let header: Header = serde_json::from_str(rows.next().ok_or("empty file")?)
        .map_err(|e| format!("first line is not a chat header: {e}"))?;
    let messages = rows
        .map(|l| serde_json::from_str::<Message>(l).map_err(|e| format!("bad message line: {e}")))
        .collect::<Result<Vec<_>, _>>()?;
    Ok(chat(
        header.chat,
        Source::Gabriel,
        header.title,
        header.started,
        messages,
    ))
}

/// Redacts the chat, then writes it unless the archive already holds exactly this text.
fn store(source: Source, mut chat: Chat, to: &Path, t: &mut Tally) -> Result<(), String> {
    let mut clean = |text: &mut String| {
        let (out, counts) = redact(text);
        *text = out;
        for (k, n) in counts {
            *t.redacted.entry(k).or_default() += n;
        }
    };
    clean(&mut chat.header.title);
    for m in &mut chat.messages {
        clean(&mut m.text);
    }
    let mut jsonl = serde_json::to_string(&chat.header).map_err(|e| e.to_string())?;
    jsonl.push('\n');
    for m in &chat.messages {
        jsonl.push_str(&serde_json::to_string(m).map_err(|e| e.to_string())?);
        jsonl.push('\n');
    }

    let month = chat
        .header
        .started
        .get(..7)
        .filter(|m| m.as_bytes().get(4) == Some(&b'-'));
    let id: String = chat
        .header
        .chat
        .chars()
        .map(|c| {
            if c.is_ascii_alphanumeric() || "._-".contains(c) {
                c
            } else {
                '-'
            }
        })
        .collect();
    if id.trim_matches(['-', '.']).is_empty() {
        t.failed
            .push(format!("a chat titled {:?} has no id", chat.header.title));
        return Ok(());
    }
    let path = to
        .join(source.dir())
        .join(month.unwrap_or("undated"))
        .join(format!("{id}.jsonl.zst"));
    if path.exists() {
        if read_archived(&path).as_deref() == Ok(jsonl.as_str()) {
            t.unchanged += 1;
            return Ok(());
        }
        t.updated += 1;
    } else {
        t.new += 1;
    }
    fs::create_dir_all(path.parent().unwrap()).map_err(|e| e.to_string())?;
    let packed = ruzstd::encoding::compress_to_vec(
        jsonl.as_bytes(),
        ruzstd::encoding::CompressionLevel::Fastest,
    );
    fs::write(&path, packed).map_err(|e| format!("cannot write {}: {e}", path.display()))
}

/// The text of one archived chat file.
pub fn read_archived(path: &Path) -> Result<String, String> {
    let file = fs::File::open(path).map_err(|e| e.to_string())?;
    let mut decoder = ruzstd::decoding::StreamingDecoder::new(file)
        .map_err(|e| format!("{}: {e}", path.display()))?;
    let mut out = String::new();
    decoder
        .read_to_string(&mut out)
        .map_err(|e| format!("{}: {e}", path.display()))?;
    Ok(out)
}
