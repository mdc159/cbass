#!/usr/bin/env python3
"""Mirror Studio 54 (Infisical) keys into 1Password so phones/iPad get them too.

Scheduled hourly on the studio54 VPS (agent s54-cron, root crontab, /opt/cbass-sync) — no Mac job.
Run through the launcher so keys + the 1Password service-account token are injected:
    ~/.config/studio54/run s54-cron -- python3 -I /opt/cbass-sync/s54-keys-to-1password.py
Items: vault "Studio 54 automation", category API Credential, title "S54 key: NAME", tag s54-key.
Only changed/missing items are written. Values are never printed.
"""
import hashlib, json, os, subprocess, sys

VAULT = os.environ.get("S54_OP_VAULT", "Studio 54 automation")
TAG = "s54-key"
PER_MACHINE = {"OPENAI_API_KEY"}  # each enrolled machine gets its own budgeted gateway key


def op(*args, stdin=None):
    r = subprocess.run(["op", *args], input=stdin, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"op {args[0]} {args[1] if len(args) > 1 else ''}: {r.stderr.strip()[:200]}")
    return r.stdout


def key_names():
    local = "/opt/studio54/keys.sh"
    cmd = [local, "list"] if os.path.exists(local) else ["ssh", "-o", "BatchMode=yes", "studio54", local, "list"]
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    return sorted({l.split()[0] for l in out.splitlines() if l.strip()})


def digest(v):
    return hashlib.sha256(v.encode()).hexdigest()


def main():
    existing = {i["title"]: i["id"] for i in json.loads(
        op("item", "list", "--vault", VAULT, "--tags", TAG, "--format", "json"))}
    added = updated = same = skipped = 0
    for name in key_names():
        if name in PER_MACHINE:
            skipped += 1
            continue
        val = os.environ.get(name)
        if not val:
            print(f"not delivered by launcher: {name}")
            continue
        title = f"S54 key: {name}"
        if title in existing:
            cur = json.loads(op("item", "get", existing[title], "--vault", VAULT, "--reveal", "--format", "json"))
            curv = next((f.get("value", "") for f in cur.get("fields", []) if f.get("id") == "credential"), "")
            if digest(curv) == digest(val):
                same += 1
                continue
            op("item", "delete", existing[title], "--vault", VAULT, "--archive")
            updated += 1
        else:
            added += 1
        tmpl = {"title": title, "category": "API_CREDENTIAL", "tags": [TAG],
                "fields": [{"id": "credential", "type": "CONCEALED", "label": "credential", "value": val},
                           {"id": "notesPlain", "type": "STRING", "purpose": "NOTES",
                            "value": f"Mirrored from Studio 54 Infisical key {name}. Source of truth: "
                                     "ssh studio54 /opt/studio54/keys.sh set NAME. Re-run "
                                     "scripts/s54-keys-to-1password.py to resync."}]}
        op("item", "create", "--vault", VAULT, "--format", "json", stdin=json.dumps(tmpl))
    print(f"added {added}, updated {updated}, unchanged {same}, per-machine skipped {skipped}")


if __name__ == "__main__":
    sys.exit(main())
