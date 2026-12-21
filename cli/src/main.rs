use std::path::PathBuf;
use std::process::ExitCode;

use clap::{Parser, Subcommand};

mod angels;
mod raphael;

#[derive(Parser)]
#[command(name = "eden", version, about = "Eden: setup and module tools")]
struct Cli {
    #[command(subcommand)]
    command: Command,
}

#[derive(Subcommand)]
enum Command {
    /// Raphael, the second-brain vault
    #[command(subcommand)]
    Raphael(RaphaelCommand),
    /// Angels that live in their own repositories, pinned in angels.toml
    #[command(subcommand)]
    Angels(AngelsCommand),
}

#[derive(Subcommand)]
enum AngelsCommand {
    /// Install each pinned angel (or only NAME) into .angels/, from Eden's root
    Sync { name: Option<String> },
}

#[derive(Subcommand)]
enum RaphaelCommand {
    /// Check a vault against Eden's vault (C1) and inbox (C2) contracts
    Validate { vault: PathBuf },
    /// Convert an existing vault into a new staging folder; the source is never changed
    Import {
        #[arg(long)]
        from: PathBuf,
        #[arg(long)]
        to: PathBuf,
        #[arg(long)]
        map: PathBuf,
    },
    /// Redact chats from one source and keep each as one compressed file in the archive repository (D018)
    Archive {
        #[arg(long, value_enum)]
        source: raphael::archive::Source,
        /// A file, or a folder searched for the source's files
        #[arg(long)]
        from: PathBuf,
        /// The archive repository (for example `brain-archive`), outside the vault
        #[arg(long)]
        to: PathBuf,
    },
    /// Distil archived chats and inbox captures into linked notes through the C3 alias `curator` (D018)
    Ingest {
        /// The vault, a Git repository: each run is one commit
        #[arg(long)]
        vault: PathBuf,
        /// The archive repository written by `eden raphael archive`
        #[arg(long)]
        archive: PathBuf,
        /// C3 base URL, for example http://127.0.0.1:8080/v1
        #[arg(long)]
        endpoint: String,
    },
}

fn main() -> ExitCode {
    let result = match Cli::parse().command {
        Command::Raphael(RaphaelCommand::Validate { vault }) => raphael::validate::run(&vault),
        Command::Raphael(RaphaelCommand::Import { from, to, map }) => {
            raphael::import::run(&from, &to, &map)
        }
        Command::Raphael(RaphaelCommand::Archive { source, from, to }) => {
            raphael::archive::run(source, &from, &to)
        }
        Command::Raphael(RaphaelCommand::Ingest {
            vault,
            archive,
            endpoint,
        }) => raphael::ingest::run(&vault, &archive, &endpoint),
        Command::Angels(AngelsCommand::Sync { name }) => {
            angels::run(std::path::Path::new("."), name.as_deref())
        }
    };
    match result {
        Ok(code) => code,
        Err(message) => {
            eprintln!("error: {message}");
            ExitCode::from(2)
        }
    }
}
