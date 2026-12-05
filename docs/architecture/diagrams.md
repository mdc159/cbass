# Architecture Diagrams

These diagrams describe the checked-in Docker Compose stack, not the state of a live deployment. The Mermaid diagrams are maintained here; the FigJam links point to earlier editable copies.

## 1. System Overview

**[Open in FigJam](https://www.figma.com/online-whiteboard/create-diagram/abb94d8c-9106-4f76-9cab-8aaabfc378c6?utm_source=other&utm_content=edit_in_figjam)**

CBass runs as the `localai` Compose project. Solid arrows show connections configured by the stack; dotted arrows require application or workflow setup.

```mermaid
flowchart LR
    Browser["Browser"] --> Entry["Caddy or loopback port"]

    subgraph Stack["Docker Compose: localai"]
        Dashboard["Next.js dashboard"]
        WebUI["Open WebUI"]
        N8N["n8n"]
        N8NMCP["n8n-mcp"]
        Gateway["Supabase API gateway"]
        SupabaseDB[("Supabase Postgres: db")]
        Qdrant[("Qdrant")]
        Neo4j[("Neo4j")]
        Langfuse["Langfuse web"]
        Utilities["SearXNG and Kali"]
    end

    Entry --> Dashboard & WebUI & N8N & Gateway & Neo4j & Langfuse & Utilities
    ClaudeCode["Claude Code on Docker host"] -->|"MCP at 127.0.0.1:3001/mcp, private mode"| N8NMCP
    WebUI -->|"MCP tool server"| N8NMCP
    N8NMCP -->|"n8n API"| N8N
    Dashboard -->|"Auth via configured Supabase URL"| Gateway
    N8N -->|"Application database"| SupabaseDB
    WebUI -->|"Configured Ollama endpoint"| Ollama["Ollama: container or host"]
    WebUI -.->|"Optional Python pipe"| N8N
    N8N -.->|"Workflow model nodes"| Ollama
    N8N -.->|"Workflow retrieval nodes"| Qdrant
```

## 2. Network and Routing

**[Open in FigJam](https://www.figma.com/online-whiteboard/create-diagram/94d4e52b-cd6c-4bc3-8b53-ff454169d240?utm_source=other&utm_content=edit_in_figjam)**

Public clients use Caddy hostnames. Private clients use loopback ports from the Compose overrides; that mode also removes Caddy's host port bindings and publishes no Redis port, leaving host 8000, 5432, and 6379 to other stacks such as Honcho. Host ports and container ports can differ.

```mermaid
flowchart LR
    subgraph Public["Public mode"]
        External["Browser"]
        Caddy["Caddy: host TCP 80 and 443"]
        External -->|"HTTP or HTTPS"| Caddy
        Caddy -->|"cbass.space"| PublicDash["dashboard:3000"]
        Caddy -->|"supabase.cbass.space"| PublicDB["kong:8000"]
        Caddy -->|"Other configured service hostnames"| PublicApps["Proxied service ports"]
        Caddy -->|"www.cbass.space"| Redirect["Redirect to cbass.space"]
    end

    subgraph Private["Private mode: selected loopback bindings"]
        Local["Browser on Docker host"]
        Local -->|"127.0.0.1:3002"| PrivateDash["dashboard:3000"]
        Local -->|"127.0.0.1:8081"| PrivateSearch["searxng:8080"]
        Local -->|"127.0.0.1:6901 over HTTPS"| PrivateKali["kali:6901"]
        Local -->|"127.0.0.1:18000 (CBASS_SUPABASE_HTTP_PORT)"| PrivateDB["Supabase gateway api-gw:8000"]
        Local -->|"127.0.0.1:15432 session / 6543 transaction"| PrivatePooler["Supavisor"]
        MCPClient["MCP client on Docker host"] -->|"127.0.0.1:3001/mcp with bearer token"| PrivateMCP["n8n-mcp:3000"]
    end
```

See [Networking](./networking.md#subdomain-routing-production) for the hostname and port reference. The Supabase loopback binding targets the `api-gw` gateway service of the pinned upstream release; see [Supabase Internal Architecture](#supabase-internal-architecture) for the gateway naming.

## 3. Data and Storage Layer

**[Open in FigJam](https://www.figma.com/online-whiteboard/create-diagram/040aa88a-f9b6-46ab-9c50-2b943ccd8993?utm_source=other&utm_content=edit_in_figjam)**

n8n uses the Supabase database for application state. Langfuse has a separate Postgres service and its own storage dependencies. Open WebUI and n8n-mcp retain application data in their own volumes; importing a workflow can add other dependencies.

```mermaid
flowchart LR
    N8N["n8n"] -->|"Workflows, credentials, executions"| SupabaseDB[("Supabase Postgres: db")]
    N8N -->|"Local instance state"| N8NVolume[("n8n_storage")]
    WebUI["Open WebUI"] --> WebUIVolume[("open-webui")]
    N8NMCP["n8n-mcp"] --> N8NMCPVolume[("n8n_mcp_data")]

    subgraph Observability["Langfuse storage"]
        Langfuse["Langfuse web and worker"]
        Langfuse -->|"Application data"| Postgres[("Postgres: postgres")]
        Langfuse -->|"Trace analytics"| ClickHouse[("ClickHouse")]
        Langfuse -->|"Event objects"| MinIO[("MinIO")]
        Langfuse -->|"Queue and cache"| Valkey[("Valkey: redis")]
    end
```

### Docker Named Volumes

| Volume | Container | Mount Path | Purpose |
|--------|-----------|------------|---------|
| `n8n_storage` | n8n | `/home/node/.n8n` | Local instance state; application data lives in `db` |
| `ollama_storage` | ollama | `/root/.ollama` | Downloaded model weights |
| `qdrant_storage` | qdrant | `/qdrant/storage` | Vector embeddings and indexes |
| `open-webui` | open-webui | `/app/backend/data` | Chat history, user settings |
| `n8n_mcp_data` | n8n-mcp | `/app/data` | n8n-mcp server data |
| `langfuse_postgres_data` | postgres | `/var/lib/postgresql/data` | Langfuse application state |
| `langfuse_clickhouse_data` | clickhouse | `/var/lib/clickhouse` | Analytics events |
| `langfuse_clickhouse_logs` | clickhouse | `/var/log/clickhouse-server` | ClickHouse logs |
| `langfuse_minio_data` | minio | `/data` | S3-compatible object storage |
| `caddy-data` | caddy | `/data` | TLS certificates |
| `caddy-config` | caddy | `/config` | Caddy config state |
| `valkey-data` | redis | `/data` | Valkey persistence |
| `kali-data` | kali | `/home/kasm-user` | Kali user home directory |

Neo4j uses host bind mounts, including `./neo4j/data` for the graph store. Supabase defines its own mounts in its upstream Compose file.

## 4. AI Request Flow (RAG Pipeline)

**[Open in FigJam](https://www.figma.com/online-whiteboard/create-diagram/fbfa2642-2f77-46d3-8e9a-fe6c35659bfd?utm_source=other&utm_content=edit_in_figjam)**

This example follows [the Open WebUI pipe](../../n8n_pipe.py) and the checked-in [V1 n8n workflow](../../n8n-tool-workflows/V1_Local_RAG_AI_Agent.json). Import and activate the workflow and configure the pipe before using this path. Direct Open WebUI chats do not require n8n.

```mermaid
sequenceDiagram
    actor User
    participant WebUI as Open WebUI
    participant Pipe as n8n_pipe.py
    participant N8N as n8n RAG workflow
    participant Ollama
    participant Qdrant

    User->>WebUI: Ask a question using the pipe
    WebUI->>Pipe: Pass messages and chat context
    Pipe->>N8N: POST chatInput and sessionId to the configured webhook
    N8N->>Ollama: Run the agent's chat model
    opt Agent uses the vector-store tool
        N8N->>Ollama: Embed the search query
        Ollama-->>N8N: Query vector
        N8N->>Qdrant: Search for similar document chunks
        Qdrant-->>N8N: Matching chunks
        N8N->>Ollama: Generate from retrieved context
    end
    Ollama-->>N8N: Model answer
    N8N-->>Pipe: Webhook JSON response
    Pipe-->>WebUI: Return output as the assistant message
    WebUI-->>User: Display reply
```

### Ollama Configuration (Apple Silicon)

With `--profile none` and the private override, Open WebUI is configured to reach native Ollama at `host.docker.internal:11434`. For that setup, configure n8n model connections to use the host endpoint too. Docker Ollama profiles use `ollama:11434` on the Compose network. See [Ollama on Apple Silicon](../services/ollama.md#apple-silicon-m-series-macs) for native setup.

## 5. Update and Deploy Pipeline

**[Open in FigJam](https://www.figma.com/online-whiteboard/create-diagram/22db788a-33fa-495f-84c7-4a22320f3bba?utm_source=other&utm_content=edit_in_figjam)**

### Refresh a running service image

```mermaid
flowchart LR
    Button["Dashboard update button"] -->|"POST /api/update with container name"| API["Next.js update route"]
    API --> Check{"Auth cookie present and service allowed?"}
    Check -->|"No"| Reject["Reject request"]
    Check -->|"Yes"| Hook["Internal updater webhook"]
    Hook --> Script["update-container.sh"]
    Script --> Pull["Pull selected image"]
    Pull --> Recreate["Recreate selected service"]
    Recreate --> Prune["Prune dangling images"]
```

### Start or redeploy the stack

```mermaid
flowchart TD
    Run["Run start_services.py from the desired checkout"]
    Run --> Preflight["Check prerequisites"]
    Preflight --> Bootstrap["Clone pinned upstream Supabase (self-hosted/v0.8.5) if supabase/ is missing; existing checkouts stay untouched"]
    Bootstrap --> StartDB["Start Supabase from the shared Compose model and wait for readiness"]
    StartDB --> StartMinIO["Start MinIO and wait for its health check"]
    StartMinIO --> StartAI["Start the remaining services with the selected profile and override"]
```

There is no initial `down`: every stage converges the same Compose model, and the selected root env file is passed with `--env-file` (`.env.local` for local runs). The one-shot `n8n-import` container only runs with the `restore` profile.

For code changes, update the checkout before running the launcher. The dashboard updater refreshes images; it does not fetch or deploy repo changes.

### Updatable Services

| Service | Container Name | Triggered By |
|---------|---------------|--------------|
| Open WebUI | `open-webui` | Dashboard button |
| n8n | `n8n` | Dashboard button |
| Langfuse | `langfuse-web` | Dashboard button |

The updater image contains the Docker CLI and Compose plugin. It uses the host Docker socket and the mode-specific `COMPOSE_FILE` from the Compose override.

## Supabase Internal Architecture

CBass pins the upstream Supabase checkout to the `self-hosted/v0.8.5` tag. That release routes traffic through an Envoy `api-gw` service that also answers to the `kong` and `envoy` network aliases, so the Caddyfile's `kong:8000` target and other `kong`-based container DNS keep resolving. **The alias is DNS only, not a Compose service name.** The checked-in port overrides target `api-gw` and `supavisor` directly; moving to a newer upstream pin requires re-checking those overrides before deploying.

```mermaid
flowchart LR
    Edge["Caddy or local client"] --> Gateway["Supabase API gateway: 8000"]

    subgraph Supabase["Supabase: selected API and database paths"]
        Gateway -->|"/auth/v1"| Auth["Auth"]
        Gateway -->|"/rest/v1"| Rest["PostgREST"]
        Gateway -->|"/realtime/v1"| Realtime["Realtime"]
        Gateway -->|"/storage/v1"| Storage["Storage"]
        Gateway --> Studio["Studio"]
        Studio --> Meta["Postgres Meta"]
        Auth & Rest & Realtime & Storage & Meta --> DB[("Postgres: db")]
        Pooler["Supavisor SQL pooler"] --> DB
    end

    SQL["SQL client"] --> Pooler
```

## Source files

- [`docker-compose.yml`](../../docker-compose.yml) — services, profiles, volumes, and the included upstream Supabase Compose file with the private Supabase port override.
- [`Caddyfile`](../../Caddyfile), [private override](../../docker-compose.override.private.yml), and [public override](../../docker-compose.override.public.yml) — browser entry points and dashboard service URLs; the public override also resets the `api-gw` and `supavisor` host ports.
- [`start_services.py`](../../start_services.py) and [private Supabase override](../../docker-compose.override.private.supabase.yml) — startup order and Supabase loopback port bindings.
- [`n8n_mcp.py`](../../n8n_mcp.py) and [`n8n-mcp/Dockerfile`](../../n8n-mcp/Dockerfile) — n8n-mcp image settings, token and API key setup, and client registration.
- [`n8n_pipe.py`](../../n8n_pipe.py) and [n8n workflow exports](../../n8n-tool-workflows/) — webhook contract and examples of model, retrieval, and storage integrations.
- [`dashboard/lib/services.ts`](../../dashboard/lib/services.ts), [update route](../../dashboard/app/api/update/route.ts), [webhook definition](../../scripts/hooks.json), and [update script](../../scripts/update-container.sh) — dashboard links, allowed updates, and container recreation.
