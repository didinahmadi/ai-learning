#!/usr/bin/env python3
"""Kirim ringkasan progres proyek ke webhook n8n (untuk pengingat Telegram).

Membaca tasks/README.md (status task) dan tasks/LOG.md (entri sesi terbaru),
lalu POST JSON kecil ke n8n. Hanya ringkasan yang dikirim, bukan kode/isi buku.

Pemakaian:
    python3 scripts/report_status.py            # kirim
    python3 scripts/report_status.py --dry-run  # tampilkan payload saja
    python3 scripts/report_status.py --from-git-push --quiet  # dipakai hook pre-push

Hanya memakai library standar Python (tanpa dependensi).
"""

import argparse
import json
import re
import sys
from datetime import date
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS_INDEX = ROOT / "tasks" / "README.md"
LOG_FILE = ROOT / "tasks" / "LOG.md"
ENV_FILE = Path(__file__).resolve().parent / ".env"

PHASE_HEADING = re.compile(r"^##\s+Phase\s+(\d+)\s+—\s+(.+?)\s*$")
TASK_ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*\[(.+?)\]\(.+?\)\s*\|\s*(✅|🔄|⬜)\s*\|")
LOG_HEADING = re.compile(r"^##\s+(\d{4}-\d{2}-\d{2})\s*$")


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    if not path.exists():
        return env
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def parse_tasks(text: str) -> list[dict]:
    """Return phases: [{number, name, tasks: [{number, title, status}]}]."""
    phases: list[dict] = []
    for line in text.splitlines():
        if m := PHASE_HEADING.match(line):
            phases.append({"number": int(m[1]), "name": m[2], "tasks": []})
        elif (m := TASK_ROW.match(line)) and phases:
            phases[-1]["tasks"].append({"number": int(m[1]), "title": m[2], "status": m[3]})
    return phases


def current_progress(phases: list[dict]) -> dict:
    for phase in phases:
        tasks = phase["tasks"]
        pending = [t for t in tasks if t["status"] != "✅"]
        if not pending:
            continue
        in_progress = [t for t in pending if t["status"] == "🔄"]
        nxt = (in_progress or pending)[0]
        return {
            "phase": phase["number"],
            "phase_name": phase["name"],
            "done": len(tasks) - len(pending),
            "total": len(tasks),
            "next_task": f"{phase['number']}-{nxt['number']} {nxt['title']}",
            "next_task_in_progress": nxt["status"] == "🔄",
        }
    return {"phase": None, "phase_name": "Semua phase selesai", "done": 0, "total": 0,
            "next_task": None, "next_task_in_progress": False}


def latest_log_entry(text: str) -> dict:
    """Newest entry is the first `## YYYY-MM-DD` heading."""
    entry: dict = {"last_session_date": None, "stopped_at": None, "next_step": None}
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if m := LOG_HEADING.match(line):
            entry["last_session_date"] = m[1]
            for body in lines[i + 1:]:
                if body.startswith("## "):
                    break
                if body.startswith("- Berhenti di:"):
                    entry["stopped_at"] = body.split(":", 1)[1].strip()
                elif body.startswith("- Langkah pertama berikutnya:"):
                    entry["next_step"] = body.split(":", 1)[1].strip()
            break
    return entry


def build_payload() -> dict:
    progress = current_progress(parse_tasks(TASKS_INDEX.read_text(encoding="utf-8")))
    log = latest_log_entry(LOG_FILE.read_text(encoding="utf-8")) if LOG_FILE.exists() else {}
    return {"project": "self-learning", **progress, **log}


def mark_worked_today(payload: dict) -> bool:
    """Push berarti hari ini ada aktivitas. Return True jika LOG.md sudah ada entri hari ini."""
    today = date.today().isoformat()
    log_is_today = payload.get("last_session_date") == today
    payload["last_session_date"] = today
    return log_is_today


def send(payload: dict, url: str, secret: str) -> None:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "X-Reminder-Secret": secret},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        print(f"Terkirim ke n8n (HTTP {response.status}).")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="tampilkan payload, jangan kirim")
    parser.add_argument("--from-git-push", action="store_true",
                        help="anggap hari ini sudah bekerja (dipanggil dari hook pre-push)")
    parser.add_argument("--quiet", action="store_true", help="jangan tampilkan payload")
    args = parser.parse_args()

    payload = build_payload()
    if args.from_git_push and not mark_worked_today(payload):
        print("[pengingat] tasks/LOG.md belum ada entri hari ini. Ketik 'tutup sesi' "
              "agar catatan 'berhenti di' ikut terkirim.", file=sys.stderr)
    if not args.quiet:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    if args.dry_run:
        return 0

    env = load_env(ENV_FILE)
    url, secret = env.get("N8N_STATUS_WEBHOOK_URL"), env.get("N8N_STATUS_SECRET")
    if not url or not secret:
        print(f"Isi N8N_STATUS_WEBHOOK_URL dan N8N_STATUS_SECRET di {ENV_FILE}", file=sys.stderr)
        return 1
    try:
        send(payload, url, secret)
    except urllib.error.HTTPError as exc:
        print(f"n8n menolak (HTTP {exc.code}). Cek secret dan workflow Active.", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"Tidak bisa menghubungi n8n: {exc.reason}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
