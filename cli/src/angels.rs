//! `eden angels sync`: install the angels that live in their own repositories (D017), each at the tag and
//! commit pinned in `angels.toml`. Shells out to `git` and `sh`; never edits an angel's code.

use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};

use serde::Deserialize;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Pin {
    pub repo: String,
    pub tag: String,
    pub commit: String,
}

const NO_SHELL: &str = "the angel installers need a POSIX shell (`sh`): install Git for Windows (Git Bash) \
                        or run in WSL";

/// Syncs every angel in `<root>/angels.toml`, or only `name`. Exit 1 when a pin or installer fails.
pub fn run(root: &Path, name: Option<&str>) -> Result<ExitCode, String> {
    let file = root.join("angels.toml");
    let text =
        fs::read_to_string(&file).map_err(|e| format!("cannot read {}: {e}", file.display()))?;
    let pins: BTreeMap<String, Pin> =
        toml::from_str(&text).map_err(|e| format!("{}: {e}", file.display()))?;
    let chosen: Vec<(&String, &Pin)> = match name {
        Some(n) => vec![
            pins.get_key_value(n)
                .ok_or_else(|| format!("no angel named {n:?} in {}", file.display()))?,
        ],
        None => pins.iter().collect(),
    };
    // Checked before any clone, so a missing shell never leaves a half-installed angel.
    if Command::new("sh").args(["-c", "exit 0"]).status().is_err() {
        eprintln!("error: {NO_SHELL}");
        return Ok(ExitCode::FAILURE);
    }
    let angels = std::path::absolute(root.join(".angels")).map_err(|e| e.to_string())?;
    let mut failed = false;
    for (name, pin) in chosen {
        if let Err(message) = sync_one(&angels, name, pin) {
            eprintln!("error: {name}: {message}");
            failed = true;
        }
    }
    Ok(if failed {
        ExitCode::FAILURE
    } else {
        ExitCode::SUCCESS
    })
}

fn sync_one(angels: &Path, name: &str, pin: &Pin) -> Result<(), String> {
    let dir = angels.join(name);
    let bin = angels.join("bin");
    if head(&dir).as_deref() == Some(pin.commit.as_str()) && bin.join(name).exists() {
        println!("{name}: up to date at {} ({})", pin.tag, short(&pin.commit));
        return Ok(());
    }
    // .angels/ is Eden's own git-ignored cache: a checkout at another pin is replaced, never edited.
    remove(&dir)?;
    git(&[
        "clone",
        "--quiet",
        "--depth",
        "1",
        "--branch",
        &pin.tag,
        &pin.repo,
        &dir.to_string_lossy(),
    ])?;
    let got = head(&dir).unwrap_or_default();
    if got != pin.commit {
        remove(&dir)?;
        return Err(format!(
            "tag {} is at commit {got}, but angels.toml pins {}; refusing it (tags can move)",
            pin.tag, pin.commit
        ));
    }
    let status = Command::new("sh")
        .arg(dir.join("install"))
        .arg(&bin)
        .status()
        .map_err(|_| NO_SHELL.to_string())?;
    if !status.success() {
        return Err(format!("its installer failed ({status})"));
    }
    println!("{name}: installed {} ({})", pin.tag, short(&pin.commit));
    Ok(())
}

fn head(dir: &Path) -> Option<String> {
    let out = Command::new("git")
        .arg("-C")
        .arg(dir)
        .args(["rev-parse", "HEAD"])
        .output()
        .ok()?;
    out.status
        .success()
        .then(|| String::from_utf8_lossy(&out.stdout).trim().to_string())
}

fn git(args: &[&str]) -> Result<(), String> {
    let out = Command::new("git")
        .args(args)
        .output()
        .map_err(|e| format!("cannot run git: {e}"))?;
    if out.status.success() {
        Ok(())
    } else {
        Err(format!(
            "git {} failed: {}",
            args[0],
            String::from_utf8_lossy(&out.stderr).trim()
        ))
    }
}

fn remove(dir: &PathBuf) -> Result<(), String> {
    match fs::remove_dir_all(dir) {
        Err(e) if e.kind() != std::io::ErrorKind::NotFound => {
            Err(format!("cannot remove {}: {e}", dir.display()))
        }
        _ => Ok(()),
    }
}

fn short(commit: &str) -> &str {
    &commit[..commit.len().min(12)]
}
