#!/usr/bin/env python3
"""
n8n_mcp.py

Brings up the n8n-mcp server (n8n-mcp/Dockerfile) and connects it to the rest
of the stack. start_services.py runs these steps on every start; the script
also runs alone:

    python n8n_mcp.py --env-file .env.local

Steps, each skipped when already done:
  1. Generate N8N_MCP_AUTH_TOKEN (the bearer token clients present).
  2. Create an n8n API key and store it as N8N_API_KEY.
  3. Build and start the n8n-mcp container.
  4. Register n8n-mcp in Open WebUI as an MCP tool server.
  5. Add n8n-mcp to .mcp.json so Claude Code connects to it.

Both secrets live in the env file; .mcp.json is gitignored. Steps 2 and 4 sign
in with CBASS_LOGIN_EMAIL plus CBASS_N8N_PASSWORD / CBASS_PASSWORD from the
env file. Without those, the script prints the manual step instead.
"""

import argparse
import http.cookiejar
import json
import os
import secrets
import subprocess
import time
import urllib.error
import urllib.request

N8N_URL = "http://127.0.0.1:5678"
WEBUI_URL = "http://127.0.0.1:8080"
MCP_URL = "http://127.0.0.1:3001"          # host port, see the private override
MCP_URL_IN_DOCKER = "http://n8n-mcp:3000"  # how other containers reach it
# 127.0.0.1, not localhost: the stack binds IPv4 only, and localhost can resolve
# to ::1, where an unrelated process may listen on the same port.
NAME = "n8n-mcp"


def read_env(env_file):
    env = {}
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                env[key.strip()] = value.strip().strip("'\"")
    return env


def set_env(env_file, key, value):
    with open(env_file, "a") as f:
        f.write(f"\n{key}={value}\n")
    print(f"Stored {key} in {env_file}")


def request(opener, url, body=None, token=None):
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode() if body is not None else None
    with opener.open(urllib.request.Request(url, data=data, headers=headers), timeout=30) as resp:
        text = resp.read().decode()
    try:
        return json.loads(text)
    except ValueError:
        return text


def wait_for(url, seconds=120):
    deadline = time.time() + seconds
    while time.time() < deadline:
        try:
            urllib.request.urlopen(url, timeout=5)
            return True
        except urllib.error.HTTPError:
            return True  # the server answers; any status proves it is up
        except OSError:
            time.sleep(2)
    return False


def ensure_token(env_file):
    """Step 1. Runs before `docker compose up`, which requires the token."""
    if not read_env(env_file).get("N8N_MCP_AUTH_TOKEN"):
        set_env(env_file, "N8N_MCP_AUTH_TOKEN", secrets.token_urlsafe(32))


def ensure_api_key(env_file):
    """Step 2. Returns True when the env file holds an n8n API key."""
    env = read_env(env_file)
    if env.get("N8N_API_KEY"):
        return True
    email, password = env.get("CBASS_LOGIN_EMAIL"), env.get("CBASS_N8N_PASSWORD")
    if not (email and password):
        print("No N8N_API_KEY: create one in n8n (Settings > n8n API), add it to "
              f"{env_file} as N8N_API_KEY and run this script again.")
        return False
    if not wait_for(f"{N8N_URL}/healthz"):
        print(f"n8n did not answer at {N8N_URL}; skipping the API key.")
        return False
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    try:
        request(opener, f"{N8N_URL}/rest/login",
                {"emailOrLdapLoginId": email, "password": password})
        scopes = request(opener, f"{N8N_URL}/rest/api-keys/scopes")["data"]
        created = request(opener, f"{N8N_URL}/rest/api-keys",
                          {"label": NAME, "scopes": scopes, "expiresAt": None})
        set_env(env_file, "N8N_API_KEY", created["data"]["rawApiKey"])
        return True
    except (OSError, KeyError) as e:
        print(f"Could not create the n8n API key ({e}). Create one in n8n "
              f"(Settings > n8n API) and add it to {env_file} as N8N_API_KEY.")
        return False


def start_container(compose_cmd):
    """Step 3. Recreates the container when its image or environment changed."""
    cmd = [*compose_cmd, "up", "-d", "--build", NAME]
    print("Running:", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)
    if not wait_for(f"{MCP_URL}/health", 90):
        raise RuntimeError(f"n8n-mcp did not answer at {MCP_URL}/health")


def connect_open_webui(env):
    """Step 4. Adds n8n-mcp to Admin Settings > External Tools."""
    email, password = env.get("CBASS_LOGIN_EMAIL"), env.get("CBASS_PASSWORD")
    if not (email and password):
        print("Open WebUI: add the tool server by hand under Admin Settings > External Tools "
              f"(type MCP, URL {MCP_URL_IN_DOCKER}/mcp, bearer N8N_MCP_AUTH_TOKEN).")
        return
    opener = urllib.request.build_opener()
    try:
        admin = request(opener, f"{WEBUI_URL}/api/v1/auths/signin",
                        {"email": email, "password": password})["token"]
        url = f"{WEBUI_URL}/api/v1/configs/tool_servers"
        servers = request(opener, url, token=admin)["TOOL_SERVER_CONNECTIONS"]
        servers = [s for s in servers if (s.get("info") or {}).get("id") != NAME]
        servers.append({
            "type": "mcp",
            "url": f"{MCP_URL_IN_DOCKER}/mcp",
            "path": "",
            "auth_type": "bearer",
            "key": env["N8N_MCP_AUTH_TOKEN"],
            "config": {"enable": True},
            "info": {"id": NAME, "name": "n8n",
                     "description": "Build, validate and run n8n workflows."},
        })
        request(opener, url, {"TOOL_SERVER_CONNECTIONS": servers}, token=admin)
        print("Open WebUI: n8n-mcp registered as an MCP tool server.")
    except (OSError, KeyError) as e:
        print(f"Open WebUI: could not register n8n-mcp ({e}).")


def write_mcp_json(env, path=".mcp.json"):
    """Step 5. Keeps every other server already in the file."""
    config = {}
    if os.path.exists(path):
        with open(path) as f:
            config = json.load(f)
    config.setdefault("mcpServers", {})[NAME] = {
        "type": "http",
        "url": f"{MCP_URL}/mcp",
        "headers": {"Authorization": f"Bearer {env['N8N_MCP_AUTH_TOKEN']}"},
    }
    with open(path, "w") as f:
        json.dump(config, f, indent=2)
        f.write("\n")
    os.chmod(path, 0o600)
    print(f"Claude Code: n8n-mcp written to {path} (restart Claude Code to load it).")


def connect(env_file, compose_cmd):
    """Steps 2-5, for a stack that is already up in private mode."""
    ensure_api_key(env_file)
    start_container(compose_cmd)
    env = read_env(env_file)
    connect_open_webui(env)
    write_mcp_json(env)


def main():
    parser = argparse.ArgumentParser(description="Start n8n-mcp and connect it to n8n, Open WebUI and Claude Code.")
    parser.add_argument("--env-file", default=".env", help="Path to environment file (default: .env)")
    args = parser.parse_args()
    ensure_token(args.env_file)
    connect(args.env_file, [
        "docker", "compose", "-p", "localai", "--env-file", args.env_file,
        "-f", "docker-compose.yml", "-f", "docker-compose.override.private.yml",
    ])


if __name__ == "__main__":
    main()
