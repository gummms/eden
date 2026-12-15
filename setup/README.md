# Eden setup

The root `eden` installer. Not built yet.

It will ask at most five questions (which modules, project name, vault path, server or not, language) and then
run each chosen module's own `install` script. It never overwrites a file; it reports differences instead.
Design source: [EDEN_GUIDE.md](../EDEN_GUIDE.md) §4.
