//! `eden raphael import --from <vault> --to <staging> --map <mapping.toml>` (decision D015).
//!
//! Turns hand-typed scaffolding into Raphael's form and writes an import report. The source vault is only
//! read; files listed in `skip` are never opened.

use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::fmt::Write as _;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::LazyLock;
use std::time::UNIX_EPOCH;

use regex::Regex;
use serde::Deserialize;
use yaml_serde::{Mapping, Value};

use super::link::Linker;
use super::note::{self, DATE_TIME, WIKILINK};
use super::schema::Schema;
use super::{relative, walk};

/// The mapping file: everything the importer knows about one source vault.
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Map {
    /// Heading of the copied navigation block to remove, e.g. "Related topics".
    nav_heading: Option<String>,
    /// Text in the title of the callout that names a note's sources, e.g. "Source".
    source_callout: Option<String>,
    /// Bracket items matching this pattern become `articles`; capture group 1 is the number.
    article_pattern: Option<String>,
    /// Offset for dates found in headings: "Z" or "+HH:MM" / "-HH:MM".
    #[serde(default = "utc")]
    utc_offset: String,
    /// "copy" puts attachments in `_attachments/`; "leave" keeps them where they are.
    #[serde(default)]
    attachments: Attachments,
    /// Source paths (files, or folders ending in `/`) that are never opened.
    #[serde(default)]
    skip: Vec<String>,
    /// Note renames applied after leading numbers are removed: old name = new name.
    #[serde(default)]
    renames: BTreeMap<String, String>,
    /// Title of a heading that only held bracket tags; dropped once its section is empty.
    #[serde(default = "tags_heading")]
    tags_heading: String,
    /// Container folder names (e.g. "Categories") skipped when `{parent}` looks for a note's topic.
    #[serde(default)]
    transparent: Vec<String>,
    #[serde(default, rename = "folder")]
    folders: Vec<FolderMap>,
}

