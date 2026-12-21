//! `eden raphael ingest` (D018 §2, C2 0.2.0) against a fake C3 endpoint: a synthetic chat and capture become
//! a chat note, term notes with aliases, inline links, an archived capture, one ingest list and one commit.

use std::fs;
use std::io::{Read, Write};
use std::net::TcpListener;
use std::path::{Path, PathBuf};
use std::process::{Command, Output};
use std::time::Duration;

fn repo() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .unwrap()
        .to_path_buf()
}

fn scratch(name: &str) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("eden-ingest-{}-{name}", std::process::id()));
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

fn eden(args: &[&str]) -> Output {
    Command::new(env!("CARGO_BIN_EXE_eden"))
        .args(args)
        .output()
        .unwrap()
}

fn text(o: &Output) -> String {
    format!(
        "{}{}",
        String::from_utf8_lossy(&o.stdout),
        String::from_utf8_lossy(&o.stderr)
    )
}

fn git(dir: &Path, args: &[&str]) -> String {
    let out = Command::new("git")
        .arg("-C")
        .arg(dir)
        .args(args)
        .output()
        .unwrap();
    assert!(out.status.success(), "git {args:?}: {}", text(&out));
    String::from_utf8_lossy(&out.stdout).into_owned()
}

const CHAT_ANSWER: &str = r#"{"title": "Plan the Raphael importer", "brief": "Planned how importers turn an old vault into notes, starting from the folder map.", "topic": "tools", "terms": [{"name": "Importer", "aliases": ["importers"], "definition": "Turns an old vault into Raphael notes, following a folder map."}, {"name": "Folder mapping", "aliases": ["folder map"], "definition": "not used: the note exists"}]}"#;
const CAPTURE_ANSWER: &str = r#"{"title": "Renew the domain", "brief": "Renew the domain before the importer work starts.", "topic": "Tools", "terms": []}"#;

