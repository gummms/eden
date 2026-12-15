# Phase 0 receipt: machine setup

Steps from [docs/plan/eden-plan.md](../plan/eden-plan.md) "Phase 0: foundations", run on the desktop on
2026-12-15. Approved by the owner on 2026-12-15.

| Step | Result | Evidence |
| --- | --- | --- |
| Clone Machina Gygax read-only | Done, commit `21b9591` | `[run]` see [fusion-log.md](../fusion-log.md) |
| `eden` repository | Public at `github.com/gummms/eden` (SHA-256 object format) | `[run]` `git push` 0094249..277f5e2 |
| WSL2 Debian | Debian 13.5, default user `gustavo` (no sudo, no password yet) | `[run]` `cat /etc/debian_version` |
| omp in WSL | 19.6.1 in `~/.local/bin`, installed by the official script (signature verified) | `[run]` `omp --version` |
| Rust checks (Windows) | rustfmt and clippy components added; cargo-deny 0.22.3 installed. `cargo fmt --check`, `cargo clippy -D warnings`, `cargo deny check licenses` pass on the stub workspace | `[run]` 2026-12-15 |
| `omp_doctor.py` | 11 checks, 0 fail, 6 warn (no config or sessions before first login) | `[run]` below |
| Local model server (smoke test) | llama.cpp b13335 (CUDA 13.5, Windows) in `%USERPROFILE%\llama.cpp`, Qwen3-4B-Instruct-2507 Q4_K_M (Apache-2.0) in `%USERPROFILE%\models`, all layers on the RTX 3060, bound to the WSL host address only | `[run]` `GET /health` returned `{"status":"ok"}` |
| `omp -p` call, no login | omp provider `workstation` in `~/.omp/agent/models.yml` (`auth: none`) answered "Eden phase 0 ok" in 5.1 s | `[run]` `omp -p --model workstation/qwen3-4b-smoke ...`, exit 0 |
| `brain` private repository | Done, empty, at `github.com/gummms/brain` | `[run]` `gh repo create --private` |
| Obsidian on the desktop | Installed by the owner. The `brain` vault is created by Raphael's installer in phase 1, not by hand | `[doc]` owner, 2026-12-15 |
| Laptop work (Debian, Obsidian on the laptop) | Moved to Phase 4 ([D014](../decisions/accepted/D014-laptop-setup-in-phase-4.md)) | `[doc]` owner, 2026-12-15 |
| Telegram bot | Done by the owner: `@eden_gabriel_bot`. Token in the owner's password manager; chat ID noted by the owner outside the repo. Neither goes into any file | `[doc]` owner, 2026-12-15 |
| BotFather `/setjoingroups` set to Disable; Start pressed once in the bot's chat | Done, confirmed by the owner | `[doc]` owner, 2026-12-15 |

```text
check           status  detail
python          PASS    3.13.5
omp             PASS    /home/gustavo/.local/bin/omp
omp_version     PASS    omp/19.6.1
agent_dir       WARN    missing: /home/gustavo/.omp/agent
user_config     WARN    missing: /home/gustavo/.omp/agent/config.yml
project_config  WARN    missing: /mnt/c/src/me/machina_gygax/.omp/config.yml
context_file    PASS    /mnt/c/src/me/machina_gygax/AGENTS.md
mcp             WARN    no mcp.json (fine if you do not use MCP)
sessions        WARN    missing: /home/gustavo/.omp/agent/sessions
icm_tree        WARN    no .pace/ tree
tools           PASS    4 core tools present

11 checks · 0 fail · 6 warn
```

## Notes

- omp skips a keyless custom provider unless it declares `auth: none`; without it `omp -p` waits with no model
  instead of failing `[run]`.
- The WSL host address (`172.26.224.1` here) can change when WSL restarts. Uriel's workstation profile binds
  `llama-server` to the VPN address and serves the real model (Qwen3.6-35B-A3B) instead.
