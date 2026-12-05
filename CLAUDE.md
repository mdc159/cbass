# CBass - Self-Hosted AI Stack

## Project Overview

CBass is a self-hosted AI Docker Compose orchestration platform - a fork/enhancement of n8n's self-hosted-ai-starter-kit. It combines AI and database services into a cohesive local infrastructure stack.

## Educational Purpose

**This site serves as an educational tutorial platform for teaching AI tools and services.**

The primary learner is studying **biology**, so projects and examples should interweave:
- Learning how to use the AI/automation tools (n8n, Open WebUI, etc.)
- Applying them to biology-related problems and workflows

### Biology + AI Project Ideas

| Tool | Biology Application |
|------|---------------------|
| **n8n** | Automate literature searches, monitor PubMed for new papers, parse research PDFs |
| **Open WebUI + Ollama** | Chat with biology textbooks, explain complex concepts, quiz preparation |
| **Neo4j** | Build knowledge graphs of metabolic pathways, gene interactions, taxonomies |
| **Supabase** | Store and query experimental data, species databases, lab inventory |
| **n8n-mcp** | Have an AI assistant build and debug n8n workflows (e.g., a flashcard generator) from a plain-language description |
| **SearXNG** | Privacy-focused research searches across academic sources |
| **Qdrant** | Semantic search over biology papers, find similar research |
| **Langfuse** | Track learning progress, analyze chat interactions |

### Learning Progression
1. **Basics**: Navigate dashboard, understand what each service does
2. **Chat**: Use Open WebUI to ask biology questions, learn prompt engineering
3. **Automation**: Build first n8n workflow (e.g., daily biology fact emailer)
4. **Data**: Store biology data in Supabase, query it
5. **Knowledge Graphs**: Model biological relationships in Neo4j
6. **RAG**: Build a biology study assistant with document retrieval
7. **Advanced**: Combine multiple services into complex biology research tools

## Documentation

Comprehensive documentation is available in the `docs/` directory:

| Section | Content |
|---------|---------|
| [docs/getting-started/](docs/getting-started/) | Quick start, first workflow, biology projects |
| [docs/deployment/](docs/deployment/) | Local dev and VPS deployment guides |
| [docs/services/](docs/services/) | Per-service documentation (11 services) |
| [docs/architecture/](docs/architecture/) | System design and diagrams |
| [docs/operations/](docs/operations/) | Common tasks, backup, troubleshooting |

### Claude Code Onboarding

Use the `/onboard` command to quickly load project context:

```
/onboard           # Full project context
/onboard n8n       # Focus on n8n workflows
/onboard deploy    # Focus on deployment
/onboard data      # Focus on data layer
```

For a shorter snapshot, use `/cbass-context` (focus areas: deploy, services, ops).

## Current Todo

### In Progress
- [ ] Create n8n owner account (user management was reset)

### Next Up
- [ ] Re-import backed up workflow from `/tmp/n8n-backup.json`
- [ ] Write services overview tutorial for biology student
- [ ] First biology project: Build a simple n8n workflow

### Completed
- [x] Local stack: Flowise removed; n8n-mcp container and n8n skills installed; Open WebUI connected to n8n through n8n-mcp (2026-12-05)
- [x] n8n-mcp issues investigated (see `issues/n8n-mcp-issues.md`)
- [x] Documentation restructured (consolidated 5 deployment guides, added 11 service docs)
- [x] Onboarding skill created (`/onboard` command)
- [x] Video landing page added to dashboard
- [x] OpenCode service removed from dashboard
- [x] Local/GitHub/VPS repos synced
- [x] Added educational purpose to CLAUDE.md
- [x] Added .env sync reminder to constraints
- [x] UI Designer Pipeline workflow rebuilt (`CYfLRw6IPTJ7tfcD`)
- [x] Unified .env file for local and VPS (synced via `scp cbass:/opt/cbass/.env`)
  - [x] Fixed broken Supabase keys (ANON_KEY, SERVICE_ROLE_KEY)
  - [x] Added KALI_HOSTNAME to both environments
  - [x] Generated new SSH key (`~/.ssh/cbass_vps`) and updated SSH config

