# eden CLI

The root `eden` binary (Rust, decision [D009](../docs/decisions/accepted/D009-languages-by-part.md)). Not built yet.

It will ask at most five questions (which modules, project name, vault path, server or not, language) and then
run each chosen module's own installer. It also carries `eden raphael validate <vault>`. It never overwrites a
file; it reports differences instead. Design source: [EDEN_GUIDE.md](../EDEN_GUIDE.md) §4.