/// A C3 endpoint on localhost that answers every chat completion with a fixed distillation.
fn fake_c3() -> String {
    let listener = TcpListener::bind("127.0.0.1:0").unwrap();
    let port = listener.local_addr().unwrap().port();
    std::thread::spawn(move || {
        for stream in listener.incoming() {
            let mut stream = stream.unwrap();
            stream
                .set_read_timeout(Some(Duration::from_secs(5)))
                .unwrap();
            let mut request = Vec::new();
            let mut buf = [0u8; 8192];
            loop {
                let n = stream.read(&mut buf).unwrap_or(0);
                request.extend_from_slice(&buf[..n]);
                let text = String::from_utf8_lossy(&request).to_string();
                let Some(end) = text.find("\r\n\r\n") else {
                    if n == 0 {
                        break;
                    }
                    continue;
                };
                let length = text[..end]
                    .lines()
                    .find_map(|l| {
                        l.to_ascii_lowercase()
                            .strip_prefix("content-length:")
                            .map(|v| v.trim().parse::<usize>().unwrap())
                    })
                    .unwrap_or(0);
                if n == 0 || request.len() >= end + 4 + length {
                    break;
                }
            }
            let request = String::from_utf8_lossy(&request);
            // The alias is mapped to the model named in EDEN_C3_CURATOR, and thinking is off per request.
            if !request.contains(r#""model":"test-model""#)
                || !request.contains(r#""enable_thinking":false"#)
            {
                let _ = write!(
                    stream,
                    "HTTP/1.1 400 Bad Request\r\nContent-Length: 0\r\nConnection: close\r\n\r\n"
                );
                continue;
            }
            let answer = if request.contains("A capture from the owner") {
                CAPTURE_ANSWER
            } else {
                CHAT_ANSWER
            };
            let body = serde_json::json!({"choices": [{"message": {"role": "assistant", "content": answer}}]})
                .to_string();
            let _ = write!(
                stream,
                "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{body}",
                body.len()
            );
        }
    });
    format!("http://127.0.0.1:{port}/v1")
}

/// A committed vault from the template with one capture and one existing term note, and an archive holding
/// the synthetic Claude Code chat.
fn setup(name: &str) -> (PathBuf, PathBuf) {
    let vault = scratch(&format!("{name}-vault"));
    let archive = scratch(&format!("{name}-archive"));
    copy_tree(&repo().join("raphael/template"), &vault);
    fs::write(
        vault.join("00-inbox/2026-12-20 0730 domain.md"),
        "---\ntype: capture\nsource: telegram\ncaptured: 2026-12-20T07:30-03:00\nhuman_check: pending\ntags: [capture]\n---\nRemember to renew the domain.\n",
    )
    .unwrap();
    fs::create_dir_all(vault.join("10-notes/tools")).unwrap();
    fs::write(
        vault.join("10-notes/tools/Folder mapping.md"),
        "---\ntype: term\nsource: manual\ncaptured: 2026-12-01T09:00Z\nhuman_check: approved\ntags: [term]\naliases: [folder map]\n---\n# Folder mapping\n\nWhere each source folder goes.\n",
    )
    .unwrap();
    git(&vault, &["init", "-q"]);
    git(&vault, &["config", "user.name", "Test"]);
    git(&vault, &["config", "user.email", "test@example.invalid"]);
    git(&vault, &["add", "-A"]);
    git(&vault, &["commit", "-q", "-m", "start"]);
    let out = eden(&[
        "raphael",
        "archive",
        "--source",
        "claude-code",
        "--from",
        repo()
            .join("raphael/tests/archive/claude-code")
            .to_str()
            .unwrap(),
        "--to",
        archive.to_str().unwrap(),
    ]);
    assert!(out.status.success(), "{}", text(&out));
    (vault, archive)
}

fn ingest(vault: &Path, archive: &Path, endpoint: &str) -> Output {
    Command::new(env!("CARGO_BIN_EXE_eden"))
        .args([
            "raphael",
            "ingest",
            "--vault",
            vault.to_str().unwrap(),
            "--archive",
            archive.to_str().unwrap(),
            "--endpoint",
            endpoint,
        ])
        .env("EDEN_C3_CURATOR", "test-model")
        .output()
        .unwrap()
}

#[test]
fn a_chat_and_a_capture_become_linked_notes_in_one_commit() {
    let (vault, archive) = setup("full");
    let out = ingest(&vault, &archive, &fake_c3());
    assert!(out.status.success(), "{}", text(&out));
    let read = |rel: &str| {
        fs::read_to_string(vault.join(rel)).unwrap_or_else(|e| panic!("{rel}: {e}\n{}", text(&out)))
    };

    let chat = read("60-journal/chats/2026-12-18 Plan the Raphael importer.md");
    for expected in [
        "type: chat",
        "source: claude-code",
        "captured: 2026-12-18T10:00Z",
        "chat: claude-code/2026-12/0b7f1c2e-1111-4a5b-9c3d-000000000001.jsonl.zst",
        "human_check: pending",
        // inline links in the brief, through aliases; the term list below stays a plain list
        "Planned how [[Importer|importers]] turn an old vault into notes, starting from the [[Folder mapping|folder map]].",
        "## Terms\n\n- [[Importer]]\n- [[Folder mapping]]",
    ] {
        assert!(
            chat.contains(expected),
            "chat note lacks {expected:?}:\n{chat}"
        );
    }

    let term = read("10-notes/tools/Importer.md");
    assert!(
        term.contains("type: term") && term.contains("aliases:\n- importers"),
        "{term}"
    );
    assert!(
        term.contains("following a [[Folder mapping|folder map]]."),
        "{term}"
    );
    assert!(
        term.contains("## Mentioned in\n\n- [[2026-12-18 Plan the Raphael importer]]"),
        "{term}"
    );

    let existing = read("10-notes/tools/Folder mapping.md");
    assert!(
        existing.starts_with("---\ntype: term\nsource: manual"),
        "untouched frontmatter:\n{existing}"
    );
    assert!(
        existing.ends_with("## Mentioned in\n\n- [[2026-12-18 Plan the Raphael importer]]\n"),
        "{existing}"
    );

    // The capture is distilled into a note in the existing topic folder, then moved, never deleted.
    let note = read("10-notes/tools/Renew the domain.md");
    assert!(
        note.contains("before the [[Importer|importer]] work")
            && note.contains("**Capture:** [[2026-12-20 0730 domain]]"),
        "{note}"
    );
    assert!(!vault.join("00-inbox/2026-12-20 0730 domain.md").exists());
    assert!(
        read("90-archive/inbox/2026-12-20 0730 domain.md")
            .contains("Remember to renew the domain.")
    );

    // One ingest list (C2 shape) and one commit holding everything.
    let lists: Vec<PathBuf> = fs::read_dir(vault.join("_system"))
        .unwrap()
        .map(|e| e.unwrap().path())
        .filter(|p| {
            p.file_name()
                .unwrap()
                .to_string_lossy()
                .starts_with("ingest-")
        })
        .collect();
    assert_eq!(lists.len(), 1);
    let list: serde_json::Value =
        serde_json::from_str(&fs::read_to_string(&lists[0]).unwrap()).unwrap();
    let notes: Vec<(String, String)> = list["notes"]
        .as_array()
        .unwrap()
        .iter()
        .map(|n| {
            (
                n["path"].as_str().unwrap().to_string(),
                n["change"].as_str().unwrap().to_string(),
            )
        })
        .collect();
    for (path, change) in [
        (
            "60-journal/chats/2026-12-18 Plan the Raphael importer.md",
            "created",
        ),
        ("10-notes/tools/Importer.md", "created"),
        ("10-notes/tools/Folder mapping.md", "changed"),
        ("10-notes/tools/Renew the domain.md", "created"),
    ] {
        assert!(
            notes.contains(&(path.into(), change.into())),
            "{path} {change} missing: {notes:?}"
        );
    }
    assert_eq!(notes.len(), 4, "{notes:?}");
    assert!(list["notes"][0]["title"].is_string() && list["notes"][0]["brief"].is_string());

    let log = git(&vault, &["log", "--format=%s"]);
    assert_eq!(log.lines().count(), 2, "{log}");
    assert!(log.starts_with("ingest "), "{log}");
    assert_eq!(
        git(&vault, &["status", "--porcelain"]),
        "",
        "everything is committed"
    );

    let out = eden(&["raphael", "validate", vault.to_str().unwrap()]);
    assert!(out.status.success(), "{}", text(&out));

    // Nothing new: no model call, no commit.
    let again = ingest(&vault, &archive, "http://127.0.0.1:1/v1");
    assert!(
        text(&again).contains("nothing to ingest"),
        "{}",
        text(&again)
    );
    assert_eq!(git(&vault, &["log", "--format=%s"]).lines().count(), 2);
}

#[test]
fn with_the_endpoint_down_everything_waits() {
    let (vault, archive) = setup("down");
    let closed = TcpListener::bind("127.0.0.1:0")
        .unwrap()
        .local_addr()
        .unwrap()
        .port();
    let out = ingest(&vault, &archive, &format!("http://127.0.0.1:{closed}/v1"));
    assert!(out.status.success(), "{}", text(&out));
    assert!(
        text(&out).contains("2 item(s) wait for the next run"),
        "{}",
        text(&out)
    );
    assert!(vault.join("00-inbox/2026-12-20 0730 domain.md").exists());
    let lists = fs::read_dir(vault.join("_system"))
        .map(|d| {
            d.filter(|e| {
                e.as_ref()
                    .unwrap()
                    .file_name()
                    .to_string_lossy()
                    .starts_with("ingest-")
            })
            .count()
        })
        .unwrap_or(0);
    assert_eq!(lists, 0, "no ingest list when nothing was ingested");
    assert_eq!(git(&vault, &["log", "--format=%s"]).lines().count(), 1);
}

#[test]
fn a_vault_without_git_is_refused() {
    let vault = scratch("nogit");
    copy_tree(&repo().join("raphael/template"), &vault);
    let out = ingest(&vault, &vault, "http://127.0.0.1:1/v1");
    assert!(!out.status.success());
    assert!(
        text(&out).contains("is not a Git repository"),
        "{}",
        text(&out)
    );
}
