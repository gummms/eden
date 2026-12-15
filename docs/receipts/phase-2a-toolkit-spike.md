# Phase 2a receipt: omp and design-toolkit spike

The spike from [EDEN_GUIDE.md](../../EDEN_GUIDE.md) §6.3, run on 2026-12-15 in WSL (Debian 13.5) with omp
19.6.1 and a local Qwen3-4B-Instruct (Q4_K_M, 32K context) served by llama.cpp b13335. Scratch project:
`~/spike/proj` in WSL, outside Eden. Nothing from intent, impeccable or graphify was copied into Eden.

| Check | Result | Evidence |
| --- | --- | --- |
| intent license | **CC0-1.0** (public-domain dedication), at commit `1c89261` | `[run]` GitHub API `license.spdx_id`; `LICENSE` reads "CC0 1.0 Universal" |
| impeccable under omp | **Pass.** impeccable ships an omp build at `.omp/skills/impeccable/` (commit `a5e8518`); omp discovers it | `[run]` `omp read skill://impeccable` → the skill file |
| impeccable's engine | **Pass.** The bundled launcher downloads a checksum-verified platform binary and needs no Node; it is harness-independent | `[run]` `scripts/impeccable --version` → `4.13.16` |
| intent under omp | **Pass.** Its 18 `skills/<name>/SKILL.md` folders load from `.omp/skills/` (or `.agents/skills/`) | `[run]` `omp read skill://journey` → the skill file; a missing name lists all 19 available skills |
| Model sees the catalog | **Pass** | `[run]` `omp -p` listed all 19 skill names |
| Model loads a skill | **Pass at 32K context.** The model called `read` on `skill://journey` and quoted its heading "# Journey". At 16K the same call overflowed (skill about 12K tokens plus the system prompt) | `[run]` `omp -p --mode json`: 6 `read` tool events, answer "The first markdown heading ... is: # Journey." |
| graphify under omp | **Pass with `--platform agents`** (writes `.agents/skills/graphify/`). `--platform pi` writes `.pi/skills/`, which omp 19.6.1 does not read by default | `[run]` `omp read skill://graphify` found the agents install, not the pi one |
| graphify CLI without an LLM | **Pass** | `[run]` `graphify update .` on `cli/src`: 96 nodes, 193 edges, 10 communities |

## Limits

- The 4B model is a smoke-test model. It first answered from the catalog description without reading the skill;
  it read the skill only when told to. Whether a role follows a 12K-token skill well is a model question for
  phase 4 (Qwen3.6-35B-A3B) or a cloud model, not an omp question. `[INFERENCE]`
- Skills that run scripts (impeccable's engine) need the bash tool in the role's closed tool list.
