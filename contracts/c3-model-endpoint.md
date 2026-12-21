# C3 Model endpoint

Stub 0.2.0. Owner: Uriel.

An OpenAI-compatible HTTP endpoint (`/v1/chat/completions`, `/v1/models`) plus role aliases. Callers name an
alias, never a concrete model. A caller sends the model named in `EDEN_C3_<ALIAS>` (for example
`EDEN_C3_CURATOR=Qwen3.6-35B-A3B`), or the alias itself when that variable is unset, for a server that defines the
alias. A server that serves one model under its own name, like `llama-server`, needs the variable.

| Alias | Used for |
| --- | --- |
| `capture` | Title, tags and summary proposals for a capture |
| `librarian` | Search and `/ask` answers that cite note paths |
| `curator` | Raphael ingest: distils chats and captures into a title, brief, topic and terms with aliases, as JSON (D018) |
| `reviewer` | Gate checks and review passes |
| `implementation` | Coding work in step `05-implementation` |

When the endpoint is unreachable, callers queue work instead of failing (decision D6).
