//! Raphael: vault validation and import. Rules come from `contracts/vault.schema.json` (C1) and
//! `contracts/c2-inbox.md` (C2).

pub mod archive;
pub mod import;
pub mod ingest;
pub mod link;
pub mod note;
pub mod redact;
pub mod schema;
pub mod validate;

use std::fs;
use std::path::{Path, PathBuf};

/// Every file under `root`, as (relative path with `/`, absolute path). Directories starting with `.` are
/// returned separately and not entered.
/// Files as (relative path, absolute path), and hidden folders as relative paths.
pub type Tree = (Vec<(String, PathBuf)>, Vec<String>);

pub fn walk(root: &Path) -> Result<Tree, String> {
    let mut files = Vec::new();
    let mut hidden = Vec::new();
    let mut stack = vec![root.to_path_buf()];
    while let Some(dir) = stack.pop() {
        let entries =
            fs::read_dir(&dir).map_err(|e| format!("cannot read {}: {e}", dir.display()))?;
        for entry in entries {
            let entry = entry.map_err(|e| e.to_string())?;
            let path = entry.path();
            let rel = relative(root, &path);
            let is_dir = entry.file_type().map_err(|e| e.to_string())?.is_dir();
            if entry.file_name().to_string_lossy().starts_with('.') {
                if is_dir {
                    hidden.push(rel);
                }
                continue;
            }
            if is_dir {
                stack.push(path);
            } else {
                files.push((rel, path));
            }
        }
    }
    files.sort();
    hidden.sort();
    Ok((files, hidden))
}

pub fn relative(root: &Path, path: &Path) -> String {
    let rel = path.strip_prefix(root).unwrap_or(path);
    rel.components()
        .map(|c| c.as_os_str().to_string_lossy().into_owned())
        .collect::<Vec<_>>()
        .join("/")
}
