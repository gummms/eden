//! `eden raphael validate <vault>`: checks C1 (layout and frontmatter) and C2 (inbox rules).

use std::fs;
use std::path::Path;
use std::process::ExitCode;

use yaml_serde::{Mapping, Value};

use super::note::{self, DATE_TIME, ORDER, URL, WIKILINK_VALUE};
use super::schema::Schema;
use super::walk;

pub fn run(vault: &Path) -> Result<ExitCode, String> {
    let (checked, problems) = check(vault)?;
    for p in &problems {
        println!("{p}");
    }
    if problems.is_empty() {
        println!("ok: {checked} notes checked in {}", vault.display());
        Ok(ExitCode::SUCCESS)
    } else {
        println!("{} problem(s) in {checked} notes", problems.len());
        Ok(ExitCode::FAILURE)
    }
}

/// Returns the number of notes checked and one line per violation.
pub fn check(vault: &Path) -> Result<(usize, Vec<String>), String> {
    if !vault.is_dir() {
        return Err(format!("{} is not a folder", vault.display()));
    }
    let schema = Schema::load();
    let mut problems: Vec<String> = schema
        .folders
        .iter()
        .filter(|f| !vault.join(f).is_dir())
        .map(|f| format!("{f}/: required folder is missing"))
        .collect();

    let (files, _) = walk(vault)?;
    let mut checked = 0;
    for (rel, path) in files {
        let top = rel.split('/').next().unwrap_or("");
        if !rel.ends_with(".md") || top == "_templates" || top == "private" {
            continue;
        }
        checked += 1;
        let mut report = |msg: String| problems.push(format!("{rel}: {msg}"));

        let depth = rel.split('/').count();
        if top == "10-notes" && depth > 3 {
            report("more than one level of topic folders inside 10-notes/; use `up:` for deeper hierarchy".into());
        }
        let text = match fs::read_to_string(&path) {
            Ok(t) => note::normalize(&t),
            Err(e) => {
                report(format!("cannot read: {e}"));
                continue;
            }
        };
        let front = match note::split(&text) {
            Ok((front, _)) => front,
            Err(e) => {
                report(e);
                continue;
            }
        };
        let in_inbox = top == "00-inbox";
        match front {
            None if in_inbox => report("inbox note has no frontmatter".into()),
            None => {}
            Some(front) => {
                if in_inbox {
                    for key in &schema.required {
                        if !front.contains_key(key.as_str()) {
                            report(format!("missing required key `{key}`"));
                        }
                    }
                    if let Some(v) = front.get("human_check")
                        && v.as_str() != Some("pending")
                    {
                        report("inbox note must have `human_check: pending`".into());
                    }
                }
                for msg in check_keys(&front, &schema) {
                    report(msg);
                }
            }
        }
    }
    Ok((checked, problems))
}

fn check_keys(front: &Mapping, schema: &Schema) -> Vec<String> {
    let mut out = Vec::new();
    let mut one_of = |key: &str, allowed: &[String]| {
        if let Some(v) = front.get(key)
            && !v.as_str().is_some_and(|s| allowed.iter().any(|a| a == s))
        {
            out.push(format!("`{key}` must be one of: {}", allowed.join(", ")));
        }
    };
    one_of("type", &schema.types);
    one_of("source", &schema.sources);
    one_of("human_check", &schema.checks);

    if let Some(v) = front.get("captured")
        && !v.as_str().is_some_and(|s| DATE_TIME.is_match(s))
    {
        out.push("`captured` must be a date-time like 2026-12-15T18:40-03:00".into());
    }
    for key in ["tags", "aliases"] {
        if let Some(v) = front.get(key)
            && !string_list(v).is_some()
        {
            out.push(format!("`{key}` must be a list of text values"));
        }
    }
    if let Some(v) = front.get("up")
        && !v.as_str().is_some_and(|s| WIKILINK_VALUE.is_match(s))
    {
        out.push("`up` must be a quoted wikilink like \"[[Topic]]\"".into());
    }
    if let Some(v) = front.get("order") {
        let ok =
            v.as_f64().is_some_and(|n| n >= 0.0) || v.as_str().is_some_and(|s| ORDER.is_match(s));
        if !ok {
            out.push("`order` must be a string like \"01\" or \"01.10\", or a number".into());
        }
    }
    if let Some(v) = front.get("sources") {
        let ok = string_list(v).is_some_and(|items| {
            items
                .iter()
                .all(|s| WIKILINK_VALUE.is_match(s) || URL.is_match(s))
        });
        if !ok {
            out.push("`sources` must be a list of wikilinks or http(s) links".into());
        }
    }
    if let Some(v) = front.get("articles") {
        let ok = v.as_sequence().is_some_and(|s| {
            s.iter()
                .all(|x| x.as_u64().is_some() || x.as_str().is_some())
        });
        if !ok {
            out.push("`articles` must be a list of article numbers".into());
        }
    }
    out
}

fn string_list(v: &Value) -> Option<Vec<&str>> {
    v.as_sequence()?.iter().map(Value::as_str).collect()
}
