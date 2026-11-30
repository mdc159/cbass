---
description: Prime context for CBass, a self-hosted AI stack and learning platform.
argument-hint: "[focus]"
---

# Prime: CBass

CBass uses a Python launcher and Docker Compose to bring up workflow automation, AI tools, and data services for local use and education. Caddy provides public HTTPS, the Next.js dashboard links to services, and a Python function connects Open WebUI to n8n. Donna is a separate Telegram and voice integration with its own development commands.

Focus: $ARGUMENTS (if empty, cover the stack at overview level)

## Run

`git ls-files | head -100`

## Read

1. `README.md` — Overview, Quick Start, Deployment Profiles, and Common Operations.
2. `CLAUDE.md` — Educational Purpose, Deployment, and Important Constraints; the repo's rules and operating context.
3. `.omp/prompts/conditional_docs.md` — Choose further reading by task; do not read every entry.
4. `docs/README.md` — Map of maintained setup, service, and operational docs.
5. `docs/architecture/overview.md` — Service layers, chat/RAG traffic, and Docker networking.
6. `docs/services/README.md` — Service inventory and local versus public URLs.
7. `start_services.py` — Read `main` for preflight, Supabase bootstrap, and startup order.
8. `docker-compose.yml` — Read the includes, shared anchors, and service names; inspect individual service blocks only as needed.
9. `Caddyfile` — Public hostnames, reverse proxies, and additional route configuration.
10. `dashboard/package.json` — Dashboard stack and development, lint, and build scripts.

## Focus areas

- `deploy` — Read `docs/deployment/local-dev.md`, `docs/deployment/vps-setup.md`, `docker-compose.override.private.yml`, and `docker-compose.override.public.yml`.
- `services` — Read the relevant page from `docs/services/README.md` and the corresponding Compose service block.
- `ops` — Read `docs/operations/README.md` and `docs/operations/troubleshooting.md`.
- `n8n` — Read `docs/services/n8n.md`, `docs/services/open-webui.md`, and `n8n_pipe.py`.
- `flowise` — Read `flowise/README.md`, `docs/services/flowise.md`, and `docs/services/flowise-enhanced-mcp.md`.
- `data` — Read `docs/services/supabase.md`, `docs/services/qdrant.md`, and `docs/services/neo4j.md`.
- `ollama` — Read `docs/services/ollama.md` and the Apple Silicon section of `CLAUDE.md`.
- `dashboard` — Read `docs/DASHBOARD_REFERENCE.md`, `dashboard/lib/services.ts`, and `dashboard/app/api/health/route.ts`.
- `donna` — Read `donna/Makefile`, `donna/bot.py`, and `donna/gateway/server.py`.
- `education` — Read `docs/getting-started/first-workflow.md` and `docs/getting-started/biology-projects.md`.
- Other focus text — Match it against the conditional guide and read only relevant files.

## Hard rules

- Use `env.example` as the environment template; never commit secrets or use an at sign in the PostgreSQL password.
- Use container DNS for container-to-container requests. Keep local/private and public/Caddy routing distinct.
- Keep the matching service, deployment, or architecture documentation in sync when changing stack behavior; see `docs/CONTRIBUTING_DOCS.md`.

## Summarize

- **Purpose**: What the stack provides and who learns with it.
- **Architecture**: The Compose startup sequence, service layers, and focus-area integration points.
- **Key files**: Which files own startup, routing, and the selected feature.
- **How to run and test**: Local startup, service status as a smoke check, and component-level checks where documented. Report commands; do not start services while priming.
