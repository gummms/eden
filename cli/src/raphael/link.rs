//! The inline linker (D018 §3): links the first mention of each note's title or alias in a note body, so the
//! graph Obsidian derives from `[[wikilinks]]` connects notes through the words inside them. Used by the
//! importer and, later, by ingest.
//!
//! Never links inside code, existing links, URLs, tags, callout markers or headings; never links a note to
//! itself; a note already linked in the body is not linked again. Where names overlap, the longest wins.

use std::collections::{BTreeSet, HashMap};
use std::sync::LazyLock;

use regex::{Regex, RegexBuilder};

use super::note::WIKILINK;

/// Spans of a line that are never linked: inline code, embeds and wikilinks, Markdown links, URLs, tags and
/// callout markers like `[!example]`.
static PROTECTED: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"`[^`]*`|!?\[\[[^\]]*\]\]|\[[^\]]*\]\([^)]*\)|https?://\S+|#[\w/-]+|\[![^\]]*\]")
        .unwrap()
});
static HEADING: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^#{1,6}\s").unwrap());

pub struct Linker {
    pattern: Option<Regex>,
    /// Lowercased name → the note it links to; `None` when two notes share an alias (never linked).
    targets: HashMap<String, Option<String>>,
}

impl Linker {
    /// `notes` are (note name as Obsidian links it, its aliases). A title always beats another note's alias.
    pub fn new(notes: &[(String, Vec<String>)]) -> Linker {
        let mut targets: HashMap<String, Option<String>> = HashMap::new();
        for (name, _) in notes {
            targets.insert(name.to_lowercase(), Some(name.clone()));
        }
        let titles: BTreeSet<String> = targets.keys().cloned().collect();
        for (name, aliases) in notes {
            for alias in aliases {
                let key = alias.trim().to_lowercase();
                if key.is_empty() || titles.contains(&key) {
                    continue;
                }
                let entry = targets.entry(key).or_insert_with(|| Some(name.clone()));
                if entry.as_deref() != Some(name.as_str()) {
                    *entry = None; // ambiguous: two notes claim this alias
                }
            }
        }
        // Names are matched case-insensitively from the original spellings, longest first, so a regex
        // alternation (leftmost, then first listed) picks the longest name at each position.
        let mut names: Vec<String> = notes
            .iter()
            .flat_map(|(n, a)| {
                std::iter::once(n.clone()).chain(a.iter().map(|x| x.trim().to_string()))
            })
            .filter(|n| targets.get(&n.to_lowercase()).is_some_and(Option::is_some))
            // shortcut: one-letter names would link every "a" or "e"; skipped until a vault needs them
            .filter(|n| n.chars().count() >= 2)
            .collect();
        names.sort_by(|a, b| b.chars().count().cmp(&a.chars().count()).then(a.cmp(b)));
        names.dedup_by(|a, b| a.to_lowercase() == b.to_lowercase());
        let pattern = (!names.is_empty()).then(|| {
            let alternatives: Vec<String> = names.iter().map(|n| bounded(n)).collect();
            RegexBuilder::new(&alternatives.join("|"))
                .case_insensitive(true)
                .size_limit(64 << 20)
                .build()
                .expect("escaped names always compile")
        });
        Linker { pattern, targets }
    }

    /// The body with the first mention of each other note linked. `own` is this note's name.
    pub fn link(&self, body: &str, own: &str) -> (String, usize) {
        let Some(pattern) = &self.pattern else {
            return (body.to_string(), 0);
        };
        let own = own.to_lowercase();
        let mut linked: BTreeSet<String> = WIKILINK
            .captures_iter(body)
            .map(|c| {
                let t = c[1].trim();
                let t = t.rsplit('/').next().unwrap_or(t);
                t.strip_suffix(".md").unwrap_or(t).to_lowercase()
            })
            .collect();
        let mut added = 0;
        let mut out: Vec<String> = Vec::new();
        let mut fence = false;
        for line in body.split('\n') {
            if line.trim_start().starts_with("```") || line.trim_start().starts_with("~~~") {
                fence = !fence;
            }
            if fence || HEADING.is_match(line) {
                out.push(line.to_string());
                continue;
            }
            let protected: Vec<(usize, usize)> = PROTECTED
                .find_iter(line)
                .map(|m| (m.start(), m.end()))
                .collect();
            let table = line.trim_start().starts_with('|');
            let mut new = String::new();
            let mut copied = 0;
            let mut pos = 0;
            while let Some(m) = pattern.find_at(line, pos) {
                if let Some(&(_, end)) = protected
                    .iter()
                    .find(|(s, e)| m.start() < *e && *s < m.end())
                {
                    // Overlaps code or a link: resume after it (or one character on, if it began earlier).
                    pos = end.max(
                        m.start() + line[m.start()..].chars().next().map_or(1, char::len_utf8),
                    );
                    continue;
                }
                pos = m.end();
                let Some(Some(target)) = self.targets.get(&m.as_str().to_lowercase()) else {
                    continue;
                };
                let key = target.to_lowercase();
                if key == own || !linked.insert(key) {
                    continue;
                }
                new.push_str(&line[copied..m.start()]);
                new.push_str(&wikilink(target, m.as_str(), table));
                copied = m.end();
                added += 1;
            }
            new.push_str(&line[copied..]);
            out.push(new);
        }
        (out.join("\n"), added)
    }
}

