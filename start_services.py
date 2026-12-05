#!/usr/bin/env python3
"""
start_services.py

This script starts the local AI stack in phases: Supabase first (waited for
readiness), then MinIO (waited for readiness), then everything else. All phases
use one effective Docker Compose model: the root docker-compose.yml (which
includes the Supabase overlay) plus the selected private/public root overlay,
with the same project name ("localai") and the same selected env file. The
Supabase checkout is a sparse clone pinned to the "self-hosted/v0.8.5" tag
when first cloned; existing checkouts are never pulled or re-pinned.
"""

import os
import subprocess
import shutil
import argparse
import platform
import sys
import webbrowser

import n8n_mcp

# Official Supabase tag used for fresh sparse clones of supabase/docker.
# Existing checkouts are left at whatever version they hold.
SUPABASE_REF = "self-hosted/v0.8.5"

def run_command(cmd):
    print("Running:", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)

def preflight_checks(env_file):
    """Verify prerequisites before starting the stack."""
    errors = []
    warnings = []

    # 1. Docker is running
    try:
        subprocess.run(
            ["docker", "info"],
            capture_output=True, check=True
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        errors.append("Docker is not running. Start Docker Desktop and try again.")

    # 2. Docker Compose is available
    try:
        subprocess.run(
            ["docker", "compose", "version"],
            capture_output=True, check=True
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        errors.append("Docker Compose is not available. Install Docker Compose V2.")

    # 3. Env file exists
    if not os.path.exists(env_file):
        errors.append(f"Environment file not found: {env_file}")

    # 4. Disk space >= 20GB free
    try:
        stat = os.statvfs(".")
        free_gb = (stat.f_bavail * stat.f_frsize) / (1024 ** 3)
        if free_gb < 20:
            warnings.append(f"Low disk space: {free_gb:.1f}GB free (recommend >= 20GB)")
    except AttributeError:
        pass  # statvfs not available on Windows

    # 5. Key ports available (warn only)
    key_ports = {
        5678: "n8n",
        8080: "Open WebUI",
        3000: "Langfuse",
        3001: "n8n-mcp",
    }
    try:
        import socket
        for port, service in key_ports.items():
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(0.5)
                if s.connect_ex(("127.0.0.1", port)) == 0:
                    warnings.append(f"Port {port} is in use ({service})")
    except Exception:
        pass  # Non-critical

    # Print results
    if warnings:
        print("\n⚠ Preflight warnings:")
        for w in warnings:
            print(f"  - {w}")

    if errors:
        print("\n✗ Preflight failed:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)

    print("✓ Preflight checks passed")

def clone_supabase_repo():
    """Fetch the supported Supabase layout without modifying existing checkouts."""
    if not os.path.exists("supabase"):
        run_command([
            "git", "clone", "--filter=blob:none", "--no-checkout", "--depth", "1",
            "--branch", SUPABASE_REF, "https://github.com/supabase/supabase.git",
        ])
        run_command(["git", "-C", "supabase", "sparse-checkout", "set", "docker"])
        run_command(["git", "-C", "supabase", "checkout", SUPABASE_REF])
    if not os.path.isfile("supabase/docker/docker-compose.yml"):
        raise RuntimeError("Supabase checkout is missing docker/docker-compose.yml")

def get_supabase_services(env_file):
    """List Supabase services from its standalone compose file (no containers touched)."""
    cmd = ["docker", "compose", "--env-file", env_file,
           "-f", os.path.join("supabase", "docker", "docker-compose.yml"),
           "config", "--services"]
    print("Running:", " ".join(cmd))
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(
            "Could not list Supabase services from "
            "supabase/docker/docker-compose.yml: "
            + (result.stderr.strip() or result.stdout.strip())
        )
    services = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    if not services:
        raise RuntimeError("No Supabase services found in supabase/docker/docker-compose.yml")
    return services

def start_stack(profile, environment, env_file, wait_timeout):
    """Use one Compose model so later phases do not recreate ready services."""
    cmd = ["docker", "compose", "-p", "localai", "--env-file", env_file]
    if profile != "none":
        cmd.extend(["--profile", profile])
    cmd.extend(["-f", "docker-compose.yml", "-f", f"docker-compose.override.{environment}.yml"])

    services = get_supabase_services(env_file)
    wait_cmd = [*cmd, "up", "-d", "--wait", "--wait-timeout", str(wait_timeout)]
    print("Starting Supabase and waiting for readiness...", flush=True)
    run_command([*wait_cmd, *services])
    print("Starting MinIO and waiting for readiness...", flush=True)
    run_command([*wait_cmd, "minio"])
    print("Starting the remaining local AI services...", flush=True)
    run_command([*cmd, "up", "-d"])
    return cmd

def generate_searxng_secret_key():
    """Generate a secret key for SearXNG based on the current platform."""
    print("Checking SearXNG settings...")

    # Define paths for SearXNG settings files
    settings_path = os.path.join("searxng", "settings.yml")
    settings_base_path = os.path.join("searxng", "settings-base.yml")

    # Check if settings-base.yml exists
    if not os.path.exists(settings_base_path):
        print(f"Warning: SearXNG base settings file not found at {settings_base_path}")
        return

    # Check if settings.yml exists, if not create it from settings-base.yml
    if not os.path.exists(settings_path):
        print(f"SearXNG settings.yml not found. Creating from {settings_base_path}...")
        try:
            shutil.copyfile(settings_base_path, settings_path)
            print(f"Created {settings_path} from {settings_base_path}")
        except Exception as e:
            print(f"Error creating settings.yml: {e}")
            return
    else:
        print(f"SearXNG settings.yml already exists at {settings_path}")

    print("Generating SearXNG secret key...")

    # Detect the platform and run the appropriate command
    system = platform.system()

    try:
        if system == "Windows":
            print("Detected Windows platform, using PowerShell to generate secret key...")
            # PowerShell command to generate a random key and replace in the settings file
            ps_command = [
                "powershell", "-Command",
                "$randomBytes = New-Object byte[] 32; " +
                "(New-Object Security.Cryptography.RNGCryptoServiceProvider).GetBytes($randomBytes); " +
                "$secretKey = -join ($randomBytes | ForEach-Object { \"{0:x2}\" -f $_ }); " +
                "(Get-Content searxng/settings.yml) -replace 'ultrasecretkey', $secretKey | Set-Content searxng/settings.yml"
            ]
            subprocess.run(ps_command, check=True)

        elif system == "Darwin":  # macOS
            print("Detected macOS platform, using sed command with empty string parameter...")
            # macOS sed command requires an empty string for the -i parameter
            openssl_cmd = ["openssl", "rand", "-hex", "32"]
            random_key = subprocess.check_output(openssl_cmd).decode('utf-8').strip()
            sed_cmd = ["sed", "-i", "", f"s|ultrasecretkey|{random_key}|g", settings_path]
            subprocess.run(sed_cmd, check=True)

        else:  # Linux and other Unix-like systems
            print("Detected Linux/Unix platform, using standard sed command...")
            # Standard sed command for Linux
            openssl_cmd = ["openssl", "rand", "-hex", "32"]
            random_key = subprocess.check_output(openssl_cmd).decode('utf-8').strip()
            sed_cmd = ["sed", "-i", f"s|ultrasecretkey|{random_key}|g", settings_path]
            subprocess.run(sed_cmd, check=True)

        print("SearXNG secret key generated successfully.")

    except Exception as e:
        print(f"Error generating SearXNG secret key: {e}")
        print("You may need to manually generate the secret key using the commands:")
        print("  - Linux: sed -i \"s|ultrasecretkey|$(openssl rand -hex 32)|g\" searxng/settings.yml")
        print("  - macOS: sed -i '' \"s|ultrasecretkey|$(openssl rand -hex 32)|g\" searxng/settings.yml")
        print("  - Windows (PowerShell):")
        print("    $randomBytes = New-Object byte[] 32")
        print("    (New-Object Security.Cryptography.RNGCryptoServiceProvider).GetBytes($randomBytes)")
        print("    $secretKey = -join ($randomBytes | ForEach-Object { \"{0:x2}\" -f $_ })")
        print("    (Get-Content searxng/settings.yml) -replace 'ultrasecretkey', $secretKey | Set-Content searxng/settings.yml")

def check_and_fix_docker_compose_for_searxng():
    """Check and modify docker-compose.yml for SearXNG first run."""
    docker_compose_path = "docker-compose.yml"
    if not os.path.exists(docker_compose_path):
        print(f"Warning: Docker Compose file not found at {docker_compose_path}")
        return

    try:
        # Read the docker-compose.yml file
        with open(docker_compose_path, 'r') as file:
            content = file.read()

        # Default to first run
        is_first_run = True

        # Check if Docker is running and if the SearXNG container exists
        try:
            # Check if the SearXNG container is running
            container_check = subprocess.run(
                ["docker", "ps", "--filter", "name=searxng", "--format", "{{.Names}}"],
                capture_output=True, text=True, check=True
            )
            searxng_containers = container_check.stdout.strip().split('\n')

            # If SearXNG container is running, check inside for uwsgi.ini
            if any(container for container in searxng_containers if container):
                container_name = next(container for container in searxng_containers if container)
                print(f"Found running SearXNG container: {container_name}")

                # Check if uwsgi.ini exists inside the container
                container_check = subprocess.run(
                    ["docker", "exec", container_name, "sh", "-c", "[ -f /etc/searxng/uwsgi.ini ] && echo 'found' || echo 'not_found'"],
                    capture_output=True, text=True, check=False
                )

                if "found" in container_check.stdout:
                    print("Found uwsgi.ini inside the SearXNG container - not first run")
                    is_first_run = False
                else:
                    print("uwsgi.ini not found inside the SearXNG container - first run")
                    is_first_run = True
            else:
                print("No running SearXNG container found - assuming first run")
        except Exception as e:
            print(f"Error checking Docker container: {e} - assuming first run")

        if is_first_run and "cap_drop: - ALL" in content:
            print("First run detected for SearXNG. Temporarily removing 'cap_drop: - ALL' directive...")
            # Temporarily comment out the cap_drop line
            modified_content = content.replace("cap_drop: - ALL", "# cap_drop: - ALL  # Temporarily commented out for first run")

            # Write the modified content back
            with open(docker_compose_path, 'w') as file:
                file.write(modified_content)

            print("Note: After the first run completes successfully, you should re-add 'cap_drop: - ALL' to docker-compose.yml for security reasons.")
        elif not is_first_run and "# cap_drop: - ALL  # Temporarily commented out for first run" in content:
            print("SearXNG has been initialized. Re-enabling 'cap_drop: - ALL' directive for security...")
            # Uncomment the cap_drop line
            modified_content = content.replace("# cap_drop: - ALL  # Temporarily commented out for first run", "cap_drop: - ALL")

            # Write the modified content back
            with open(docker_compose_path, 'w') as file:
                file.write(modified_content)

    except Exception as e:
        print(f"Error checking/modifying docker-compose.yml for SearXNG: {e}")

def main():
    parser = argparse.ArgumentParser(description='Start the local AI and Supabase services.')
    parser.add_argument('--profile', choices=['cpu', 'gpu-nvidia', 'gpu-amd', 'none'], default='cpu',
                      help='Profile to use for Docker Compose (default: cpu)')
    parser.add_argument('--environment', choices=['private', 'public'], default='private',
                      help='Environment to use for Docker Compose (default: private)')
    parser.add_argument('--env-file', default='.env',
                      help='Path to environment file (default: .env)')
    parser.add_argument('--wait-timeout', type=int, default=300,
                        help='Seconds to wait per readiness phase (Supabase and MinIO; default: 300)')
    parser.add_argument('--open-dashboard', action='store_true',
                      help='Open dashboard in your default browser after startup')
    parser.add_argument('--dashboard-url', default='http://localhost:3002',
                      help='Dashboard URL to open when using --open-dashboard (default: http://localhost:3002)')
    args = parser.parse_args()
    if args.wait_timeout <= 0:
        parser.error('--wait-timeout must be greater than zero')

    env_file = args.env_file

    # Preflight checks
    preflight_checks(env_file)

    clone_supabase_repo()

    # Generate SearXNG secret key and check docker-compose.yml
    generate_searxng_secret_key()
    check_and_fix_docker_compose_for_searxng()

    # n8n-mcp needs its bearer token in the env file before Compose starts it.
    n8n_mcp.ensure_token(env_file)

    compose_cmd = start_stack(args.profile, args.environment, env_file, args.wait_timeout)

    # Private mode publishes n8n and Open WebUI on localhost, which the
    # connection steps (n8n API key, Open WebUI tool server, .mcp.json) use.
    if args.environment == "private":
        n8n_mcp.connect(env_file, compose_cmd)

    if args.open_dashboard:
        print(f"Opening dashboard: {args.dashboard_url}")
        try:
            webbrowser.open(args.dashboard_url)
        except Exception as e:
            print(f"Warning: Could not open browser automatically: {e}")

if __name__ == "__main__":
    main()
