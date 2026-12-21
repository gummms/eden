//! Raphael's done-when (EDEN_GUIDE.md §6.1): a fresh vault validates, a broken one fails, and the importer
//! converts the synthetic sample vault without touching it. Runs with no other Eden module present.

use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Output};

fn repo() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .unwrap()
        .to_path_buf()
}

fn eden(args: &[&str]) -> Output {
    Command::new(env!("CARGO_BIN_EXE_eden"))
        .args(args)
        .output()
        .unwrap()
}

fn scratch(name: &str) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("eden-test-{}-{name}", std::process::id()));
    let _ = fs::remove_dir_all(&dir);
    dir
}

fn copy_tree(from: &Path, to: &Path) {
    fs::create_dir_all(to).unwrap();
    for entry in fs::read_dir(from).unwrap() {
        let entry = entry.unwrap();
        let target = to.join(entry.file_name());
        if entry.file_type().unwrap().is_dir() {
            copy_tree(&entry.path(), &target);
        } else {
            fs::copy(entry.path(), target).unwrap();
        }
    }
}

/// Every file under `dir` with its bytes, to prove a folder did not change.
fn snapshot(dir: &Path) -> BTreeMap<PathBuf, Vec<u8>> {
    let mut out = BTreeMap::new();
    let mut stack = vec![dir.to_path_buf()];
    while let Some(d) = stack.pop() {
        for e in fs::read_dir(&d).unwrap() {
            let p = e.unwrap().path();
            if p.is_dir() {
                stack.push(p);
            } else {
                out.insert(p.clone(), fs::read(&p).unwrap());
            }
        }
    }
    out
}

fn text(o: &Output) -> String {
    format!(
        "{}{}",
        String::from_utf8_lossy(&o.stdout),
        String::from_utf8_lossy(&o.stderr)
    )
}

#[test]
fn fresh_vault_from_template_passes() {
    let vault = scratch("fresh");
    copy_tree(&repo().join("raphael/template"), &vault);
    // D018 (C1 0.3.0): chat and term notes, agent sources, `aliases`, and no `links`.
    fs::write(
        vault.join("60-journal/chats/2026-12-20 Planning.md"),
        "---\ntype: chat\nsource: claude-code\ncaptured: 2026-12-20T21:30-03:00\nhuman_check: pending\ntags: []\n---\n# Planning\n",
    )
    .unwrap();
    fs::write(
        vault.join("10-notes/Ingest.md"),
        "---\ntype: term\nsource: omp\ncaptured: 2026-12-20T21:30Z\nhuman_check: pending\ntags: []\naliases: [ingests, ingestion]\n---\n# Ingest\n",
    )
    .unwrap();
    let out = eden(&["raphael", "validate", vault.to_str().unwrap()]);
    assert!(out.status.success(), "{}", text(&out));
}

#[test]
fn broken_vault_fails_with_each_problem() {
    let out = eden(&[
        "raphael",
        "validate",
        repo().join("raphael/tests/broken-vault").to_str().unwrap(),
    ]);
    let report = text(&out);
    assert_eq!(out.status.code(), Some(1), "{report}");
    for expected in [
        "70-lessons/: required folder is missing",
        "missing required key `source`",
        "`type` must be one of",
        "`captured` must be a date-time",
        "`tags` must be a list",
        "inbox note must have `human_check: pending`",
        "more than one level of topic folders",
    ] {
        assert!(
            report.contains(expected),
            "missing `{expected}` in:\n{report}"
        );
    }
}