#[derive(Deserialize, Default, PartialEq)]
#[serde(rename_all = "lowercase")]
enum Attachments {
    #[default]
    Copy,
    Leave,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct FolderMap {
    /// Source folder, relative to the source vault; "" matches everything not matched elsewhere.
    from: String,
    /// Target folder, relative to the staging vault. Subfolders of `from` are flattened into it.
    to: String,
    /// Parent topic for every note here; "{parent}" derives it from the source folders (see `ups`).
    up: Option<String>,
    #[serde(default)]
    tags: Vec<String>,
    #[serde(default = "note_type")]
    r#type: String,
}

fn utc() -> String {
    "Z".into()
}
fn tags_heading() -> String {
    "Tags".into()
}
fn note_type() -> String {
    "note".into()
}

static LEADING_NUMBER: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^(\d+(?:\.\d+)*)\.?\s+(\S.*)$").unwrap());
static HEADING: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^(#{1,6})\s+(.*)$").unwrap());
static HEADING_DATE: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"(\d{1,2})/(\d{1,2})/(\d{4})(?:\D{1,8}?(\d{1,2})\s*[h:]\s*(\d{2}))?").unwrap()
});
static BRACKET_LINE: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^\s*\[[^\[\]]+\](\s*,?\s*\[[^\[\]]+\])*\s*,?\s*$").unwrap());
static BRACKET_ITEM: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"\[([^\[\]]+)\]").unwrap());
static MD_LINK_URL: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"\]\((https?://[^)\s]+)\)").unwrap());
static BARE_URL: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"(?:^|\s)(https?://\S+)").unwrap());
static RULE: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"^ {0,3}(?:(?:-[ \t]*){3,}|(?:\*[ \t]*){3,}|(?:_[ \t]*){3,})$").unwrap()
});
static CALLOUT: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^>\s*\[!").unwrap());
static OFFSET: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^(Z|[+-]\d{2}:\d{2})$").unwrap());

const EDEN_KEYS: [&str; 10] = [
    "type",
    "source",
    "captured",
    "human_check",
    "tags",
    "aliases",
    "up",
    "order",
    "sources",
    "articles",
];
const SHARE_KEYS: [&str; 2] = ["share_link", "share_updated"];

#[derive(Default)]
struct Report {
    imported: Vec<String>,
    attachments: Vec<String>,
    renames: Vec<String>,
    nav_blocks: usize,
    anomalies: Vec<String>,
    shared: Vec<String>,
    skipped: Vec<String>,
    maps: Vec<String>,
    unresolved: Vec<String>,
    inline_links: usize,
}

struct Plan {
    rel: String,
    path: PathBuf,
    folder: usize,
    stem: String,
    order: Option<String>,
    target: String,
}

pub fn run(from: &Path, to: &Path, map_path: &Path) -> Result<ExitCode, String> {
    let map_text = fs::read_to_string(map_path)
        .map_err(|e| format!("cannot read {}: {e}", map_path.display()))?;
    let map: Map = toml::from_str(&map_text).map_err(|e| format!("{}: {e}", map_path.display()))?;
    let report = import(from, to, &map)?;
    println!(
        "imported {} notes and {} attachments into {}; {} skipped, {} unresolved links. Report: {}",
        report.imported.len(),
        report.attachments.len(),
        to.display(),
        report.skipped.len(),
        report.unresolved.len(),
        to.join("_system/import-report.md").display()
    );
    Ok(ExitCode::SUCCESS)
}

fn check_inputs(from: &Path, to: &Path, map: &Map) -> Result<(), String> {
    if !from.is_dir() {
        return Err(format!("{} is not a folder", from.display()));
    }
    if to.exists()
        && fs::read_dir(to)
            .map_err(|e| e.to_string())?
            .next()
            .is_some()
    {
        return Err(format!(
            "{} is not empty; the importer only writes into a new or empty folder",
            to.display()
        ));
    }
    let src = fs::canonicalize(from).map_err(|e| e.to_string())?;
    // Absolute first: a bare relative name like `stage` has the empty path as parent, which never exists.
    let mut probe = std::path::absolute(to).map_err(|e| e.to_string())?;
    while !probe.exists() {
        probe = probe.parent().map(Path::to_path_buf).unwrap_or_default();
    }
    if fs::canonicalize(&probe)
        .map_err(|e| e.to_string())?
        .starts_with(&src)
    {
        return Err("the staging folder must be outside the source vault".into());
    }
    if !OFFSET.is_match(&map.utc_offset) {
        return Err(format!(
            "utc_offset must be Z or like -03:00, got {}",
            map.utc_offset
        ));
    }
    for f in &map.folders {
        if f.to.is_empty()
            || f.to.starts_with('/')
            || f.to.split('/').any(|c| c == ".." || c.is_empty())
        {
            return Err(format!(
                "folder target `{}` must be a relative path inside the vault",
                f.to
            ));
        }
    }
    Ok(())
}

fn import(from: &Path, to: &Path, map: &Map) -> Result<Report, String> {
    check_inputs(from, to, map)?;
    let article = match &map.article_pattern {
        Some(p) => {
            Some(Regex::new(&format!("(?i){p}")).map_err(|e| format!("article_pattern: {e}"))?)
        }
        None => None,
    };
    let mut report = Report::default();
    let (files, hidden) = walk(from)?;
    for h in hidden {
        report.skipped.push(format!(
            "`{h}/`: hidden folder (app settings), not imported"
        ));
    }

    // 1. Classify every source file and plan note names.
    let mut plans: Vec<Plan> = Vec::new();
    let mut attachments: Vec<(String, PathBuf)> = Vec::new();
    let mut left_in_place: BTreeSet<String> = BTreeSet::new();
    for (rel, path) in files {
        if map.skip.iter().any(|s| {
            if s.ends_with('/') {
                rel.starts_with(s.as_str())
            } else {
                rel == *s
            }
        }) {
            report
                .skipped
                .push(format!("`{rel}`: listed in skip, not opened"));
            continue;
        }
        let name = rel.rsplit('/').next().unwrap_or(&rel).to_string();
        let Some(stem) = name.strip_suffix(".md") else {
            if map.attachments == Attachments::Copy {
                attachments.push((name, path));
            } else {
                report
                    .skipped
                    .push(format!("`{rel}`: attachment left in place"));
                left_in_place.insert(name);
            }
            continue;
        };
        let folder = map
            .folders
            .iter()
            .enumerate()
            .filter(|(_, f)| {
                f.from.is_empty() || rel.starts_with(&format!("{}/", f.from.trim_end_matches('/')))
            })
            .max_by_key(|(_, f)| f.from.len())
            .map(|(i, _)| i);
        let Some(folder) = folder else {
            report.skipped.push(format!("`{rel}`: no folder mapping"));
            continue;
        };
        let (order, mut target) = match LEADING_NUMBER.captures(stem) {
            Some(c) => (Some(c[1].to_string()), c[2].trim().to_string()),
            None => (None, stem.to_string()),
        };
        if let Some(new) = map.renames.get(&target) {
            target = new.clone();
        }
        plans.push(Plan {
            rel,
            path,
            folder,
            stem: stem.to_string(),
            order,
            target,
        });
    }

    // Obsidian links by name, so a new name must stay unique across the vault; otherwise keep the old one.
    let mut count: HashMap<String, usize> = HashMap::new();
    for p in &plans {
        *count.entry(p.target.to_lowercase()).or_default() += 1;
    }
    let mut renamed: HashMap<String, String> = HashMap::new();
    for p in &mut plans {
        if p.target != p.stem && count[&p.target.to_lowercase()] > 1 {
            report.anomalies.push(format!(
                "`{}`: kept its name, `{}` would collide",
                p.rel, p.target
            ));
            p.target = p.stem.clone();
        }
        if p.target != p.stem {
            report
                .renames
                .push(format!("`{}` → `{}`", p.stem, p.target));
            renamed.insert(p.stem.clone(), p.target.clone());
        }
    }

    // Zero-padded text, so Dataview's text sort equals numeric order ("01.02" < "01.10").
    let width = plans
        .iter()
        .filter_map(|p| p.order.as_deref())
        .flat_map(|o| o.split('.'))
        .map(str::len)
        .max()
        .unwrap_or(0)
        .max(2);
    let parents = ups(&plans, map);
    let topics: BTreeSet<String> = parents.iter().flatten().map(|u| u.to_lowercase()).collect();

    // Every note the vault will hold, with its aliases, for the inline linker (D018 §3). Unreadable notes
    // are reported by the main loop below.
    let mut linkable: Vec<(String, Vec<String>)> = plans
        .iter()
        .map(|p| {
            let aliases = fs::read_to_string(&p.path)
                .ok()
                .and_then(|raw| {
                    let text = note::normalize(&raw);
                    note::split(&text).ok().and_then(|(front, _)| front)
                })
                .map(|front| text_list(front.get("aliases")))
                .unwrap_or_default();
            (p.target.clone(), aliases)
        })
        .collect();
    let names: BTreeSet<String> = plans.iter().map(|p| p.target.to_lowercase()).collect();
    let map_names: BTreeSet<&String> = parents
        .iter()
        .flatten()
        .filter(|u| !names.contains(&u.to_lowercase()))
        .collect();
    linkable.extend(map_names.into_iter().map(|m| (m.clone(), vec![])));
    let linker = Linker::new(&linkable);

    // 2. Convert and write notes.
    let schema = Schema::load();
    let mut maps: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();
    let mut written: Vec<(String, PathBuf)> = Vec::new();
    for (p, up) in plans.iter().zip(&parents) {
        let f = &map.folders[p.folder];
        if !schema.types.contains(&f.r#type) {
            return Err(format!(
                "folder `{}`: type `{}` is not in C1",
                f.from, f.r#type
            ));
        }
        let raw = fs::read_to_string(&p.path).map_err(|e| format!("cannot read {}: {e}", p.rel))?;
        let text = note::normalize(&raw);
        let (front, body) = match note::split(&text) {
            Ok(x) => x,
            Err(e) => {
                report.skipped.push(format!("`{}`: {e}", p.rel));
                continue;
            }
        };
        let old = front.unwrap_or_default();
        if SHARE_KEYS.iter().any(|k| old.contains_key(*k)) {
            report.shared.push(format!("`{}`", p.rel));
        }
        let mut c = convert(body, map, article.as_ref());
        report.nav_blocks += c.nav_blocks;
        for d in &c.duplicates {
            report
                .anomalies
                .push(format!("`{}`: removed duplicated section \"{d}\"", p.rel));
        }
        let (mut body, added) = linker.link(&rewrite_links(&c.body, &renamed), &p.target);
        report.inline_links += added;
        // A note that is itself a topic lists its children, so no separate map competes with it.
        if topics.contains(&p.target.to_lowercase()) && !body.contains(CHILDREN) {
            body = format!("{}\n\n## Subtopics\n\n{CHILDREN}", body.trim_end());
        }

        if let Some(up) = up {
            maps.entry(up.clone())
                .or_default()
                .extend(c.sources.iter().cloned());
        }

        let captured = c
            .captured
            .take()
            .or_else(|| {
                old.get("captured")
                    .and_then(Value::as_str)
                    .filter(|s| DATE_TIME.is_match(s))
                    .map(str::to_owned)
            })
            .unwrap_or_else(|| modified(&p.path, &map.utc_offset));
        let mut tags: Vec<String> = f.tags.clone();
        tags.extend(existing_tags(old.get("tags")));
        tags.extend(c.tags);
        dedup(&mut tags);

        let mut front = Mapping::new();
        let s = |x: &str| Value::String(x.to_string());
        let list =
            |items: Vec<String>| Value::Sequence(items.into_iter().map(Value::String).collect());
        front.insert(s("type"), s(&f.r#type));
        front.insert(s("source"), s("import"));
        front.insert(s("captured"), s(&captured));
        front.insert(s("human_check"), s("pending"));
        front.insert(s("tags"), list(tags));
        let aliases = text_list(old.get("aliases"));
        if !aliases.is_empty() {
            front.insert(s("aliases"), list(aliases));
        }
        if let Some(up) = up {
            front.insert(s("up"), s(&format!("[[{up}]]")));
        }
        if let Some(order) = &p.order {
            let padded: Vec<String> = order
                .split('.')
                .map(|n| format!("{:0>width$}", n.trim_start_matches('0')))
                .collect();
            front.insert(s("order"), s(&padded.join(".")));
        }
        if !c.sources.is_empty() {
            front.insert(s("sources"), list(c.sources.clone()));
        }
        if !c.articles.is_empty() {
            front.insert(
                s("articles"),
                Value::Sequence(
                    c.articles
                        .iter()
                        .map(|a| {
                            a.parse::<u64>()
                                .map_or_else(|_| s(a), |n| Value::Number(n.into()))
                        })
                        .collect(),
                ),
            );
        }
        for (k, v) in old.iter() {
            let key = k.as_str().unwrap_or("");
            if !EDEN_KEYS.contains(&key) && !SHARE_KEYS.contains(&key) {
                front.insert(k.clone(), v.clone());
            }
        }

        let target_rel = format!("{}/{}.md", f.to.trim_end_matches('/'), p.target);
        let out = to.join(&target_rel);
        write(&out, &note::join(&front, &body))?;
        report
            .imported
            .push(format!("`{}` → `{target_rel}`", p.rel));
        written.push((target_rel, out));
    }

    for (name, path) in &attachments {
        let out = to.join("_attachments").join(name);
        if out.exists() {
            report.anomalies.push(format!(
                "attachment `{name}` exists twice; the first copy was kept"
            ));
            continue;
        }
        fs::create_dir_all(out.parent().unwrap()).map_err(|e| e.to_string())?;
        fs::copy(path, &out).map_err(|e| format!("cannot copy {name}: {e}"))?;
        report
            .attachments
            .push(format!("`{}`", relative(from, path)));
    }

    // 3. Topic maps for parents that have no note of their own.
    for (up, sources) in &maps {
        if names.contains(&up.to_lowercase()) {
            continue;
        }
        let rel = format!("10-notes/_maps/{up}.md");
        write(
            &to.join(&rel),
            &topic_map(up, sources, &modified_now(&map.utc_offset)),
        )?;
        report.maps.push(format!("`{rel}`"));
        written.push((rel, to.join(format!("10-notes/_maps/{up}.md"))));
    }

    // 4. Links that point nowhere.
    let mut known: BTreeSet<String> = names;
    known.extend(maps.keys().map(|m| m.to_lowercase()));
    for (name, _) in &attachments {
        known.insert(name.to_lowercase());
    }
    known.extend(left_in_place.iter().map(|n| n.to_lowercase()));
    for (rel, path) in &written {
        let text = fs::read_to_string(path).map_err(|e| e.to_string())?;
        let mut seen = BTreeSet::new();
        for c in WIKILINK.captures_iter(&text) {
            let target = c[1].trim();
            if target.is_empty() {
                continue;
            }
            let name = target.rsplit('/').next().unwrap_or(target).to_lowercase();
            let bare = name.strip_suffix(".md").unwrap_or(&name).to_string();
            if !known.contains(&bare) && !known.contains(&name) && seen.insert(bare) {
                report.unresolved.push(format!("`{rel}` → `[[{target}]]`"));
            }
        }
    }

    for folder in &schema.folders {
        fs::create_dir_all(to.join(folder)).map_err(|e| e.to_string())?;
    }
    write(
        &to.join("_system/import-report.md"),
        &render(&report, from, &map.attachments),
    )?;
    Ok(report)
}

struct Converted {
    body: String,
    nav_blocks: usize,
    captured: Option<String>,
    tags: Vec<String>,
    articles: Vec<String>,
    sources: Vec<String>,
    duplicates: Vec<String>,
}

/// Applies the body rules to one note. Code fences are left untouched.
fn convert(body: &str, map: &Map, article: Option<&Regex>) -> Converted {
    let mut c = Converted {
        body: String::new(),
        nav_blocks: 0,
        captured: None,
        tags: vec![],
        articles: vec![],
        sources: vec![],
        duplicates: vec![],
    };
    let lines: Vec<&str> = body.split('\n').collect();
    let mut kept: Vec<&str> = Vec::new();
    let mut fence = false;
    let mut i = 0;
    while i < lines.len() {
        let line = lines[i];
        if line.trim_start().starts_with("```") {
            fence = !fence;
        }
        if fence {
            kept.push(line);
            i += 1;
            continue;
        }
        // Copied navigation block: the heading and everything up to the next heading of the same or higher level.
        if let (Some(h), Some(nav)) = (HEADING.captures(line), &map.nav_heading)
            && h[2].to_lowercase().contains(&nav.to_lowercase())
        {
            let level = h[1].len();
            i += 1;
            while i < lines.len()
                && !HEADING
                    .captures(lines[i])
                    .is_some_and(|n| n[1].len() <= level)
            {
                i += 1;
            }
            c.nav_blocks += 1;
            continue;
        }
        // Source callout: `> [!type] <title containing the marker>` (or `>[!type]`) and its `>` lines.
        if let Some(marker) = &map.source_callout {
            let t = line.trim_start();
            if CALLOUT.is_match(t) && t.to_lowercase().contains(&marker.to_lowercase()) {
                while i < lines.len() && lines[i].trim_start().starts_with('>') {
                    collect_sources(lines[i], &mut c.sources);
                    i += 1;
                }
                continue;
            }
        }
        // A heading that carries a date becomes `captured` (first one only).
        if let Some(h) = HEADING.captures(line)
            && c.captured.is_none()
            && let Some(d) = HEADING_DATE.captures(&h[2])
        {
            let (hh, mm) = (
                d.get(4).map_or("00", |m| m.as_str()),
                d.get(5).map_or("00", |m| m.as_str()),
            );
            c.captured = Some(format!(
                "{}-{:0>2}-{:0>2}T{hh:0>2}:{mm}{}",
                &d[3], &d[2], &d[1], map.utc_offset
            ));
            i += 1;
            continue;
        }
        // A line of bracket pseudo-tags: `[law], [art. 12]`.
        if BRACKET_LINE.is_match(line) && !line.contains("](") {
            for item in BRACKET_ITEM.captures_iter(line) {
                let item = item[1].trim();
                match article.and_then(|a| a.captures(item)) {
                    Some(a) => c
                        .articles
                        .push(a.get(1).map_or(item, |m| m.as_str()).to_string()),
                    // A `/` in bracket text is not nesting (`nº 9.826/74`); frontmatter tags keep theirs.
                    None => c.tags.push(slug(&item.replace('/', "-"))),
                }
            }
            i += 1;
            continue;
        }
        kept.push(line);
        i += 1;
    }
    dedup(&mut c.sources);
    dedup(&mut c.articles);

    // Exact duplicate sections (same heading and same text) are removed.
    let mut seen: BTreeSet<String> = BTreeSet::new();
    let mut out: Vec<&str> = Vec::new();
    let mut section: Vec<&str> = Vec::new();
    let mut fence = false;
    for line in kept {
        if line.trim_start().starts_with("```") {
            fence = !fence;
        }
        if !fence && HEADING.is_match(line) {
            flush(
                &mut section,
                &mut out,
                &mut seen,
                &mut c.duplicates,
                &map.tags_heading,
            );
        }
        section.push(line);
    }
    flush(
        &mut section,
        &mut out,
        &mut seen,
        &mut c.duplicates,
        &map.tags_heading,
    );
    c.body = drop_empty_rules(out)
        .join("\n")
        .trim_start_matches('\n')
        .to_string();
    if !c.body.is_empty() && !c.body.ends_with('\n') {
        c.body.push('\n');
    }
    c
}

/// Moves one section to `out`, unless it is a heading section identical to an earlier one, or the tags
/// heading left with nothing under it but blank lines and rules.
fn flush<'a>(
    section: &mut Vec<&'a str>,
    out: &mut Vec<&'a str>,
    seen: &mut BTreeSet<String>,
    dups: &mut Vec<String>,
    tags_heading: &str,
) {
    if section.is_empty() {
        return;
    }
    let empty_tags = HEADING.captures(section[0]).is_some_and(|h| {
        h[2].trim().trim_end_matches('#').trim().to_lowercase() == tags_heading.to_lowercase()
    }) && section[1..]
        .iter()
        .all(|l| l.trim().is_empty() || RULE.is_match(l));
    if empty_tags {
        section.clear(); // its bracket line is now `tags:`
        return;
    }
    let key = section.join("\n").trim().to_string();
    if HEADING.is_match(section[0]) && !seen.insert(key) {
        dups.push(section[0].trim_start_matches('#').trim().to_string());
    } else {
        out.append(section);
    }
    section.clear();
}

/// Drops horizontal rules that frame nothing once blocks are removed: a rule at the top or bottom of the body,
/// or one after another rule with only blank lines between. A `---` right under text is a setext heading
/// underline, not a rule, and is kept.
fn drop_empty_rules(lines: Vec<&str>) -> Vec<&str> {
    let mut out: Vec<&str> = Vec::new();
    let mut open_rule: Option<usize> = None; // the last kept rule, while only blank lines follow it
    let mut content = false;
    let mut fence = false;
    for line in lines {
        if line.trim_start().starts_with("```") {
            fence = !fence;
        }
        let under_text = out
            .last()
            .is_some_and(|l| !l.trim().is_empty() && !HEADING.is_match(l) && !RULE.is_match(l));
        if !fence && !under_text && RULE.is_match(line) {
            match open_rule {
                Some(i) => out.truncate(i + 1),
                None if !content => {}
                None => {
                    open_rule = Some(out.len());
                    out.push(line);
                }
            }
            continue;
        }
        if !line.trim().is_empty() {
            open_rule = None;
            content = true;
        }
        out.push(line);
    }
    if let Some(i) = open_rule {
        out.truncate(i);
    }
    out
}

fn collect_sources(line: &str, sources: &mut Vec<String>) {
    for w in WIKILINK.captures_iter(line) {
        sources.push(format!("[[{}]]", w[1].trim()));
    }
    for u in MD_LINK_URL.captures_iter(line) {
        sources.push(u[1].to_string());
    }
    for u in BARE_URL.captures_iter(line) {
        sources.push(u[1].trim_end_matches(['.', ',', ')']).to_string());
    }
}

fn rewrite_links(body: &str, renamed: &HashMap<String, String>) -> String {
    if renamed.is_empty() {
        return body.to_string();
    }
    WIKILINK
        .replace_all(body, |c: &regex::Captures| {
            let target = c[1].trim();
            let (dir, name) = target
                .rsplit_once('/')
                .map_or(("", target), |(d, n)| (d, n));
            match renamed.get(name) {
                Some(new) => {
                    let path = if dir.is_empty() {
                        new.clone()
                    } else {
                        format!("{dir}/{new}")
                    };
                    format!(
                        "[[{path}{}{}]]",
                        c.get(2).map_or("", |m| m.as_str()),
                        c.get(3).map_or("", |m| m.as_str())
                    )
                }
                None => c[0].to_string(),
            }
        })
        .into_owned()
}

/// A list as C1 wants it, from a YAML list or Obsidian's older comma-separated text (`aliases: a, b`).
fn text_list(v: Option<&Value>) -> Vec<String> {
    let scalar = |x: &Value| match x {
        Value::String(s) => Some(s.trim().to_string()),
        Value::Number(n) => Some(n.to_string()),
        Value::Bool(b) => Some(b.to_string()),
        _ => None,
    };
    let mut out: Vec<String> = match v {
        Some(Value::Sequence(items)) => items.iter().filter_map(scalar).collect(),
        Some(Value::String(s)) => s.split(',').map(|t| t.trim().to_string()).collect(),
        Some(other) => scalar(other).into_iter().collect(),
        None => vec![],
    };
    out.retain(|x| !x.is_empty());
    out
}

fn existing_tags(v: Option<&Value>) -> Vec<String> {
    match v {
        Some(Value::Sequence(s)) => s.iter().filter_map(|x| x.as_str().map(slug)).collect(),
        Some(Value::String(s)) => s
            .split([',', ' '])
            .filter(|t| !t.is_empty())
            .map(slug)
            .collect(),
        _ => vec![],
    }
}

/// Lowercase, accents removed, words joined with `-`: "Segurança da Informação" → "seguranca-da-informacao".
fn slug(text: &str) -> String {
    let mut out = String::new();
    for ch in text.trim_start_matches('#').to_lowercase().chars() {
        let base = match ch {
            'á' | 'à' | 'â' | 'ã' | 'ä' | 'å' | 'ª' => 'a',
            'é' | 'è' | 'ê' | 'ë' => 'e',
            'í' | 'ì' | 'î' | 'ï' => 'i',
            'ó' | 'ò' | 'ô' | 'õ' | 'ö' | 'º' => 'o',
            'ú' | 'ù' | 'û' | 'ü' => 'u',
            'ç' => 'c',
            'ñ' => 'n',
            c if c.is_alphanumeric() || c == '/' => c,
            _ => '-',
        };
        if base != '-' || !out.ends_with('-') {
            out.push(base);
        }
    }
    out.trim_matches('-').to_string()
}

fn dedup(items: &mut Vec<String>) {
    let mut seen = BTreeSet::new();
    items.retain(|x| !x.is_empty() && seen.insert(x.clone()));
}

const CHILDREN: &str = "```dataview\nLIST\nWHERE up = this.file.link\nSORT order ASC\n```\n";

/// Each note's parent topic. A fixed `up` applies to every note in the folder mapping except a note of that
/// name. `{parent}` takes the nearest source folder, from the note's own up to the mapping's `from` folder,
/// skipping `transparent` names and the folder named like the note itself: a folder note (`Law/Law.md`)
/// is that folder's topic, so its own `up` is the next topic above.
fn ups(plans: &[Plan], map: &Map) -> Vec<Option<String>> {
    let strip = |name: &str| {
        LEADING_NUMBER
            .captures(name)
            .map_or(name.to_string(), |c| c[2].trim().to_string())
    };
    plans
        .iter()
        .map(|p| {
            let f = &map.folders[p.folder];
            let own = p.target.to_lowercase();
            let up = f.up.as_ref()?;
            if up != "{parent}" {
                return (up.to_lowercase() != own).then(|| up.clone());
            }
            let dirs: Vec<&str> = p.rel.split('/').collect();
            let dirs = &dirs[..dirs.len() - 1];
            let scope = f
                .from
                .trim_matches('/')
                .split('/')
                .filter(|c| !c.is_empty())
                .count();
            dirs[scope.saturating_sub(1)..]
                .iter()
                .rev()
                .map(|d| strip(d))
                .find(|d| {
                    let d = d.to_lowercase();
                    d != own && !map.transparent.iter().any(|t| t.to_lowercase() == d)
                })
        })
        .collect()
}

fn topic_map(up: &str, sources: &BTreeSet<String>, captured: &str) -> String {
    let mut front = Mapping::new();
    let s = |x: &str| Value::String(x.to_string());
    front.insert(s("type"), s("note"));
    front.insert(s("source"), s("import"));
    front.insert(s("captured"), s(captured));
    front.insert(s("human_check"), s("pending"));
    front.insert(s("tags"), Value::Sequence(vec![s("map")]));
    if !sources.is_empty() {
        front.insert(
            s("sources"),
            Value::Sequence(sources.iter().map(|x| s(x)).collect()),
        );
    }
    let mut body = format!("# {up}\n\n");
    if !sources.is_empty() {
        body.push_str("**Sources:** ");
        body.push_str(&sources.iter().cloned().collect::<Vec<_>>().join(", "));
        body.push_str("\n\n");
    }
    body.push_str(CHILDREN);
    note::join(&front, &body)
}

fn write(path: &Path, text: &str) -> Result<(), String> {
    if path.exists() {
        return Err(format!(
            "{} already exists; refusing to overwrite",
            path.display()
        ));
    }
    fs::create_dir_all(path.parent().unwrap()).map_err(|e| e.to_string())?;
    fs::write(path, text).map_err(|e| format!("cannot write {}: {e}", path.display()))
}

fn modified(path: &Path, offset: &str) -> String {
    let secs = fs::metadata(path)
        .and_then(|m| m.modified())
        .ok()
        .and_then(|t| t.duration_since(UNIX_EPOCH).ok())
        .map_or(0, |d| d.as_secs());
    iso(secs, offset)
}

fn modified_now(offset: &str) -> String {
    iso(
        std::time::SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map_or(0, |d| d.as_secs()),
        offset,
    )
}

/// Seconds since 1970 as local time `YYYY-MM-DDTHH:MM<offset>`, for an offset already checked to be `Z` or
/// `±HH:MM` (civil-from-days, proleptic Gregorian).
pub(super) fn iso(secs: u64, offset: &str) -> String {
    let shift = match offset.as_bytes().first() {
        Some(&sign @ (b'+' | b'-')) => {
            let h: i64 = offset[1..3].parse().unwrap_or(0);
            let m: i64 = offset[4..6].parse().unwrap_or(0);
            let s = h * 3600 + m * 60;
            if sign == b'-' { -s } else { s }
        }
        _ => 0,
    };
    let secs = secs as i64 + shift;
    let days = secs.div_euclid(86_400);
    let (hh, mm) = (secs.rem_euclid(86_400) / 3600, secs.rem_euclid(3600) / 60);
    let z = days + 719_468;
    let era = z.div_euclid(146_097);
    let doe = z - era * 146_097;
    let yoe = (doe - doe / 1460 + doe / 36_524 - doe / 146_096) / 365;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    let y = yoe + era * 400 + i64::from(m <= 2);
    format!("{y:04}-{m:02}-{d:02}T{hh:02}:{mm:02}{offset}")
}

fn render(r: &Report, from: &Path, attachments: &Attachments) -> String {
    let mut s = String::from("# Import report\n\n");
    let _ = writeln!(
        s,
        "Source: `{}` (read only, never changed).\n",
        from.display()
    );
    let _ = writeln!(s, "| Count | Value |\n| --- | --- |");
    let rows = [
        ("Notes imported", r.imported.len()),
        ("Attachments copied", r.attachments.len()),
        ("Files skipped", r.skipped.len()),
        ("Renames", r.renames.len()),
        ("Navigation blocks removed", r.nav_blocks),
        ("Topic maps generated", r.maps.len()),
        ("Shared notes (share keys removed)", r.shared.len()),
        ("Anomalies", r.anomalies.len()),
        ("Unresolved links", r.unresolved.len()),
        ("Inline links added", r.inline_links),
    ];
    for (k, v) in rows {
        let _ = writeln!(s, "| {k} | {v} |");
    }
    if *attachments == Attachments::Leave {
        s.push_str("\nAttachments were left where they are; links to them count as resolved.\n");
    }
    let sections: [(&str, &Vec<String>); 8] = [
        ("Shared notes: decide whether to unpublish them", &r.shared),
        ("Anomalies", &r.anomalies),
        ("Unresolved links", &r.unresolved),
        ("Skipped files", &r.skipped),
        ("Renames", &r.renames),
        ("Topic maps generated", &r.maps),
        ("Notes imported", &r.imported),
        ("Attachments copied", &r.attachments),
    ];
    for (title, items) in sections {
        if items.is_empty() {
            continue;
        }
        let _ = writeln!(s, "\n## {title}\n");
        for item in items {
            let _ = writeln!(s, "- {item}");
        }
    }
    s
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn slugs() {
        assert_eq!(slug("Segurança da Informação"), "seguranca-da-informacao");
        assert_eq!(slug("legislação"), "legislacao");
        assert_eq!(slug("Lei nº 12, 1ª parte"), "lei-no-12-1a-parte");
        assert_eq!(slug("projeto/eden"), "projeto/eden"); // a frontmatter nested tag stays nested
    }

    #[test]
    fn rules_framing_nothing_are_dropped() {
        let body = |s: &str| drop_empty_rules(s.split('\n').collect()).join("\n");
        assert_eq!(
            body("---\n\nText\n\n---\n\n\n---\n\nMore\n\n---\n"),
            "\nText\n\n---\n\nMore\n"
        );
        // A setext underline is a heading, and rules inside code stay.
        assert_eq!(body("Title\n---\n\nText"), "Title\n---\n\nText");
        assert_eq!(body("```\n---\n```"), "```\n---\n```");
    }

    #[test]
    fn epoch_dates() {
        assert_eq!(iso(0, "Z"), "1970-01-01T00:00Z");
        assert_eq!(iso(0, "-03:00"), "1969-12-31T21:00-03:00");
        assert_eq!(iso(1_781_049_600, "+05:30"), "2026-06-10T05:30+05:30");
        assert_eq!(iso(1_781_049_600, "Z"), "2026-06-10T00:00Z");
    }
}
