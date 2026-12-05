# n8n-mcp for the CBass stack: the upstream czlonkowski/n8n-mcp image, pinned,
# with the settings the local stack needs. docker-compose.yml supplies
# AUTH_TOKEN, N8N_API_URL and N8N_API_KEY at run time.
FROM ghcr.io/czlonkowski/n8n-mcp:2.106.0

# http: serve MCP over streamable HTTP at /mcp (Claude Code and Open WebUI
#   connect by URL instead of spawning a process).
# permissive: n8n is reached at a private Docker address, which the stricter
#   SSRF modes reject.
# Telemetry and the npm version check are off so the container makes no
#   outbound calls of its own. Enterprise-only tools are hidden because the
#   stack runs n8n Community.
ENV MCP_MODE=http \
    PORT=3000 \
    WEBHOOK_SECURITY_MODE=permissive \
    N8N_MCP_TELEMETRY_DISABLED=true \
    N8N_MCP_VERSION_CHECK_DISABLED=true \
    DISABLE_ENTERPRISE_TOOLS=true
