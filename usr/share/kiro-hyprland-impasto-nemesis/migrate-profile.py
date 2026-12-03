#!/usr/bin/env python3
"""Bring a changed Kiro impasto default to users who never changed that setting."""

# impasto saves every setting, so "never chosen" cannot be told from "old default".
# Each migration in profile-migrations.json therefore only replaces a value that
# still equals the old Kiro default, and runs once per user: the ids done are kept,
# so a user who picks the old value again later keeps it.
#
# Run by kiro-hyprland-impasto-session before the shell starts. Any error leaves
# every file as it was (all files are computed first, then written).

import datetime
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SHARE = Path("/usr/share/kiro-hyprland-impasto-nemesis")
TABLE = Path(os.environ.get("KIRO_IMPASTO_MIGRATIONS", SHARE / "profile-migrations.json"))
HOME = Path.home()
STATE = Path(os.environ.get("XDG_STATE_HOME") or HOME / ".local/state")
DATA = Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local/share")
DONE = STATE / "kiro-hyprland-impasto/profile-migrations-done"
SETTINGS = STATE / "quickshell/settings.json"
PROFILES = STATE / "quickshell/profiles.json"
SHIPPED = DATA / "impasto/profiles/1-kiro.json"


def _same(a, b) -> bool:
    # Strict: in Python True == 1, but a bool setting must not match a number.
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def _shape(value) -> str:
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, (int, float)):
        return "number"
    return type(value).__name__


def _apply(settings: dict, step: dict) -> bool:
    key, old, new = step["key"], step.get("old"), step.get("new")
    # impasto drops a value whose type differs from its default and falls back to upstream's,
    # so a table entry that changes the type would do harm: skip it.
    if old is not None and new is not None and _shape(old) != _shape(new):
        return False
    if "binding" not in step:
        if key not in settings or not _same(settings[key], old):
            return False
        settings[key] = new
        return True
    keys = settings.get(key)
    if not isinstance(keys, dict):
        return False
    name = step["binding"]
    # old null = the binding was not in Kiro's map; new null = it leaves the map.
    if not _same(keys.get(name), old):
        return False
    if new is None:
        keys.pop(name, None)
    else:
        keys[name] = new
    return True


def _shell_running() -> bool:
    # Only this user's qs itself: impasto's helpers (clipboard.py, stats.py) carry the same path and outlive
    # it, and another user's shell on the same machine must not block this user's migrations.
    found = subprocess.run(["pgrep", "-u", str(os.getuid()), "-f", "(^|/)qs .*quickshell/impasto"],
                           capture_output=True, check=False)
    return found.returncode == 0


def main() -> int:
    """Apply every pending migration to the settings, the stored profiles and the shipped profile copy."""
    steps = json.loads(TABLE.read_text(encoding="utf-8")).get("migrations", [])
    done = set(DONE.read_text(encoding="utf-8").split()) if DONE.exists() else set()
    pending = [step for step in steps if step["id"] not in done]
    if not pending or not SETTINGS.exists() or _shell_running():
        return 0

    files = {path: json.loads(path.read_text(encoding="utf-8"))
             for path in (SETTINGS, PROFILES, SHIPPED) if path.exists()}
    targets = {SETTINGS: [files[SETTINGS]]}
    if PROFILES in files:
        # The active profile's copy there is stale by design (refreshed from settings.json on a switch away).
        active = files[PROFILES].get("active")
        targets[PROFILES] = [item["settings"] for item in files[PROFILES].get("profiles", [])
                             if isinstance(item.get("settings"), dict) and item.get("id") != active]
    if SHIPPED in files and isinstance(files[SHIPPED].get("settings"), dict):
        targets[SHIPPED] = [files[SHIPPED]["settings"]]

    changed = set()
    for step in pending:
        for path, blocks in targets.items():
            for settings in blocks:
                if _apply(settings, step):
                    changed.add(path)
                    print(f"{step['id']}: {path.name}", file=sys.stderr)

    if changed:
        backup = STATE / "kiro-hyprland-impasto" / f"before-migration-{datetime.datetime.now():%Y%m%d-%H%M%S}"
        backup.mkdir(parents=True, exist_ok=True)
        for path in changed:
            shutil.copy2(path, backup / path.name)
        for path in changed:
            indent = 2 if path == SHIPPED else 4
            # Through a link (a dotfiles setup) to its target, so the link itself stays.
            real = path.resolve()
            temp = real.with_name(real.name + ".kiro-new")
            temp.write_text(json.dumps(files[path], indent=indent, ensure_ascii=False) + "\n", encoding="utf-8")
            os.replace(temp, real)

    DONE.parent.mkdir(parents=True, exist_ok=True)
    DONE.write_text("".join(f"{i}\n" for i in sorted(done | {step["id"] for step in pending})), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
