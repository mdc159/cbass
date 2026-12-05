# Local Development Setup

Get CBass running on your local machine for development and learning.

## Prerequisites

- [Python 3.x](https://www.python.org/downloads/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- [Git](https://git-scm.com/)
- CBass: 16 GB RAM recommended. [Supabase alone](https://supabase.com/docs/guides/self-hosting/docker#system-requirements) needs at least 4 GB RAM, 2 cores, and 40 GB SSD (8 GB RAM, 4 cores, and 80 GB SSD recommended). On Docker Desktop, leave additional Docker capacity and disk space for CBass services and local models.

## Quick Start

```bash
# Clone the repository
git clone https://github.com/mdc159/cbass.git
cd cbass

# Create a local-only environment file on a fresh checkout
cp -n env.example .env.local
```

`.env.local` is gitignored and never committed. It is the recommended file for local runs; do not overwrite an existing `.env`, which can hold the shared or VPS-synced configuration. Pass the same file to raw `docker compose` commands (safe commands use `--env-file .env.local`) so they interpolate the same variables the launcher used.

Complete the [Supabase first-run checklist](#supabase-first-run-checklist) and set the other required secrets before starting either profile:

```bash
# Start with NVIDIA GPU
python start_services.py --profile gpu-nvidia --environment private --env-file .env.local --open-dashboard

# Or start with CPU only
python start_services.py --profile cpu --environment private --env-file .env.local --open-dashboard
```

## Environment Configuration

Edit `.env.local` (or the file passed with `--env-file`) with your settings. Required variables:

```bash
# n8n (generate with: openssl rand -hex 32)
N8N_ENCRYPTION_KEY=
N8N_USER_MANAGEMENT_JWT_SECRET=

# Supabase: see the first-run checklist below

# Neo4j
NEO4J_AUTH=neo4j/yourpassword
```

For local development, leave hostname variables commented out.

Optional convenience flags for startup:
- `--open-dashboard` to auto-open the dashboard in your browser
- `--dashboard-url <url>` to override the default `http://localhost:3002`

### Supabase first-run checklist

The [original Local AI Package](https://github.com/coleam00/local-ai-packaged#installation) and CBass both start Supabase before the AI services. On a fresh checkout the launcher clones the upstream Docker files into `supabase/`, pinned to the `self-hosted/v0.8.5` tag (sparse checkout of `docker/` only). An existing `supabase/` checkout is never modified automatically; move to a newer pin deliberately and re-check the Compose overrides. The selected root env file is passed to every Compose stage with `--env-file`; nothing is copied into `supabase/docker/`, so make changes only in the root file. Do not run Supabase's standalone installer inside this checkout.

1. **Replace sample secrets.** Follow the [Supabase key and secret guide](https://supabase.com/docs/guides/self-hosting/docker#generate-keys-and-secrets) for the release you are running. CBass still consumes `ANON_KEY` and expects it and `SERVICE_ROLE_KEY` to be signed with the same `JWT_SECRET`. Use separate strong values for `POSTGRES_PASSWORD`, `DASHBOARD_PASSWORD`, `PG_META_CRYPTO_KEY`, `SECRET_KEY_BASE`, `VAULT_ENC_KEY`, and a randomly generated `REALTIME_DB_ENC_KEY`; a randomly generated alphanumeric database password avoids connection-string escaping problems. Set `DASHBOARD_USERNAME` and `POOLER_TENANT_ID`. Never use the sample keys or put `SERVICE_ROLE_KEY` in browser configuration.
2. **Set local URLs.** Use `SUPABASE_PUBLIC_URL=http://localhost:18000` and `NEXT_PUBLIC_SUPABASE_URL=http://localhost:18000`; set `NEXT_PUBLIC_SUPABASE_ANON_KEY` to the same value as `ANON_KEY`. Use `API_EXTERNAL_URL=http://localhost:18000/auth/v1` and set `SITE_URL=http://localhost:3002` if the local CBass dashboard is the intended Auth redirect. If you change the gateway port (`CBASS_SUPABASE_HTTP_PORT`), update these URL settings to match.
3. **Fill pooler and storage settings.** `POOLER_DB_POOL_SIZE=5`, the five storage fields (`GLOBAL_S3_BUCKET`, `REGION`, `STORAGE_TENANT_ID`, `S3_PROTOCOL_ACCESS_KEY_ID`, `S3_PROTOCOL_ACCESS_KEY_SECRET`), and `REALTIME_DB_ENC_KEY` are all in `env.example`. Keep `stub` for the first three storage fields, and generate new S3 protocol credentials rather than the shared examples. Supabase Storage stays on its file backend; MinIO remains the Langfuse object store only.
4. **Check ports.** Private-mode Supabase bindings are loopback-only: the gateway and Studio at 18000 (`CBASS_SUPABASE_HTTP_PORT`), Supavisor session mode at 15432 (`CBASS_SUPABASE_DB_PORT`), and transaction mode at 6543 (`CBASS_SUPABASE_POOLER_PORT`). Private mode also publishes no host ports for Caddy or Redis, so CBass leaves host 8000, 5432, and 6379 alone — Honcho keeps those, and both stacks run side by side. Container addressing is unchanged: Postgres stays at `db:5432` and the gateway answers at `kong:8000`, `envoy:8000`, or `api-gw:8000` on the Compose network.
5. **Confirm readiness.** Every launcher stage uses the same Compose model and a readiness gate: Supabase first, then MinIO, then the remaining services; nothing is torn down first. Check `docker compose -p localai --env-file .env.local ps` and open [Supabase Studio](http://localhost:18000). Studio uses `DASHBOARD_USERNAME` and `DASHBOARD_PASSWORD`; CBass dashboard login is a separate Supabase Auth account. Containers such as n8n connect to Postgres at `db:5432`, not `localhost:15432`. n8n starts normally on first run; the one-shot `n8n-import` container only runs with the `restore` profile.


## Access Services

After startup completes:

| Service | URL | Login Notes |
|---------|-----|-------------|
| Dashboard | http://localhost:3002 | Supabase auth |
| n8n | http://localhost:5678 | Create account on first visit |
| Open WebUI | http://localhost:8080 | Create account on first visit |
| n8n-mcp | http://127.0.0.1:3001/mcp | MCP endpoint, not a web page; bearer token `N8N_MCP_AUTH_TOKEN` from the env file |
| Supabase Studio | http://localhost:18000 | `DASHBOARD_USERNAME` / `DASHBOARD_PASSWORD` from `.env` |
| Neo4j Browser | http://localhost:7474 | Username must be `neo4j`, password from `NEO4J_AUTH` |
| Langfuse | http://localhost:3000 | `LANGFUSE_INIT_USER_EMAIL` / `LANGFUSE_INIT_USER_PASSWORD` (first run only) |
| SearXNG | http://localhost:8081 | No auth |
| Kali | https://localhost:6901 | HTTPS required, user: `kasm_user`, password: `KALI_VNC_PW` |
| MinIO S3 API | http://localhost:9010 | Langfuse object store |
| MinIO Console | http://localhost:9011 | `minio` / `MINIO_ROOT_PASSWORD` |

MinIO remains the Langfuse object store; Supabase Storage keeps its own file backend.

The `--environment private` flag configures:
- All service ports bound to `127.0.0.1`
- No host ports for Caddy or Redis, and Supabase loopback ports defaulting to 18000 (gateway/Studio), 15432 (Supavisor session), and 6543 (Supavisor transaction), so host 8000, 5432, and 6379 stay free for Honcho
- Dashboard card links pointing to `localhost` URLs (built into the Next.js app)
- n8n secure cookies disabled for plain HTTP access
- `NODE_TLS_REJECT_UNAUTHORIZED=0` on dashboard for Kali health checks (self-signed cert)

## GPU Profiles

| Profile | Command | Use Case |
|---------|---------|----------|
| `gpu-nvidia` | `--profile gpu-nvidia` | NVIDIA GPU (recommended for Linux/WSL) |
| `gpu-amd` | `--profile gpu-amd` | AMD GPU (Linux only) |
| `cpu` | `--profile cpu` | CPU only (no GPU acceleration) |
| `none` | `--profile none` | System Ollama (Apple Silicon) or external API |

### Windows GPU Setup

1. Enable WSL 2 backend in Docker Desktop
2. Install NVIDIA Container Toolkit in WSL
3. Use `--profile gpu-nvidia`

### Apple Silicon (M-series Macs)

Docker on Mac cannot access the Metal GPU. Use system Ollama instead:

1. **Install Ollama**: `brew install ollama && brew services start ollama`
2. **Pull models**: `ollama pull qwen2.5:7b-instruct-q4_K_M && ollama pull nomic-embed-text`
3. **Start CBass**: `python start_services.py --profile none --environment private`

Services connect to system Ollama via `http://host.docker.internal:11434` (pre-configured in `docker-compose.override.private.yml`).

See [Ollama service docs](../services/ollama.md#apple-silicon-m-series-macs) for full setup including launchd plist configuration and memory guide.

## First Run Notes

On first startup:
- Ollama downloads `qwen2.5:7b-instruct-q4_K_M` (~4GB)
- Ollama downloads `nomic-embed-text` (~275MB)
- A fresh checkout clones the pinned upstream Supabase files (`self-hosted/v0.8.5`); later launches leave the existing `supabase/` checkout untouched
- The launcher waits for Supabase and then MinIO before starting the remaining services. Each readiness phase defaults to 300 seconds. Use `--wait-timeout 600` if your machine needs longer.
- There is no initial `down`; every stage converges the same Compose model, so a failed phase stops the launcher without tearing the stack down
- Image and model downloads can make the first run take longer than the readiness waits alone.

## Common Commands

Pass `--env-file .env.local` to any `docker compose` command so it interpolates the same variables the launcher used.

```bash
# Check status
docker compose -p localai --env-file .env.local ps

# View logs
docker compose -p localai --env-file .env.local logs -f n8n

# Restart a service
docker compose -p localai --env-file .env.local restart n8n

# Stop all services
docker compose -p localai --env-file .env.local down

# Update containers
docker compose -p localai --env-file .env.local -f docker-compose.yml --profile <profile> pull
python start_services.py --profile <profile> --environment private --env-file .env.local
```

## Troubleshooting

### Supabase Pooler Restarting

Known issue. See [GitHub #30210](https://github.com/supabase/supabase/issues/30210).
Services still work - pooler is optional for local dev.

### SearXNG Restarting

```bash
chmod 755 searxng
docker compose -p localai restart searxng
```

### Port Conflicts

If a port is in use, check what's running:

```bash
# Windows
netstat -ano | findstr :5678

# Linux/Mac
lsof -i :5678
```

### Out of Disk Space

```bash
# Clean unused Docker resources
docker system prune -a
```

### Slow Inference

- Use GPU profile if available
- Use smaller models: `ollama pull llama3.2:3b`
- Increase Docker memory allocation

## Development Workflow

1. **Start services**: `python start_services.py --profile gpu-nvidia --env-file .env.local`
2. **Open n8n**: http://localhost:5678
3. **Create/import workflows**
4. **Test with Open WebUI**: http://localhost:8080
5. **Stop when done**: `docker compose -p localai down`

## Pulling New Models

```bash
# Connect to Ollama container
docker exec -it ollama ollama pull llama3.1

# List installed models
docker exec -it ollama ollama list
```

## File Locations

| Resource | Path |
|----------|------|
| n8n workflows | `./n8n/backup/workflows/` |
| n8n-mcp image build and setup script | `./n8n-mcp/`, `./n8n_mcp.py` |
| Shared files (n8n) | `./shared/` → `/data/shared` in container |
| Docker volumes | `/var/lib/docker/volumes/localai_*` |