## Apple Silicon Configuration

**Hardware**: Apple M4 Pro, 24GB unified memory

CBass runs on Apple Silicon using system Ollama (Homebrew) with `--profile none` — Docker cannot access the Metal GPU.

### System Ollama Environment Variables

These are set in the launchd plist at `~/Library/LaunchAgents/homebrew.mxcl.ollama.plist` and should match the `x-ollama` anchor in `docker-compose.yml`:

| Variable | Value | Purpose |
|----------|-------|---------|
| `OLLAMA_FLASH_ATTENTION` | `1` | Flash attention for faster inference |
| `OLLAMA_KV_CACHE_TYPE` | `q8_0` | Quantized KV cache (halves memory vs fp16) |
| `OLLAMA_CONTEXT_LENGTH` | `8192` | Default context window |
| `OLLAMA_MAX_LOADED_MODELS` | `2` | Max concurrent models |
| `OLLAMA_MODELS` | `/Volumes/Storage` | Model storage on external SSD |

### Service URLs (--profile none)

| Service | Reaches Ollama via |
|---------|--------------------|
| Open WebUI | `http://host.docker.internal:11434` (set in `docker-compose.override.private.yml`) |
| n8n | Credential: Host `host.docker.internal`, Port `11434` |
| Direct API | `http://localhost:11434` |

### Commands

| Command | Purpose |
|---------|---------|
| `/cbass-ollama` | Audit/sync plist env vars against docker-compose.yml |
| `/cbass-ollama "sync"` | Write missing env vars to plist, restart Ollama |
| `/cbass-ollama "audit"` | Run memory math, optimize model context windows |
| `/ollama-optimize` | Global model optimization (not CBass-specific) |

## n8n MCP Server

The local stack runs [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) as the `n8n-mcp` container. It gives AI assistants node documentation, workflow validation and full management of the n8n instance (workflows, executions, credentials, data tables). Full reference: [docs/services/n8n-mcp.md](docs/services/n8n-mcp.md).

| Item | Value |
|------|-------|
| Image | `n8n-mcp/Dockerfile` (upstream `ghcr.io/czlonkowski/n8n-mcp`, version pinned in the `FROM` line) |
| MCP endpoint (host) | `http://127.0.0.1:3001/mcp` |
| MCP endpoint (containers) | `http://n8n-mcp:3000/mcp` |
| Auth | Bearer token `N8N_MCP_AUTH_TOKEN` (env file) |
| n8n access | `N8N_API_URL=http://n8n:5678` with `N8N_API_KEY` (env file) |
| Setup script | `n8n_mcp.py` (run by `start_services.py`; also runs alone) |

`n8n_mcp.py` generates the token, creates the n8n API key, starts the container, registers the server in Open WebUI (Admin Settings > External Tools) and writes the `n8n-mcp` entry into `.mcp.json` for Claude Code. Every step is skipped when already done, so rerunning is safe:

```bash
python n8n_mcp.py --env-file .env.local
```

To upgrade, change the version in `n8n-mcp/Dockerfile` and rerun the script.

### n8n Skills