#[test]
fn import_converts_the_sample_vault() {
    let source = repo().join("raphael/tests/sample-source");
    let map = repo().join("raphael/tests/sample-map.toml");
    let stage = scratch("stage");
    let before = snapshot(&source);

    let out = eden(&[
        "raphael",
        "import",
        "--from",
        source.to_str().unwrap(),
        "--to",
        stage.to_str().unwrap(),
        "--map",
        map.to_str().unwrap(),
    ]);
    assert!(out.status.success(), "{}", text(&out));
    assert_eq!(before, snapshot(&source), "the source vault changed");

    let out = eden(&["raphael", "validate", stage.to_str().unwrap()]);
    assert!(
        out.status.success(),
        "staging does not validate: {}",
        text(&out)
    );

    let read =
        |rel: &str| fs::read_to_string(stage.join(rel)).unwrap_or_else(|_| panic!("{rel} missing"));
    let basics = read("10-notes/security/Security Basics.md");
    for expected in [
        "source: import",
        "human_check: pending",
        "captured: 2026-06-01T17:30-03:00",
        "- access-control",
        "up: '[[Security]]'",
        "order: '01'\n",
        "- https://example.org/handbook.pdf",
        "- basics",
        "[[Malware]]",
        "[[Social Engineering|social attacks]]",
    ] {
        assert!(
            basics.contains(expected),
            "missing `{expected}` in:\n{basics}"
        );
    }
    assert!(!basics.contains("share_link"), "share keys kept");
    assert_eq!(
        basics.matches("## Entities").count(),
        1,
        "duplicate section kept"
    );

    let malware = read("10-notes/security/Malware.md");
    assert!(
        malware.contains("order: '01.01'") && malware.contains("[[Security Basics#Definição]]"),
        "{malware}"
    );
    // Finding 5: `order` is zero-padded text, so 1.2 sorts before 1.10 as Dataview compares it.
    let (phishing, ransomware) = (
        read("10-notes/security/Phishing.md"),
        read("10-notes/security/Ransomware.md"),
    );
    assert!(phishing.contains("order: '01.02'"), "{phishing}");
    assert!(ransomware.contains("order: '01.10'"), "{ransomware}");
    // D018: `aliases` is a list (Obsidian's comma-separated text is split), and `links:` is never written.
    assert!(
        phishing.contains("aliases:\n- phishing attack\n- phish\n"),
        "{phishing}"
    );
    assert!(basics.contains("aliases:\n- basics\n"), "{basics}");
    for (path, bytes) in snapshot(&stage) {
        let text = String::from_utf8_lossy(&bytes);
        assert!(
            !text.contains("\nlinks:"),
            "{} has links:\n{text}",
            path.display()
        );
    }
    let order = |t: &str| {
        t.lines()
            .find_map(|l| l.strip_prefix("order: "))
            .map(str::to_owned)
    };
    assert!(order(&phishing) < order(&ransomware));
    let statute = read("10-notes/law/Statute.md");
    assert!(
        statute.contains("up: '[[Law]]'") && statute.contains("- 12\n- 80"),
        "{statute}"
    );
    // Finding 6: a bracket tag's `/` and `º` do not make a nested or accented tag.
    assert!(statute.contains("- law-no-9-826-74\n"), "{statute}");
    // Finding 4: the emptied tags heading and the rules that framed removed blocks are gone.
    assert!(
        !statute.contains("Tags") && statute.lines().filter(|l| *l == "---").count() == 2,
        "{statute}"
    );
    // Finding 2: a callout with no space after `>` is still a source callout.
    assert!(
        statute.contains("- '[[statute.pdf]]'") && !statute.contains("[!abstract]"),
        "{statute}"
    );
    // D018 inline linker: first mentions of other notes' titles or aliases become links; the longest
    // name wins ("phishing attack" over "Phishing"); a note never links itself.
    let social = read("10-notes/security/Social Engineering.md");
    assert!(
        social.contains("A [[Phishing|phishing attack]] is"),
        "{social}"
    );
    assert!(
        read("10-notes/law/Civil.md").contains("[[Law]] between private parties"),
        "inline title link"
    );
    assert!(
        !read("10-notes/law/Statute.md").contains("[[Statute|statute]]"),
        "a note linked to itself"
    );
    // Finding 7: generated maps, like file-time dates, use the mapping's utc_offset.
    let map_note = read("10-notes/_maps/Security.md");
    assert!(
        map_note
            .lines()
            .any(|l| l.starts_with("captured: ") && l.ends_with("-03:00")),
        "{map_note}"
    );

    // Finding 3: folder notes are topics; `Categories/` is transparent; no map competes with a topic note.
    let law = read("10-notes/law/Law.md");
    assert!(
        !law.contains("\nup:")
            && law.contains("## Subtopics")
            && law.contains("WHERE up = this.file.link"),
        "{law}"
    );
    for (note, up) in [
        ("Civil", "Law"),
        ("Criminal", "Law"),
        ("Contracts", "Civil"),
        ("Theft", "Criminal"),
    ] {
        let text = read(&format!("10-notes/law/{note}.md"));
        assert!(text.contains(&format!("up: '[[{up}]]'")), "{note}:\n{text}");
        assert_eq!(
            text.contains("## Subtopics"),
            up == "Law",
            "{note} lists children only if it is a topic:\n{text}"
        );
    }
    for map in ["Law", "Civil", "Criminal", "Categories"] {
        assert!(
            !stage.join(format!("10-notes/_maps/{map}.md")).exists(),
            "map {map} generated"
        );
    }
    read("_attachments/diagram.png");

    for rel in [
        "10-notes/security/Security Basics.md",
        "10-notes/security/Malware.md",
    ] {
        assert!(
            !read(rel).contains("Related topics"),
            "navigation block kept in {rel}"
        );
    }
    let report = read("_system/import-report.md");
    for expected in [
        "`Misc/API Keys.md`: listed in skip, not opened",
        "`Loose.md`: no folder mapping",
        "`[[Future Note]]`",
        "removed duplicated section \"Entities\"",
        "## Shared notes",
        "| Inline links added | 6 |",
    ] {
        assert!(
            report.contains(expected),
            "missing `{expected}` in report:\n{report}"
        );
    }
    assert!(
        !snapshot(&stage)
            .values()
            .any(|b| String::from_utf8_lossy(b).contains("SECRET-DO-NOT-READ"))
    );

    // A second run never overwrites.
    let again = eden(&[
        "raphael",
        "import",
        "--from",
        source.to_str().unwrap(),
        "--to",
        stage.to_str().unwrap(),
        "--map",
        map.to_str().unwrap(),
    ]);
    assert_eq!(again.status.code(), Some(2), "{}", text(&again));
}

/// Regression (Raphael test 2026-12-18, finding 1): `--to stage`, a bare relative name, hung at 100% CPU.
#[test]
fn import_accepts_a_bare_relative_staging_name() {
    let cwd = scratch("relative");
    fs::create_dir_all(&cwd).unwrap();
    let mut child = Command::new(env!("CARGO_BIN_EXE_eden"))
        .args(["raphael", "import", "--from"])
        .arg(repo().join("raphael/tests/sample-source"))
        .args(["--to", "stage", "--map"])
        .arg(repo().join("raphael/tests/sample-map.toml"))
        .current_dir(&cwd)
        .stdout(std::process::Stdio::null())
        .spawn()
        .unwrap();
    let start = std::time::Instant::now();
    let status = loop {
        if let Some(status) = child.try_wait().unwrap() {
            break status;
        }
        if start.elapsed() > std::time::Duration::from_secs(5) {
            child.kill().unwrap();
            panic!("import --to stage still running after 5 s");
        }
        std::thread::sleep(std::time::Duration::from_millis(50));
    };
    assert!(status.success());
    assert!(cwd.join("stage/_system/import-report.md").exists());
}
