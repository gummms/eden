//! `eden angels sync` (D017): installs a pinned angel, refuses a tag that no longer matches its pinned commit,
//! and fails clearly without a POSIX shell. A local bare repository stands in for the remote; no network.

use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Output};

fn scratch(name: &str) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("eden-angels-{}-{name}", std::process::id()));
    let _ = fs::remove_dir_all(&dir);
    fs::create_dir_all(&dir).unwrap();
    dir
}

fn git(dir: &Path, args: &[&str]) -> String {
    let out = Command::new("git")
        .arg("-C")
        .arg(dir)
        .args(["-c", "user.name=t", "-c", "user.email=t@example.invalid"])
        .args(args)
        .output()
        .unwrap();
    assert!(out.status.success(), "git {args:?}: {}", text(&out));
    String::from_utf8_lossy(&out.stdout).trim().to_string()
}

fn text(o: &Output) -> String {
    format!(
        "{}{}",
        String::from_utf8_lossy(&o.stdout),
        String::from_utf8_lossy(&o.stderr)
    )
}

/// A bare "remote" holding an angel whose installer writes `<bin>/angel`; returns (url, tagged commit).
fn remote(root: &Path) -> (String, String) {
    let work = root.join("work");
    fs::create_dir_all(&work).unwrap();
    git(&work, &["init", "-q", "-b", "main"]);
    fs::write(
        work.join("install"),
        "#!/bin/sh\nset -eu\nmkdir -p \"$1\"\necho angel > \"$1/angel\"\n",
    )
    .unwrap();
    git(&work, &["add", "."]);
    git(&work, &["commit", "-q", "-m", "one"]);
    git(&work, &["tag", "v0.1.0"]);
    let commit = git(&work, &["rev-parse", "HEAD"]);
    let bare = root.join("remote.git");
    git(
        root,
        &["clone", "-q", "--bare", "work", bare.to_str().unwrap()],
    );
    (bare.to_string_lossy().into_owned(), commit)
}

fn eden_root(root: &Path, url: &str, commit: &str) -> PathBuf {
    let eden = root.join("eden");
    fs::create_dir_all(&eden).unwrap();
    fs::write(
        eden.join("angels.toml"),
        format!("[angel]\nrepo = '{url}'\ntag = \"v0.1.0\"\ncommit = \"{commit}\"\n"),
    )
    .unwrap();
    eden
}

fn sync(cwd: &Path) -> Command {
    let mut c = Command::new(env!("CARGO_BIN_EXE_eden"));
    c.args(["angels", "sync"]).current_dir(cwd);
    c
}

#[test]
fn installs_the_pinned_angel_then_is_a_no_op() {
    let root = scratch("install");
    let (url, commit) = remote(&root);
    let eden = eden_root(&root, &url, &commit);

    let first = sync(&eden).output().unwrap();
    assert!(first.status.success(), "{}", text(&first));
    assert!(text(&first).contains("angel: installed v0.1.0"));
    assert_eq!(
        fs::read_to_string(eden.join(".angels/bin/angel")).unwrap(),
        "angel\n"
    );

    let second = sync(&eden).output().unwrap();
    assert!(second.status.success(), "{}", text(&second));
    assert!(text(&second).contains("angel: up to date"));
}

#[test]
fn refuses_a_tag_that_is_not_at_the_pinned_commit() {
    let root = scratch("pin");
    let (url, commit) = remote(&root);
    let wrong: String = commit
        .chars()
        .map(|c| if c == '0' { '1' } else { '0' })
        .collect();
    let eden = eden_root(&root, &url, &wrong);

    let out = sync(&eden).output().unwrap();
    assert_eq!(out.status.code(), Some(1), "{}", text(&out));
    assert!(text(&out).contains("refusing it"), "{}", text(&out));
    assert!(!eden.join(".angels/angel").exists());
    assert!(!eden.join(".angels/bin/angel").exists());
}

#[test]
fn unknown_angel_is_an_error() {
    let root = scratch("unknown");
    let eden = eden_root(&root, "unused", "0");
    let out = sync(&eden).arg("nobody").output().unwrap();
    assert_eq!(out.status.code(), Some(2), "{}", text(&out));
}

#[test]
fn fails_clearly_without_a_shell() {
    let root = scratch("noshell");
    let (url, commit) = remote(&root);
    let eden = eden_root(&root, &url, &commit);

    let out = sync(&eden)
        .env("PATH", root.join("empty"))
        .output()
        .unwrap();
    assert_eq!(out.status.code(), Some(1), "{}", text(&out));
    assert!(text(&out).contains("POSIX shell"), "{}", text(&out));
    assert!(!eden.join(".angels").exists());
}
