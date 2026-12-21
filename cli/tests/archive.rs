//! `eden raphael archive` (D018 §1) on the synthetic chats in raphael/tests/archive/: four readers, redaction
//! before writing, one compressed file per chat, and archiving the same chat twice keeps one file.

use std::fs;
use std::io::Read as _;
use std::path::{Path, PathBuf};
use std::process::{Command, Output};

fn fixtures() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .unwrap()
        .join("raphael/tests/archive")
}

fn scratch(name: &str) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("eden-archive-{}-{name}", std::process::id()));
    let _ = fs::remove_dir_all(&dir);
    dir
}

fn archive(source: &str, from: &Path, to: &Path) -> Output {
    Command::new(env!("CARGO_BIN_EXE_eden"))
        .args(["raphael", "archive", "--source", source, "--from"])
        .arg(from)
        .arg("--to")
        .arg(to)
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

fn unpack(path: &Path) -> String {
    let mut out = String::new();
    ruzstd::decoding::StreamingDecoder::new(fs::File::open(path).unwrap())
        .unwrap()
        .read_to_string(&mut out)
        .unwrap();
    out
}

fn archived(root: &Path) -> Vec<PathBuf> {
    let mut out = Vec::new();
    let mut stack = vec![root.to_path_buf()];
    while let Some(d) = stack.pop() {
        for e in fs::read_dir(&d).unwrap() {
            let p = e.unwrap().path();
            if p.is_dir() {
                stack.push(p);
            } else {
                out.push(p);
            }
        }
    }
    out.sort();
    out
}

#[test]
fn archives_each_source_redacted_and_once() {
    let to = scratch("all");
    for source in ["claude-code", "omp", "claude-ai", "gabriel"] {
        let out = archive(source, &fixtures().join(source), &to);
        assert!(out.status.success(), "{source}: {}", text(&out));
    }

    let rel: Vec<String> = archived(&to)
        .iter()
        .map(|p| {
            p.strip_prefix(&to)
                .unwrap()
                .to_string_lossy()
                .replace('\\', "/")
        })
        .collect();
    assert_eq!(
        rel,
        [
            "claude-ai/2026-12/c0ffee00-0000-4000-8000-000000000003.jsonl.zst",
            "claude-code/2026-12/0b7f1c2e-1111-4a5b-9c3d-000000000001.jsonl.zst",
            "gabriel/2026-12/gabriel-2026-12-20-1.jsonl.zst",
            "omp/2026-12/01demo00-0000-7000-8000-000000000002.jsonl.zst",
        ],
        "one file per non-empty chat"
    );

    let cc = unpack(&to.join("claude-code/2026-12/0b7f1c2e-1111-4a5b-9c3d-000000000001.jsonl.zst"));
    let lines: Vec<&str> = cc.lines().collect();
    assert_eq!(lines.len(), 3, "header + user + assistant text only:\n{cc}");
    assert!(
        lines[0].contains(r#""source":"claude-code""#)
            && lines[0].contains("Plan the Raphael importer")
    );
    assert!(lines[1].contains("[redacted:api-key]") && lines[1].contains("[redacted:email]"));
    assert!(lines[2].contains("Start with the folder mapping."));

    let omp = unpack(&to.join("omp/2026-12/01demo00-0000-7000-8000-000000000002.jsonl.zst"));
    assert_eq!(omp.lines().count(), 3, "{omp}");
    assert!(omp.contains("password: [redacted:secret]") && omp.contains("Spike the toolkit"));

    let ai = unpack(&to.join("claude-ai/2026-12/c0ffee00-0000-4000-8000-000000000003.jsonl.zst"));
    assert!(
        ai.contains(r#""source":"claude""#) && ai.contains("[redacted:token]"),
        "{ai}"
    );

    let gab = unpack(&to.join("gabriel/2026-12/gabriel-2026-12-20-1.jsonl.zst"));
    assert!(
        gab.contains(r#""title":"Remember to renew the domain.""#),
        "title from the first message:\n{gab}"
    );

    let everything: String = archived(&to).iter().map(|p| unpack(p)).collect();
    for secret in [
        "FAKEFAKE",
        "ana@example.org",
        "hunter22",
        "ghp_FAKE",
        "private reasoning",
        "file contents",
        "subagent",
    ] {
        assert!(!everything.contains(secret), "{secret} reached the archive");
    }

    // Archiving again changes nothing.
    let again = archive("claude-code", &fixtures().join("claude-code"), &to);
    assert!(
        text(&again).contains("0 new, 0 updated, 1 unchanged"),
        "{}",
        text(&again)
    );
    assert_eq!(archived(&to).len(), 4);
}

#[test]
fn a_chat_that_grew_is_rewritten_in_place() {
    let to = scratch("grew");
    let src = scratch("grew-src");
    fs::create_dir_all(&src).unwrap();
    let chat = src.join("chat.jsonl");
    fs::copy(fixtures().join("gabriel/2026-12-20-capture.jsonl"), &chat).unwrap();
    assert!(archive("gabriel", &chat, &to).status.success());

    let mut more = fs::read_to_string(&chat).unwrap();
    more.push_str("{\"role\":\"user\",\"at\":\"2026-12-20T08:00:00-03:00\",\"text\":\"And the certificate.\"}\n");
    fs::write(&chat, more).unwrap();
    let out = archive("gabriel", &chat, &to);
    assert!(text(&out).contains("0 new, 1 updated"), "{}", text(&out));
    let files = archived(&to);
    assert_eq!(files.len(), 1);
    assert!(unpack(&files[0]).contains("And the certificate."));
}

#[test]
fn an_unreadable_source_file_is_reported_and_fails() {
    let to = scratch("bad");
    let src = scratch("bad-src");
    fs::create_dir_all(&src).unwrap();
    fs::write(src.join("conversations.json"), "not json").unwrap();
    let out = archive("claude-ai", &src, &to);
    assert_eq!(out.status.code(), Some(1), "{}", text(&out));
    assert!(text(&out).contains("not archived:"), "{}", text(&out));
}
