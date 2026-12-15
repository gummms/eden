use std::path::PathBuf;
use std::process::ExitCode;

use clap::{Parser, Subcommand};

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
}

fn main() -> ExitCode {
    let result = match Cli::parse().command {
        Command::Raphael(RaphaelCommand::Validate { vault }) => raphael::validate::run(&vault),
        Command::Raphael(RaphaelCommand::Import { from, to, map }) => {
            raphael::import::run(&from, &to, &map)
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
