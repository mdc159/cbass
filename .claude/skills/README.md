# Project Skills

Claude Code loads every skill folder in this directory.

| Folder | Content |
|--------|---------|
| `n8n-mcp-skills/` | The n8n skills from [czlonkowski/n8n-skills](https://github.com/czlonkowski/n8n-skills), companion to the stack's `n8n-mcp` server. Version: `n8n-mcp-skills/.claude-plugin/plugin.json`. |
| `cbass-context-v1-0-0/`, `onboard-v1.0.0/` | CBass project context and onboarding. |
| `lsp-*/` | LSP navigation patterns. |

## n8n skills

`n8n-mcp-skills/skills/` holds 15 skills. `using-n8n-mcp-skills` is the router: it names the skill that fits the task at hand (expressions, node configuration, validation, Code nodes, AI agents, error handling, sub-workflows, self-hosting and others). The skills expect the `n8n-mcp` MCP server, which `n8n_mcp.py` starts and registers in `.mcp.json` (see `docs/services/n8n-mcp.md`).

The upstream hooks layer and `mcp.json` are not vendored. The hooks run shell scripts on every matching tool call, and `mcp.json` points at the hosted n8n-mcp.com service instead of the stack's own server.

To upgrade, download a newer upstream release and replace `n8n-mcp-skills/skills/` and `n8n-mcp-skills/.claude-plugin/` with its copies.

## Cursor

`setup-cursor-rules.sh` and `setup-cursor-rules.ps1` convert the n8n skills to Cursor MDC rules. They know the seven original skills by name; `CURSOR_SETUP.md` describes the format.
