# Networking

Ports, container communication, and network configuration.

## Docker Network

All services run on the `localai_default` Docker network.

### Container DNS

Services communicate using container names as hostnames:

| Container | Internal URL |
|-----------|-------------|
| ollama | http://ollama:11434 |
| n8n | http://n8n:5678 |
| qdrant | http://qdrant:6333 |
| neo4j | bolt://neo4j:7687 |
| db | postgresql://db:5432 |
| n8n-mcp | http://n8n-mcp:3000 (MCP endpoint at `/mcp`) |
| open-webui | http://open-webui:8080 |
| searxng | http://searxng:8080 |
| api-gw (Envoy gateway) | http://kong:8000 — `kong` and `envoy` are network aliases of `api-gw`, so `http://api-gw:8000` and `http://envoy:8000` resolve too |

## Port Reference

### External Ports (Production)

| Port | Service | Protocol |
|------|---------|----------|
| 80 | Caddy | HTTP (redirects to 443) |
| 443 | Caddy | HTTPS |

### Internal Ports

| Port | Service | Protocol | Purpose |
|------|---------|----------|---------|
| 3000 | Dashboard, Langfuse, Studio, n8n-mcp | HTTP | Multiple services share |
| 5432 | PostgreSQL | TCP | Database (`db` container; host session pooler uses 15432) |
| 5678 | n8n | HTTP | Workflow engine |
| 6333 | Qdrant | HTTP | Vector DB REST |
| 6334 | Qdrant | gRPC | Vector DB gRPC |
| 6379 | Redis | TCP | Cache (internal only, no host binding) |
| 6543 | Supavisor | TCP | Connection pooler, transaction mode |
| 6901 | Kali | HTTPS | VNC/noVNC |
| 7474 | Neo4j | HTTP | Browser UI |
| 7687 | Neo4j | Bolt | Graph queries |
| 8000 | Supabase gateway | HTTP | Envoy `api-gw` with `kong`/`envoy` aliases |
| 8080 | Open WebUI, SearXNG | HTTP | Multiple services |
| 8123 | ClickHouse | HTTP | Analytics |
| 9000 | MinIO, Updater, ClickHouse | HTTP | Multiple services (MinIO host port is 9010) |
| 11434 | Ollama | HTTP | LLM API |

### Local Development Ports (Private Mode)

In private mode, services expose loopback ports directly. Supabase defaults to 18000 (gateway/Studio), 15432 (Supavisor session), and 6543 (Supavisor transaction); Caddy and Redis publish no host ports, so host 8000, 5432, and 6379 stay free for other stacks such as Honcho.

| Service | Local URL |
|---------|-----------|
| n8n | http://localhost:5678 |
| Open WebUI | http://localhost:8080 |
| n8n-mcp (MCP endpoint, bearer token) | http://127.0.0.1:3001/mcp |
| Supabase | http://localhost:18000 |
| Supavisor (session) | postgresql://postgres:PASSWORD@localhost:15432/postgres |
| Supavisor (transaction) | localhost:6543 |
| Neo4j | http://localhost:7474 |
| Langfuse | http://localhost:3000 |
| SearXNG | http://localhost:8081 |
| Qdrant | http://localhost:6333 |
| MinIO S3 API | http://localhost:9010 |
| MinIO Console | http://localhost:9011 |
| Ollama | http://localhost:11434 |

The Supabase host ports come from `CBASS_SUPABASE_HTTP_PORT`, `CBASS_SUPABASE_DB_PORT`, and `CBASS_SUPABASE_POOLER_PORT`; changing the gateway port also requires matching `SUPABASE_PUBLIC_URL`, `API_EXTERNAL_URL`, and `NEXT_PUBLIC_SUPABASE_URL`.

## Subdomain Routing (Production)

Caddy routes based on hostname:

| Subdomain | Target | Port |
|-----------|--------|------|
| cbass.space | dashboard | 3000 |
| n8n.cbass.space | n8n | 5678 |
| openwebui.cbass.space | open-webui | 8080 |
| supabase.cbass.space | kong (Envoy `api-gw` alias) | 8000 |
| langfuse.cbass.space | langfuse-web | 3000 |
| neo4j.cbass.space | neo4j | 7474 |
| searxng.cbass.space | searxng | 8080 |
| kali.cbass.space | kali | 6901 |

## Configuration Examples

### n8n Credentials

When configuring credentials in n8n:

```yaml
# Ollama
Host: ollama
Port: 11434
# Full URL: http://ollama:11434

# PostgreSQL (Supabase)
Host: db
Port: 5432
Database: postgres
User: postgres
Password: <from .env>

# Qdrant
URL: http://qdrant:6333

# Neo4j
Host: neo4j
Port: 7687
Protocol: bolt
```

### n8n-mcp Connections

```yaml
# From the host (Claude Code, private mode)
URL: http://127.0.0.1:3001/mcp
Authorization: Bearer <N8N_MCP_AUTH_TOKEN from the env file>

# From another container (Open WebUI)
URL: http://n8n-mcp:3000/mcp

# n8n-mcp to n8n
N8N_API_URL: http://n8n:5678
```

`n8n_mcp.py` writes both client registrations; see [n8n-mcp](../services/n8n-mcp.md).

## Firewall Configuration

### Production (VPS)

```bash
# UFW configuration
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp    # SSH
ufw allow 80/tcp    # HTTP
ufw allow 443/tcp   # HTTPS
ufw enable
```

### Verify

```bash
ufw status
```

## Troubleshooting

### Container Can't Reach Another

```bash
# Test connectivity
docker exec -it n8n curl http://ollama:11434

# Check DNS resolution
docker exec -it n8n nslookup ollama
```

### Check Network

```bash
# List networks
docker network ls

# Inspect network
docker network inspect localai_default
```

### Port Conflicts

```bash
# Find what's using a port (Windows)
netstat -ano | findstr :5678

# Find what's using a port (Linux/Mac)
lsof -i :5678
```

### Service Not Accessible

1. Check service is running: `docker compose -p localai ps`
2. Check logs: `docker compose -p localai logs <service>`
3. Verify port mapping in docker-compose.yml
4. Check firewall isn't blocking
