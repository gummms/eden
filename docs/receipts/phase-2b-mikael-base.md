# Phase 2b receipt: Mikael base from Machina Gygax

Machina Gygax at commit `21b9591` adapted into `mikael/`, with attribution, on 2026-12-15. Imports are listed in
[docs/fusion-log.md](../fusion-log.md).

| Check | Result | Evidence |
| --- | --- | --- |
| Imported tools keep working | 36 upstream tests pass, plus 2 new `mikael_setup` tests: 38 in total | `[run]` WSL Debian 13.5, Python 3.13.5: `python3 -m unittest discover -s tests` → `Ran 38 tests ... OK` |
| Same tests on Windows | 34 of 36 upstream tests pass; the 2 errors come from the fake `omp` fixture, a script Windows cannot execute | `[run]` Python 3.14.7: `WinError 193` in `test_omp_run` |
| `mikael setup` at each rigor | light 11 files, standard 11, high 12 (adds `.pace/gate/gates.json`) | `[run]` `mikael setup p-<rigor> --name ... --rigor <rigor> --delivery automation` |
| `icm_status validate` on each scaffold | `validation: clean` for all three | `[run]` `mikael validate` |
| `icm_gate` on a blank scaffold | Blocks: 10 findings on `01` (placeholders); the spec gate blocks on placeholders, missing criteria and target | `[run]` `mikael gate --step 01 --json`; test `test_each_rigor_validates_and_gates_block_only_on_blanks` |
| Never overwrites | `mikael setup` into a non-empty folder exits non-zero; `mikael/install` refuses a foreign `mikael` on PATH | `[run]` test `test_refuses_non_empty_target`; second `install` run → "already installed" |

## Found while adapting

- Gygax's light-rigor guidance says to keep skipped steps as `not-applicable`, but `icm_status` rejects a
  finished step after an unfinished one, and the light example (Pocket) marks them only when the owner reaches
  them. `mikael setup` therefore leaves `02`, `04` and `06` open at light rigor, each with a note that the owner
  may mark it `not-applicable`. `[run]` the first version that pre-marked them failed `validate` with 3 errors.

## Not done in 2b

- Roles, the build loop, the design annex, the second adapter and theOffice's lessons: phase 2c.
- A sample project through one full cycle: phase 2c, once the roles exist (EDEN_GUIDE.md §6.3 done-when).
