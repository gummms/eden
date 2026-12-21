# C3 Model endpoint

Stub 0.1.0. Owner: Uriel.

An OpenAI-compatible HTTP endpoint (`/v1/chat/completions`, `/v1/models`) plus role aliases. Callers name an
alias, never a concrete model; the mapping from alias to model lives in harness or server configuration.

| Alias | Used for |
| --- | --- |
| `capture` | Title, tags and summary proposals for a capture |
| `librarian` | Search and `/ask` answers that cite note paths |
| `curator` | Raphael ingest: distils chats and captures into a title, brief, topic and terms with aliases, as JSON (D018) |
| `reviewer` | Gate checks and review passes |
| `implementation` | Coding work in step `05-implementation` |

When the endpoint is unreachable, callers queue work instead of failing (decision D6).
