# n8n-mcp

MCP server that lets AI assistants build, validate, debug and run workflows on the stack's n8n instance. The stack runs the upstream [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) image; the companion skills live in `.claude/skills/n8n-mcp-skills/`.

## Quick Reference

| Item | Value |
|------|-------|
| Container | `n8n-mcp` |
| Image | Built from `n8n-mcp/Dockerfile` (upstream version pinned in the `FROM` line) |
| MCP endpoint from the host | `http://127.0.0.1:3001/mcp` (private mode) |
| MCP endpoint from other containers | `http://n8n-mcp:3000/mcp` |
| Health check | `http://127.0.0.1:3001/health` |
| Auth | `Authorization: Bearer <N8N_MCP_AUTH_TOKEN>` |
| Volume | `n8n_mcp_data` (`/app/data`) |
| Public route | None. Caddy does not expose it. |

## Start and Connect

`start_services.py` runs every step below on each start in private mode. `n8n_mcp.py` runs the same steps alone against a stack that is already up:

```bash
python n8n_mcp.py --env-file .env.local
```

| Step | Action | Skipped when |
|------|--------|--------------|
| 1 | Generate `N8N_MCP_AUTH_TOKEN` and append it to the env file | The env file has the token |
| 2 | Sign in to n8n and create an API key labeled `n8n-mcp`; append it as `N8N_API_KEY` | The env file has the key |
| 3 | Build and start the `n8n-mcp` container | Compose finds it up to date |
| 4 | Register the server in Open WebUI as an MCP tool server named `n8n` | Never; the entry is replaced in place |
| 5 | Write the `n8n-mcp` entry into `.mcp.json` for Claude Code | Never; other entries are kept |

Steps 2 and 4 sign in with `CBASS_LOGIN_EMAIL` plus `CBASS_N8N_PASSWORD` (n8n) and `CBASS_PASSWORD` (Open WebUI) from the env file. Without those variables the script prints the manual step: create the key under n8n **Settings > n8n API**, or add the server under Open WebUI **Admin Settings > External Tools** (type MCP, URL `http://n8n-mcp:3000/mcp`, bearer auth).

The script addresses the stack at `127.0.0.1`, not `localhost`. The stack binds IPv4 only, and `localhost` can resolve to `::1`, where an unrelated process may listen on the same port.

## Use

**Claude Code.** Restart Claude Code after the first run so it loads `.mcp.json`. The tools appear as `mcp__n8n-mcp__*`, and the skills as `n8n-mcp-skills:<name>`. `using-n8n-mcp-skills` routes to the right skill for a task.

**Open WebUI.** Open a chat, open the tools menu under the message box and enable `n8n`. Use a model with native function calling. Example request: "Build an n8n workflow that searches PubMed for new CRISPR papers every morning and stores the titles in a data table."

**Other MCP clients.** Point any streamable-HTTP MCP client at the host endpoint with the bearer token.

## Tools

Seven documentation tools work without n8n: `tools_documentation`, `search_nodes`, `get_node`, `validate_node`, `validate_workflow`, `search_templates`, `get_template`. With `N8N_API_KEY` set, the server adds the `n8n_*` management tools: create, read, update, delete, validate, autofix and test workflows; inspect executions; manage credentials, data tables and folders; audit the instance; deploy templates. `tools_documentation` returns the authoritative list for the running version.

## Configuration

The Dockerfile sets what the stack needs on top of the upstream image:

| Variable | Value | Reason |
|----------|-------|--------|
| `MCP_MODE` | `http` | Clients connect by URL instead of spawning a process |
| `WEBHOOK_SECURITY_MODE` | `permissive` | n8n is reached at a private Docker address, which the stricter SSRF modes reject |
| `N8N_MCP_TELEMETRY_DISABLED` | `true` | No usage statistics leave the machine |
| `N8N_MCP_VERSION_CHECK_DISABLED` | `true` | No call to the npm registry |
| `DISABLE_ENTERPRISE_TOOLS` | `true` | The stack runs n8n Community |

`docker-compose.yml` passes `AUTH_TOKEN`, `N8N_API_URL=http://n8n:5678` and `N8N_API_KEY`. Compose refuses to start the service without `N8N_MCP_AUTH_TOKEN`; step 1 creates it.

## Upgrade

Change the version in the `FROM` line of `n8n-mcp/Dockerfile` and rerun `python n8n_mcp.py --env-file .env.local`. Check the [upstream releases](https://github.com/czlonkowski/n8n-mcp/releases) for breaking changes first.

## Troubleshooting

| Symptom | Check |
|---------|-------|
| Compose reports `required variable N8N_MCP_AUTH_TOKEN is missing` | Run `n8n_mcp.py` (or `start_services.py`) once; it generates the token |
| Only seven tools appear | `N8N_API_KEY` is missing or revoked. Remove the line from the env file, delete the `n8n-mcp` key in n8n and rerun the script |
| `401` from `/mcp` | The client token differs from `N8N_MCP_AUTH_TOKEN`. Rerun the script; it rewrites `.mcp.json` and the Open WebUI entry |
| Open WebUI shows no `n8n` tools | Confirm the entry under Admin Settings > External Tools and that the chat has the tool server enabled |
| Logs | `docker compose -p localai logs -f n8n-mcp` |
