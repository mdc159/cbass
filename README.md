# CBass - Self-Hosted AI Stack

**CBass** is a self-hosted AI Docker Compose orchestration platform that combines AI and database services into a cohesive local infrastructure stack with automatic HTTPS via Caddy.

> Fork of [coleam00/local-ai-packaged](https://github.com/coleam00/local-ai-packaged), which itself builds on [n8n-io/self-hosted-ai-starter-kit](https://github.com/n8n-io/self-hosted-ai-starter-kit)

**Live Deployment**: [cbass.space](https://cbass.space)

## Features

- **n8n** - Visual workflow automation with 400+ integrations
- **Open WebUI** - ChatGPT-style interface for local LLMs
- **Supabase** - PostgreSQL database with pgvector for embeddings
- **Ollama** - Local LLM inference (Llama, Qwen, etc.)
- **Flowise** - No-code AI agent builder
- **Qdrant** - High-performance vector database
- **Neo4j** - Knowledge graph database
- **Langfuse** - LLM observability and tracing
- **SearXNG** - Privacy-respecting meta search engine
- **Kali Linux** - Browser-based security desktop (KasmWeb)
- **Caddy** - Automatic HTTPS with Let's Encrypt

---

## Architecture

```mermaid
graph TB
    subgraph Internet
        User[User Browser]
    end

    subgraph Reverse Proxy
        Caddy[Caddy :80/:443]
    end

    subgraph Frontend Layer
        Dashboard[Dashboard :3000]
        OpenWebUI[Open WebUI :8080]
        Flowise[Flowise :3001]
    end

    subgraph Workflow & AI Layer
        N8N[n8n :5678]
        Ollama[Ollama :11434]
        Langfuse[Langfuse :3000]
    end

    subgraph Data Layer
        Supabase[Supabase Gateway :8000]
        Qdrant[Qdrant :6333]
        Neo4j[Neo4j :7474]
    end

    subgraph Utilities
        SearXNG[SearXNG :8080]
        Kali[Kali :6901]
        Updater[Updater :9000]
    end

    User --> Caddy
    Caddy --> Dashboard
    Caddy --> OpenWebUI
    Caddy --> N8N
    Caddy --> Flowise
    Caddy --> Supabase
    Caddy --> Langfuse
    Caddy --> Neo4j
    Caddy --> SearXNG
    Caddy --> Kali

    OpenWebUI --> N8N
    N8N --> Ollama
    N8N --> Supabase
    N8N --> Qdrant
    N8N --> Neo4j
    Flowise --> Ollama
    Flowise --> Supabase
```

---

## Request Flow

The primary user flow routes chat messages from Open WebUI through n8n for AI agent processing:

```mermaid
sequenceDiagram
    participant User
    participant Caddy
    participant OpenWebUI
    participant n8n_pipe
    participant n8n
    participant Ollama
    participant Supabase
    participant Qdrant

    User->>Caddy: HTTPS Request
    Caddy->>OpenWebUI: Proxy to :8080
    OpenWebUI->>n8n_pipe: Chat Message
    n8n_pipe->>n8n: POST /webhook
    n8n->>Supabase: Query Context
    n8n->>Qdrant: Vector Search
    n8n->>Ollama: LLM Inference
    Ollama-->>n8n: Response
    n8n-->>n8n_pipe: JSON Response
    n8n_pipe-->>OpenWebUI: Display
    OpenWebUI-->>User: Chat Response
```

---

## Service Inventory

### Core Services

| Service | Container | Internal Port | Purpose |
|---------|-----------|---------------|---------|
| **Dashboard** | dashboard | 3000 | Next.js AI Command Center |
| **n8n** | n8n | 5678 | Workflow automation & AI agents |
| **Open WebUI** | open-webui | 8080 | Chat interface for LLMs |
| **Flowise** | flowise | 3001 | Visual no-code AI builder |
| **Ollama** | ollama | 11434 | Local LLM inference |

### Data Layer

| Service | Container | Internal Port | Purpose |
|---------|-----------|---------------|---------|
| **Supabase Gateway** | api-gw (`kong` alias) | 8000 | Envoy API gateway |
| **Supabase DB** | db | 5432 | PostgreSQL + pgvector |
| **Qdrant** | qdrant | 6333, 6334 | Vector database (HTTP/gRPC) |
| **Neo4j** | neo4j | 7474, 7687 | Graph database (Browser/Bolt) |

### Observability

| Service | Container | Internal Port | Purpose |
|---------|-----------|---------------|---------|
| **Langfuse Web** | langfuse-web | 3000 | LLM tracing UI |
| **Langfuse Worker** | langfuse-worker | 3030 | Background processing |
| **ClickHouse** | clickhouse | 8123, 9000 | Analytics database |
| **MinIO** | minio | 9000, 9001 | S3-compatible storage |

### Utilities

| Service | Container | Internal Port | Purpose |
|---------|-----------|---------------|---------|
| **SearXNG** | searxng | 8080 | Meta search engine |
| **Redis** | redis | 6379 | Cache (Valkey) |
| **Kali** | kali | 6901 | Browser-based Kali desktop |
| **Updater** | updater | 9000 | Webhook container updates |
| **Caddy** | caddy | 80, 443 | Reverse proxy with auto-TLS |

### Supabase Components

| Service | Container | Internal Port | Purpose |
|---------|-----------|---------------|---------|
| **Gateway** | api-gw (Envoy; `kong`/`envoy` aliases) | 8000 | API gateway (container `supabase-envoy`) |
| **GoTrue** | auth | 9999 | Authentication |
| **PostgREST** | rest | 3000 | REST API |
| **Realtime** | realtime | 4000 | WebSocket subscriptions |
| **Storage** | storage | 5000 | File storage (file backend) |
| **Studio** | studio | 3000 | Dashboard UI, reached through the gateway |
| **Supavisor** | supavisor | 5432 session / 6543 transaction | Connection pooler (host 15432/6543 in private mode) |

---

## Port Reference

| Port | Service | Protocol | Notes |
|------|---------|----------|-------|
| 80 | Caddy | HTTP | Redirects to 443 |
| 443 | Caddy | HTTPS | Main entry point |
| 3000 | Dashboard / Langfuse / Studio | HTTP | Multiple services share port internally |
| 3001 | Flowise | HTTP | Visual AI builder |
| 5432 | PostgreSQL | TCP | Database (`db` container; host session pooler 15432) |
| 5678 | n8n | HTTP | Workflow engine |
| 6333 | Qdrant | HTTP | Vector DB REST API |
| 6334 | Qdrant | gRPC | Vector DB gRPC |
| 6379 | Redis/Valkey | TCP | Cache (internal only, no host binding) |
| 6543 | Supavisor | TCP | Connection pooler, transaction mode |
| 6901 | Kali | HTTPS | VNC/noVNC (KasmWeb) |
| 7474 | Neo4j | HTTP | Browser UI |
| 7687 | Neo4j | Bolt | Graph queries |
| 8000 | Supabase Gateway | HTTP | Envoy `api-gw` (`kong`/`envoy` aliases); host 18000 locally |
| 8080 | Open WebUI / SearXNG | HTTP | Multiple services share port internally |
| 8123 | ClickHouse | HTTP | Analytics queries |
| 9000 | MinIO / Updater / ClickHouse | HTTP | Multiple services share port internally (MinIO host port 9010) |
| 9001 | MinIO Console | HTTP | S3 management UI (host 9011) |
| 11434 | Ollama | HTTP | LLM API |
| 15432 | Supavisor | TCP | Connection pooler, session mode (host, private mode) |
| 18000 | Supabase Gateway / Studio | HTTP | Gateway and Studio host binding (private mode, `CBASS_SUPABASE_HTTP_PORT`) |

---

## Subdomain Routing (Production)

| Subdomain | Target Service | Internal Port |
|-----------|----------------|---------------|
| `cbass.space` | dashboard | 3000 |
| `www.cbass.space` | (redirect to cbass.space) | - |
| `n8n.cbass.space` | n8n | 5678 |
| `openwebui.cbass.space` | open-webui | 8080 |
| `flowise.cbass.space` | flowise | 3001 |
| `supabase.cbass.space` | kong (Envoy `api-gw` alias) | 8000 |
| `langfuse.cbass.space` | langfuse-web | 3000 |
| `neo4j.cbass.space` | neo4j | 7474 |
| `searxng.cbass.space` | searxng | 8080 |
| `kali.cbass.space` | kali | 6901 |

---

## VPS vs Local Repository

| Component | VPS (cbass.space) | Local Repository | Notes |
|-----------|-------------------|------------------|-------|
| `dashboard/` | Running | Source code | Next.js app built in container |
| `scripts/` | Running | Source code | Webhook automation |
| Kali service | Running | In docker-compose.yml | KasmWeb desktop |
| Updater service | Running | In docker-compose.yml | Container updates |
| `.env` | Production secrets | Use `env.example` | Never committed |
| `supabase/` | Pinned checkout (`self-hosted/v0.8.5`) | Cloned on first run, never auto-updated | Sparse checkout |
| `node_modules/` | Built in container | gitignored | |
| `searxng/` | Generated config | Auto-generated | Created on first run |

---

## Quick Start

### Prerequisites

- [Python 3.x](https://www.python.org/downloads/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) or Docker + Docker Compose
- [Git](https://git-scm.com/)

### Installation

```bash
# Clone the repository
git clone https://github.com/mdc159/cbass.git
cd cbass

# Create a local-only environment file (gitignored; do not overwrite .env)
cp -n env.example .env.local

# Edit .env.local with your secrets (see Environment Variables section)

# Start with NVIDIA GPU
python start_services.py --profile gpu-nvidia --environment private --env-file .env.local --open-dashboard

# Or start with CPU only
python start_services.py --profile cpu --environment private --env-file .env.local --open-dashboard
```

`.env.local` is uncommitted and recommended for local runs only; keep `.env` for the shared or VPS-synced configuration. On a fresh checkout the launcher clones the pinned upstream Supabase files (`self-hosted/v0.8.5`) and waits at each readiness gate (Supabase, then MinIO) before starting the remaining services.

### Access Services

After startup, access services at:

| Service | URL |
|---------|-----|
| n8n | http://localhost:5678 |
| Open WebUI | http://localhost:8080 |
| Flowise | http://localhost:3001 |
| Supabase Studio | http://localhost:18000 |
| Neo4j Browser | http://localhost:7474 |
| Langfuse | http://localhost:3000 |

---

## Documentation

Start with [docs/README.md](./docs/README.md) for the full documentation index, including deployment, services, architecture, and operations guides.

Claude Code users can use `/onboard` or `/cbass-context` to load project context quickly (see [docs/README.md](./docs/README.md) and [CLAUDE.md](./CLAUDE.md)).

---

## Environment Variables

### Required Secrets

```bash
# n8n - generate with: openssl rand -hex 32
N8N_ENCRYPTION_KEY=
N8N_USER_MANAGEMENT_JWT_SECRET=

# Supabase - see: https://supabase.com/docs/guides/self-hosting/docker
POSTGRES_PASSWORD=          # No '@' character!
JWT_SECRET=
PG_META_CRYPTO_KEY=        # Reuse JWT_SECRET value if desired
ANON_KEY=
SERVICE_ROLE_KEY=
REALTIME_DB_ENC_KEY=       # Generate randomly
DASHBOARD_USERNAME=
DASHBOARD_PASSWORD=
POOLER_TENANT_ID=
NEXT_PUBLIC_SUPABASE_URL=  # e.g. http://localhost:18000
NEXT_PUBLIC_SUPABASE_ANON_KEY=  # same value as ANON_KEY

# Neo4j
NEO4J_AUTH=neo4j/your_password

# Langfuse
CLICKHOUSE_PASSWORD=
MINIO_ROOT_PASSWORD=
LANGFUSE_SALT=
NEXTAUTH_SECRET=
ENCRYPTION_KEY=             # generate with: openssl rand -hex 32
```

### Production Hostnames

```bash
# Uncomment and set for production deployment
N8N_HOSTNAME=n8n.yourdomain.com
WEBUI_HOSTNAME=openwebui.yourdomain.com
FLOWISE_HOSTNAME=flowise.yourdomain.com
SUPABASE_HOSTNAME=supabase.yourdomain.com
LANGFUSE_HOSTNAME=langfuse.yourdomain.com
NEO4J_HOSTNAME=neo4j.yourdomain.com
SEARXNG_HOSTNAME=searxng.yourdomain.com
KALI_HOSTNAME=kali.yourdomain.com
LETSENCRYPT_EMAIL=your@email.com
```

### Optional Configuration

```bash
# Flowise authentication
FLOWISE_USERNAME=
FLOWISE_PASSWORD=

# SearXNG workers
SEARXNG_UWSGI_WORKERS=4
SEARXNG_UWSGI_THREADS=4

# Supabase Storage: five file-backend fields (keep `stub` for the first three)
GLOBAL_S3_BUCKET=stub
REGION=stub
STORAGE_TENANT_ID=stub
S3_PROTOCOL_ACCESS_KEY_ID=        # generate new credentials
S3_PROTOCOL_ACCESS_KEY_SECRET=    # generate new credentials

# Supabase loopback ports (private mode); changing the gateway port
# also requires matching SUPABASE_PUBLIC_URL, API_EXTERNAL_URL,
# and NEXT_PUBLIC_SUPABASE_URL
CBASS_SUPABASE_HTTP_PORT=18000
CBASS_SUPABASE_DB_PORT=15432
CBASS_SUPABASE_POOLER_PORT=6543

# Google OAuth for Supabase
ENABLE_GOOGLE_SIGNUP=true
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
```

### Dashboard Supabase Target

The dashboard auth/API target is controlled by `NEXT_PUBLIC_SUPABASE_URL`.

- Local development: `NEXT_PUBLIC_SUPABASE_URL=http://localhost:18000`
- Remote deployment: `NEXT_PUBLIC_SUPABASE_URL=https://supabase.yourdomain.com`

If this points to a remote URL, `http://localhost:3002` will authenticate against that remote Supabase, not your local container.

---

## Directory Structure

```
CBass/
├── start_services.py           # Main entry point
├── docker-compose.yml          # Service definitions
├── docker-compose.override.private.yml  # Dev mode (ports exposed)
├── docker-compose.override.public.yml   # Prod mode (only 80/443)
├── Caddyfile                   # Reverse proxy routing
├── n8n_pipe.py                 # Open WebUI → n8n bridge
├── env.example                 # Environment template
│
├── dashboard/                  # Next.js AI Command Center
│   ├── app/                   # App router pages
│   ├── components/            # UI components (shadcn/ui)
│   ├── public/                # Static assets
│   └── Dockerfile             # Container build
│
├── scripts/                    # Webhook automation
│   ├── hooks.json             # Webhook configuration
│   └── update-container.sh    # Container update script
│
├── n8n/backup/                 # Pre-built RAG workflows
│   ├── workflows/
│   └── credentials/
│
├── flowise/                    # Flowise tools & chatflows
├── neo4j/                      # Neo4j data/logs/plugins
├── searxng/                    # SearXNG config (generated)
├── supabase/                   # Pinned upstream checkout (self-hosted/v0.8.5)
└── shared/                     # Shared files accessible from n8n
```

---

## Deployment Profiles

### GPU Profiles

| Profile | Command | Use Case |
|---------|---------|----------|
| `gpu-nvidia` | `--profile gpu-nvidia` | NVIDIA GPU with CUDA |
| `gpu-amd` | `--profile gpu-amd` | AMD GPU with ROCm (Linux) |
| `cpu` | `--profile cpu` | CPU-only inference |
| `none` | `--profile none` | External LLM API only |

### Environment Modes

| Mode | Command | Behavior |
|------|---------|----------|
| `private` | `--environment private` | All ports exposed locally (default) |
| `public` | `--environment public` | Only ports 80/443 via Caddy |

### Startup Convenience Flags

| Flag | Default | Behavior |
|------|---------|----------|
| `--open-dashboard` | off | Opens dashboard in your default browser after startup |
| `--dashboard-url <url>` | `http://localhost:3002` | URL used when `--open-dashboard` is enabled |
| `--wait-timeout <seconds>` | `300` | Readiness timeout for each of Supabase and MinIO; the launcher stops if either wait fails |

### Examples

```bash
# Local development with NVIDIA GPU
python start_services.py --profile gpu-nvidia --environment private --env-file .env.local --open-dashboard

# Production deployment
python start_services.py --profile gpu-nvidia --environment public

# CPU-only development
python start_services.py --profile cpu --env-file .env.local

# Use external API (no local Ollama)
python start_services.py --profile none --env-file .env.local

# Open a custom dashboard URL after startup
python start_services.py --profile none --environment private --env-file .env.local --open-dashboard --dashboard-url http://localhost:3002
```

---

## Common Operations

When the stack was started with `--env-file .env.local`, pass the same flag to `docker compose` commands so they interpolate identical variables.

```bash
# Check service status
docker compose -p localai --env-file .env.local ps

# View logs for a service
docker compose -p localai --env-file .env.local logs -f n8n
docker compose -p localai --env-file .env.local logs -f open-webui

# Restart a specific service
docker compose -p localai --env-file .env.local restart n8n

# Stop all services
docker compose -p localai --env-file .env.local down

# Update all containers
docker compose -p localai --env-file .env.local -f docker-compose.yml --profile <your-profile> pull
python start_services.py --profile <your-profile> --env-file .env.local
```

---

## Pre-built Workflows

### n8n RAG Agents

Located in `n8n/backup/workflows/`:

- `V1_Local_RAG_AI_Agent.json` - Basic RAG with local LLM
- `V2_Local_Supabase_RAG_AI_Agent.json` - RAG using Supabase vectors
- `V3_Local_Agentic_RAG_AI_Agent.json` - Advanced agentic RAG

### Flowise Tools

Located in `flowise/`:

- Google Docs creation
- PostgreSQL queries
- Slack integration
- Web search tools

---

## Open WebUI + n8n Integration

The `n8n_pipe.py` script bridges Open WebUI to n8n webhooks:

1. Start services and create an n8n account at http://localhost:5678
2. Import a workflow from `n8n/backup/workflows/`
3. Activate the workflow and copy the Production webhook URL
4. In Open WebUI, go to **Workspace → Functions → Add Function**
5. Paste the code from `n8n_pipe.py`
6. Click the gear icon and set `n8n_url` to your webhook URL
7. Enable the function - it appears in the model dropdown

Also available at: [openwebui.com/f/coleam/n8n_pipe](https://openwebui.com/f/coleam/n8n_pipe/)

---

## Cloud Deployment

### Prerequisites

- Linux server (Ubuntu recommended)
- Docker and Docker Compose installed
- Domain with DNS access

### Steps

1. Open firewall ports:
   ```bash
   ufw enable
   ufw allow 80 && ufw allow 443
   ufw reload
   ```

2. Clone and configure:
   ```bash
   git clone https://github.com/mdc159/cbass.git
   cd cbass
   cp env.example .env
   # Edit .env with production hostnames and secrets
   ```

3. Set up DNS A records pointing your subdomains to your server IP

4. Start in public mode:
   ```bash
   python3 start_services.py --profile gpu-nvidia --environment public
   ```

---

## Troubleshooting

### Supabase Issues

- **Pooler Restarting**: See [GitHub issue #30210](https://github.com/supabase/supabase/issues/30210#issuecomment-2456955578)

- **Analytics Startup Failure**: After changing Postgres password, delete `supabase/docker/volumes/db/data`

- **Service Unavailable**: Ensure no `@` character in `POSTGRES_PASSWORD` - this breaks URI parsing

- **Files Not Found**: Delete the `supabase/` folder and re-run `start_services.py` to re-clone

### SearXNG Issues

- **Container Restarting**: Set permissions: `chmod 755 searxng`

### GPU Issues

- **Windows GPU**: Enable WSL 2 backend in Docker Desktop. See [Docker GPU docs](https://docs.docker.com/desktop/features/gpu/)

- **Linux GPU**: Follow [Ollama Docker instructions](https://github.com/ollama/ollama/blob/main/docs/docker.md)

### Docker Desktop

- Enable "Expose daemon on tcp://localhost:2375 without TLS" in settings

---

## Credential Configuration

When setting up n8n credentials:

| Service | Host | Port | Notes |
|---------|------|------|-------|
| Ollama | `ollama` | 11434 | `http://ollama:11434` |
| PostgreSQL | `db` | 5432 | Use container name, not localhost |
| Qdrant | `qdrant` | 6333 | `http://qdrant:6333` |
| Neo4j | `neo4j` | 7687 | Bolt protocol |

### Mac Users Running Ollama Locally

If running Ollama outside Docker on Mac:

1. Set `OLLAMA_HOST=host.docker.internal:11434` in n8n service environment
2. Update n8n Ollama credential to use `http://host.docker.internal:11434/`

---

## Resources

- [n8n AI Agents Tutorial](https://blog.n8n.io/ai-agents/)
- [n8n AI Workflow Guide](https://docs.n8n.io/advanced-ai/intro-tutorial/)
- [Vector Databases Explained](https://docs.n8n.io/advanced-ai/examples/understand-vector-databases/)
- [n8n AI Templates](https://n8n.io/workflows/?categories=AI)

---

## License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

### Attribution

- Original: [n8n-io/self-hosted-ai-starter-kit](https://github.com/n8n-io/self-hosted-ai-starter-kit)
- Enhanced by: [coleam00/local-ai-packaged](https://github.com/coleam00/local-ai-packaged)
- This fork: [mdc159/cbass](https://github.com/mdc159/cbass)