/// A name as a regex alternative, with word boundaries only where the name starts or ends with a word
/// character (`C++` or `nº 9.826/74.` must still match).
fn bounded(name: &str) -> String {
    let word = |c: Option<char>| c.is_some_and(|c| c.is_alphanumeric() || c == '_');
    format!(
        "{}{}{}",
        if word(name.chars().next()) { r"\b" } else { "" },
        regex::escape(name),
        if word(name.chars().last()) { r"\b" } else { "" }
    )
}

/// `[[Target]]`, or `[[Target|as written]]` when the text differs; in a table row the pipe is escaped.
fn wikilink(target: &str, text: &str, table: bool) -> String {
    if text == target {
        format!("[[{target}]]")
    } else if table {
        format!("[[{target}\\|{text}]]")
    } else {
        format!("[[{target}|{text}]]")
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn linker(notes: &[(&str, &[&str])]) -> Linker {
        let notes: Vec<(String, Vec<String>)> = notes
            .iter()
            .map(|(n, a)| (n.to_string(), a.iter().map(|x| x.to_string()).collect()))
            .collect();
        Linker::new(&notes)
    }

    #[test]
    fn first_mention_of_title_or_alias_and_longest_wins() {
        let l = linker(&[
            ("Machine Learning", &["ML"]),
            ("Learning", &[]),
            ("Segurança", &["segurança da informação"]),
        ]);
        let (body, n) = l.link(
            "Machine learning beats learning. ML again.\nA Segurança da Informação e a segurança.",
            "Other",
        );
        assert_eq!(
            body,
            "[[Machine Learning|Machine learning]] beats [[Learning|learning]]. ML again.\n\
             A [[Segurança|Segurança da Informação]] e a segurança."
        );
        assert_eq!(n, 3);
    }

    #[test]
    fn never_inside_code_links_urls_tags_callouts_or_headings() {
        let l = linker(&[("Malware", &[]), ("Example", &[])]);
        let body = "## Malware\n`malware` [[Other|malware]] [malware](https://x.org) https://x.org/malware #malware\n\
                    > [!example]- Example\n```\nmalware\n```";
        let (out, n) = l.link(body, "Note");
        assert_eq!(n, 1, "{out}");
        assert!(
            out.ends_with("> [!example]- [[Example]]\n```\nmalware\n```"),
            "{out}"
        );
    }

    #[test]
    fn not_itself_not_twice_not_ambiguous_and_tables_escape_the_pipe() {
        let l = linker(&[
            ("Phishing", &["phish"]),
            ("Spam", &["junk"]),
            ("Ham", &["junk"]),
        ]);
        let (out, n) = l.link("Phishing, junk, Spam and [[Spam]].\n| phish |", "Phishing");
        assert_eq!(n, 0, "{out}");
        let (out, _) = l.link("| a phish |", "Spam");
        assert_eq!(out, "| a [[Phishing\\|phish]] |");
    }

    #[test]
    fn names_ending_in_punctuation_and_whole_words_only() {
        let l = linker(&[("C++", &[]), ("Law", &[])]);
        let (out, n) = l.link("C++ and lawful law.", "Note");
        assert_eq!(out, "[[C++]] and lawful [[Law|law]].");
        assert_eq!(n, 2);
    }
}
