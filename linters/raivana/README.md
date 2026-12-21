# raivana

[raivana](https://github.com/michaelcgood/raivana) reads the MCP server configs in a repository
(`.mcp.json`, `.cursor/mcp.json`, `.vscode/mcp.json`, `.gemini/settings.json`) and reports the
servers that, loaded together, let an AI agent read private data, take in untrusted content and send
data out: the "lethal trifecta" that turns one prompt injection into a data leak. It also flags
unpinned server packages and other config problems. It reads the files only; it never starts a
server.

Findings can be accepted, with a reason and an optional expiry date, in `.raivana-ignore.yml`.
