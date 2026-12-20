# Eden: contract for agents

Read [EDEN_GUIDE.md](EDEN_GUIDE.md) fully before changing anything. It is the build brief; this file is the short
contract.

- **Module boundary:** no module imports another module's code. Shared shapes live only in [contracts/](contracts/).
- **Ask the owner before:** deleting files, pushing, adding a dependency, vendoring third-party files, changing
  `LICENSE`, or deciding anything still open in [docs/decisions/_proposed/](docs/decisions/_proposed/).
- **Licenses:** copy or adapt only MIT, BSD, Apache-2.0 or CC BY material, with notices kept. Never copy GPL,
  AGPL or LGPL code. Unknown license means do not copy. Update [CREDITS.md](CREDITS.md) in the same commit.
- **Mikael:** it lives in its own repository (D017), installed by `eden angels sync` at the pin in
  [angels.toml](angels.toml). Never write inside `../mikael` or `.angels/`; changes to Mikael happen in its repository.
- **Imports:** every import from Machina Gygax or theOffice gets a line in [docs/fusion-log.md](docs/fusion-log.md).
  Never write inside `../machina_gygax` or `../theOffice`.
- **Evidence:** tag claims `[doc]`, `[code]`, `[run]` or `[INFERENCE]`. "Done" means a command ran and its output
  is recorded.
- **Secrets:** never in files. Only `.env.example` with placeholder names.
- **Reusable by anyone:** no owner-specific paths, IDs or names in module code; read them from configuration.
- **Style:** English; one `#` per file; relative links; tables for comparisons; fenced code with a language;
  one fact, one home.
