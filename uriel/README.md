# Uriel

Home server and workstation: scripts and docs that turn a small machine into an always-on server, plus the workstation's local model server.

**Status:** not built. Planned for phase 4 in [EDEN_GUIDE.md](../EDEN_GUIDE.md) §7.

## Standalone setup

Not available yet. Will be `./install`.

## Workstation model server (manual, until phase 4)

The C3 endpoint on a Windows desktop: `llama-server` from a llama.cpp release (`win-cuda-13.5-x64` plus its
`cudart` zip, both checked against the release's SHA-256), installed per build with a `current` junction, and one
GGUF model served under its own name. Callers map C3 aliases to that name (`EDEN_C3_CURATOR=Qwen3.6-35B-A3B`) and
turn thinking off per request; the server leaves it on.

```powershell
C:\ai\llama.cpp\current\llama-server.exe -m C:\ai\models\Qwen3.6-35B-A3B-UD-Q4_K_M.gguf `
    --alias Qwen3.6-35B-A3B --host 127.0.0.1 --port 8080 -ngl 99 --n-cpu-moe 22 -c 32768
```

`--n-cpu-moe` keeps the expert weights of the first N layers in RAM. Tune it with `llama-bench -ngl 99 -ncmoe <N>`
from high to low and keep the lowest N before speed collapses: on Windows the driver spills into shared memory
instead of failing. On an RTX 3060 12 GB with 32 GB RAM (llama.cpp 1.2.0, `UD-Q4_K_M`): N=22 gives 594 t/s
prompt and 53 t/s generation; N=20 drops to 156 and 19.

## Integrations

See the "What each combination adds" table in [EDEN_GUIDE.md](../EDEN_GUIDE.md) §4.

## Credits

See [CREDITS.md](../CREDITS.md).
