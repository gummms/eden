//! Frontmatter splitting and the shared text patterns.

use std::sync::LazyLock;

use regex::Regex;
use yaml_serde::{Mapping, Value};

pub static WIKILINK: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"\[\[([^\]\|#]*)(#[^\]\|]*)?(\|[^\]]*)?\]\]").unwrap());
pub static WIKILINK_VALUE: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^\[\[.+\]\]$").unwrap());
pub static URL: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^https?://\S+$").unwrap());
pub static DATE_TIME: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?(Z|[+-]\d{2}:?\d{2})?$").unwrap()
});
pub static ORDER: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^[0-9]+(\.[0-9]+)*$").unwrap());

/// Text with line endings normalized and any byte-order mark removed.
pub fn normalize(text: &str) -> String {
    text.trim_start_matches('\u{feff}').replace("\r\n", "\n")
}

/// Splits a note into its frontmatter (if any) and body. Unparseable frontmatter is an error.
pub fn split(text: &str) -> Result<(Option<Mapping>, &str), String> {
    let Some(rest) = text.strip_prefix("---\n") else {
        return Ok((None, text));
    };
    let (yaml, body) = if let Some(end) = rest.strip_prefix("---\n") {
        ("", end)
    } else if let Some(i) = rest.find("\n---\n") {
        (&rest[..i], &rest[i + 5..])
    } else if let Some(yaml) = rest.strip_suffix("\n---") {
        (yaml, "")
    } else {
        return Err("frontmatter has no closing ---".into());
    };
    if yaml.trim().is_empty() {
        return Ok((Some(Mapping::new()), body));
    }
    match yaml_serde::from_str::<Value>(yaml) {
        Ok(Value::Mapping(m)) => Ok((Some(m), body)),
        Ok(_) => Err("frontmatter is not a key: value mapping".into()),
        Err(e) => Err(format!("frontmatter is not valid YAML: {e}")),
    }
}

pub fn join(front: &Mapping, body: &str) -> String {
    let yaml = yaml_serde::to_string(front).expect("a mapping always serializes");
    format!("---\n{yaml}---\n{body}")
}