`.claude/skills/n8n-mcp-skills/` holds the companion skills from [czlonkowski/n8n-skills](https://github.com/czlonkowski/n8n-skills) (version in `.claude-plugin/plugin.json`). Claude Code loads them as `n8n-mcp-skills:<skill>`. Start with `using-n8n-mcp-skills`, which routes to the others. To upgrade, replace the `skills/` and `.claude-plugin/` folders with the ones from a newer upstream release. The upstream hooks layer and its `mcp.json` (which points at the hosted n8n-mcp.com service) are left out on purpose: the stack uses its own server.

### Usage Notes

- Verify a node type with `search_nodes` before using it. For Google Gemini, the node is `@n8n/n8n-nodes-langchain.lmChatGoogleGemini`.
- Manage credentials with `n8n_manage_credentials`. n8n never returns stored secret values through its API.
- In Open WebUI, enable the `n8n` tool server in a chat (the tools menu under the message box) with a model that supports native function calling.

## Infrastructure

- **Domain**: `cbass.space` - registered and managed at Amazon (Route 53)
- **VPS Hosting**: Hostinger
- **VPS IP**: `191.101.0.164`
- **VPS Hostname**: `sebastian`
- **SSH Access**: `ssh cbass` (uses key at `~/.ssh/cbass_vps`)
- **Deployment Path**: `/opt/cbass`
- **Orchestration**: Docker Compose with project name `localai`

## Live Services (cbass.space)

| Subdomain | Service | Status |
|-----------|---------|--------|
| `cbass.space` | Dashboard (Next.js AI Command Center) | Running |
| `www.cbass.space` | Redirect to cbass.space | Running |
| `n8n.cbass.space` | n8n Workflow Automation | Running |
| `openwebui.cbass.space` | Open WebUI Chat | Running |
| `flowise.cbass.space` | Flowise Visual Builder | Running (VPS only; not part of the local stack) |
| `supabase.cbass.space` | Supabase Studio | Running |
| `langfuse.cbass.space` | Langfuse Observability | Running |
| `neo4j.cbass.space` | Neo4j Browser | Running |
| `searxng.cbass.space` | SearXNG Search | Running |
| `kali.cbass.space` | Kali Linux Desktop (KasmWeb) | Running |

## VPS Resources

- **OS**: Ubuntu (Linux 5.15.0-164-generic)
- **Disk**: 97GB total, ~46GB used (48%)
- **Memory**: 7.8GB total, ~5.2GB used
- **Containers**: 28 running services

## Core Services

| Service | Port | Purpose |
|---------|------|---------|
| **Dashboard** | 3002 (local) | Next.js AI Command Center with video landing |
| **n8n** | 5678 | Workflow automation & AI agent building |
| **Open WebUI** | 8080 | Chat interface for LLMs |
| **Supabase** | 8000 | Postgres DB, vector store (pgvector), auth |
| **Ollama** | 11434 | Local LLM inference |
| **n8n-mcp** | 3001 (local) | MCP server: AI assistants build and operate n8n workflows |
| **Qdrant** | 6333 | Vector database for RAG |
| **Neo4j** | 7474/7687 | Knowledge graphs |
| **SearXNG** | 8081 | Meta search engine |
| **Langfuse** | 3000 | LLM observability & tracing |
| **Kali** | 6901 | Browser-based Kali Linux (KasmWeb) |
| **Updater** | 9000 | Webhook-triggered container updates |
| **Caddy** | 80/443 | Reverse proxy with auto-TLS |

## Key Files

| File | Purpose |
|------|---------|
| `start_services.py` | Main entry point - clones Supabase, starts stack |
| `docker-compose.yml` | Container orchestration with profile support |
| `docker-compose.override.private.yml` | Development mode (localhost ports, local dashboard URLs, n8n secure cookie off) |
| `docker-compose.override.public.yml` | Production mode (only 80/443 via Caddy, production dashboard URLs) |
| `docker-compose.override.private.supabase.yml` | Supabase port bindings for local dev |
| `dashboard/lib/services.ts` | Shared service URL config (reads `NEXT_PUBLIC_*_URL` env vars) |
| `Caddyfile` | Reverse proxy routing with auto-TLS |
| `n8n_pipe.py` | Optional Open WebUI pipe that sends a chat to an n8n webhook workflow |
| `n8n_mcp.py` | Starts n8n-mcp and connects it to n8n, Open WebUI and Claude Code |
| `n8n-mcp/Dockerfile` | n8n MCP server image (pinned upstream version) |
| `env.example` | Environment template (copy to `.env`) |

## Directory Structure

```
CBass/
├── start_services.py        # Main orchestrator
├── docker-compose.yml       # Service definitions
├── Caddyfile               # Reverse proxy config
├── n8n_pipe.py             # Open WebUI → n8n bridge
├── dashboard/              # Next.js AI Command Center
│   ├── app/               # Next.js app router pages
│   ├── components/        # UI components (shadcn/ui)
│   ├── public/            # Static assets (bg.mp4 video)
│   └── Dockerfile         # Container build
├── scripts/                # Webhook automation
│   ├── hooks.json         # Webhook configuration
│   └── update-container.sh # Container update script
├── supabase/               # Auto-cloned on first run
├── n8n/backup/             # Pre-built RAG workflows
├── n8n-tool-workflows/     # Additional workflow imports
├── n8n_mcp.py              # Starts n8n-mcp, connects it to n8n, Open WebUI, Claude Code
├── n8n-mcp/                # Dockerfile for the n8n MCP server
├── searxng/                # SearXNG config (generated)
└── .claude/                # Claude Code config
    ├── agents/            # LSP-aware agents
    ├── skills/            # Reusable patterns
    └── hooks/             # Automated checks
```

## Deployment

### Profiles (GPU Support)
- `cpu` - CPU-only inference
- `gpu-nvidia` - NVIDIA GPU acceleration
- `gpu-amd` - AMD GPU acceleration
- `none` - No local LLM (external API only)

### Environment Modes
- **Private** (development): All ports exposed locally, dashboard links to `localhost`, n8n secure cookies disabled
- **Public** (production): Only 80/443 via Caddy with auto-TLS, dashboard links to `*.cbass.space`

The `--environment` flag drives the dashboard build: service card URLs are baked in at build time via `NEXT_PUBLIC_*_URL` build args in the compose overrides. Private mode uses `localhost:PORT`, public mode uses `https://service.cbass.space`.

### Commands
```bash
# Development (local)
python start_services.py --profile gpu-nvidia --environment private

# Production (VPS)
python start_services.py --profile gpu-nvidia --environment public
```

## User Flow

```
Open WebUI (:8080) → n8n-mcp (:3001) → n8n API (:5678)     build and run workflows from chat
Claude Code        → n8n-mcp (:3001) → n8n API (:5678)     same tools, plus the n8n skills

Open WebUI (:8080) → n8n_pipe.py → n8n webhook (:5678)     optional: chat with one workflow
                                        ↓
                    ┌───────────────────┼───────────────────┐
                    ↓                   ↓                   ↓
               Ollama             Supabase              Qdrant
            (LLM inference)    (DB/vectors)        (vector search)
```

## Configuration

### Environment Variables (in `.env`)
- **Required**: `N8N_ENCRYPTION_KEY`, `POSTGRES_PASSWORD`, `JWT_SECRET`, `ANON_KEY`, `SERVICE_ROLE_KEY`
- **Hostnames**: `N8N_HOSTNAME`, `WEBUI_HOSTNAME`, `DASHBOARD_HOSTNAME`, `KALI_HOSTNAME`, etc.
- **Dashboard**: `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` (runtime), plus `NEXT_PUBLIC_*_URL` service URLs (build-time, set in compose overrides)
- **Kali**: `KALI_VNC_PW` (VNC password for Kali desktop, login user is `kasm_user`)
- **Langfuse**: `CLICKHOUSE_PASSWORD`, `MINIO_ROOT_PASSWORD`
- **Neo4j**: `NEO4J_AUTH=neo4j/password` (username must be `neo4j`)

### Important Constraints
- Never use `@` in `POSTGRES_PASSWORD` (breaks URI parsing)
- `.env` is gitignored - never commit secrets
- Copy from `env.example` as template

### Environment File Sync

**One `.env` to rule them all** - The same `.env` file is used for both local development and VPS production. The VPS copy at `/opt/cbass/.env` is the source of truth.

**Why this works:**
- Hostnames like `n8n.cbass.space` work from anywhere (local browser hits VPS)
- All secrets are shared between environments
- No drift between local and production configs

**Sync Commands:**
```bash
# Pull latest from VPS to local
scp cbass:/opt/cbass/.env /home/mdc159/projects/cbass/.env

# Push local changes to VPS
scp /home/mdc159/projects/cbass/.env cbass:/opt/cbass/.env

# After changes on VPS, restart affected services
ssh cbass "cd /opt/cbass && docker compose -p localai restart [service]"
```

**SSH Setup:**
```bash
# SSH config (~/.ssh/config)
Host cbass
    HostName 191.101.0.164
    User root
    IdentityFile ~/.ssh/cbass_vps
```

## Pre-built Workflows

### n8n RAG Agents
- `V1_Local_RAG_AI_Agent.json` - Basic RAG with local LLM
- `V2_Local_Supabase_RAG_AI_Agent.json` - RAG using Supabase vectors
- `V3_Local_Agentic_RAG_AI_Agent.json` - Advanced agentic RAG

## Common Tasks

### Check Service Health
```bash
docker compose -p localai ps
```

### View Logs
```bash
docker compose -p localai logs -f [service-name]
```

### Restart a Service
```bash
docker compose -p localai restart [service-name]
```

### Stop All Services
```bash
docker compose -p localai down
```

## Security Notes

- All services communicate on internal Docker network
- Caddy enforces HTTPS in public mode
- Supabase handles JWT authentication
- Never expose `.env` or commit secrets

## Claude Code Commands

Three slash commands are installed globally that wrap Docker Compose and `start_services.py` with AI interpretation. They are available in any Claude Code session (not just this repo). Use them instead of running the CLI directly when you want analysis, not just raw output.

| Command | What it does |
|---------|-------------|
| `/cbass-status` | Runs `docker compose -p localai ps`, then categorizes every service as Healthy / Warning / Down with diagnosis and fix commands. Accepts optional focus (e.g., `/cbass-status "databases"`). |
| `/cbass-logs` | Fetches logs for a specific service, interprets errors, cross-references the service dependency chain, and suggests remediation. Usage: `/cbass-logs "n8n"` or `/cbass-logs "ollama" "model loading stuck"`. |
| `/cbass-deploy` | Guided deployment — runs pre-flight checks (Docker running, `.env` exists, disk space, port conflicts), lets you choose profile/environment, executes `start_services.py`, then validates all services came up healthy. |

### Recommended Workflows

**Check what's running:**
```
/cbass-status
```
Quick overview of stack services with health interpretation.

**Diagnose a failing service:**
```
/cbass-status
/cbass-logs "n8n"
```
Status first to identify the problem, then logs for the specific service.

**Start the stack:**
```
/cbass-deploy "gpu-nvidia" "private"
```
Guided deployment with pre-flight validation and post-deploy health check.

**Deep investigation:**
```
/rca "n8n returning 502 — container restarting"
```
For complex issues that span multiple services, use the general-purpose RCA command.

### How They Work

All commands call `docker compose -p localai` or `start_services.py` via Bash — they never reimplement Docker logic. The AI layer adds:
- **Categorization** — raw container states become prioritized tiers (Healthy/Warning/Down)
- **Dependency awareness** — knows that if `db` is down, `n8n`, `langfuse`, and `kong` will also fail
- **Error interpretation** — translates log patterns into plain-language diagnosis
- **Remediation** — provides exact fix commands for each issue
- **Pre-flight validation** — `/cbass-deploy` checks Docker, `.env`, disk space, and port conflicts before starting

The shared knowledge base lives in the `cbass-context` skill (installed globally at `~/.claude/skills/cbass-context/` and in this repo at `.claude/skills/cbass-context-v1-0-0/`). It contains the service inventory with ports, deployment profiles, subdomain routing, a domain glossary (RAG, vector stores, LLM terms), known issues with workarounds, and the service dependency chain.

### General-Purpose Commands

These commands work in any repo and are always available:

| Command | What it does |
|---------|-------------|
| `/quick-prime` | Fast 4-point project context |
| `/deep-prime "area" "focus"` | Deep analysis of a specific area |
| `/code-review` | Comprehensive code review with report |
| `/rca "error"` | Root cause analysis for issues |
| `/onboard` | Interactive project introduction |
| `/remember "fact"` | Store a preference or decision |
| `/memory` | View and search stored memory |
