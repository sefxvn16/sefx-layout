#!/usr/bin/env python3
"""Claude Code hook entry for sefx-layout.

  hook.py pre   PreToolUse (Write): block a new file in a folder, or a new
                root file, that the folder map does not declare.
  hook.py stop  Stop: block ending the turn while there are layout errors not
                listed in the baseline. Lets the turn end the second time
                (stop_hook_active) so it never loops.

Exit 2 with a message on stderr blocks; Claude Code shows the message to Claude.
Never modifies files."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import layout_map  # noqa: E402
from check_layout import ConfigError, build_config, drop_baselined, run_checks  # noqa: E402
from common import CONFIG_DIR, fmt  # noqa: E402

MAX_LINES = 20


def read_input() -> dict:
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def project_root(data: dict) -> Path:
    here = Path(__file__).resolve()
    if here.parents[1].name == CONFIG_DIR:
        return here.parents[2]
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ".").resolve()


def say(msg: str) -> None:
    sys.stderr.buffer.write((msg + "\n").encode("utf-8"))


def pre(data: dict, root: Path) -> int:
    raw = (data.get("tool_input") or {}).get("file_path")
    if not raw:
        return 0
    p = Path(raw).resolve()
    if p.exists():
        return 0
    try:
        parts = p.relative_to(root).parts
    except ValueError:
        return 0
    try:
        cfg = build_config(root)
    except ConfigError as e:
        say(f"sefx-layout: config problem, map check skipped: {e}")
        return 0
    spec = layout_map.load_map(root)
    if spec is None or not spec.entries:
        return 0
    reason = layout_map.check_new_file(cfg, spec, parts)
    if reason is None:
        return 0
    say(f"sefx-layout: {reason}. Propose the location to the user with a reason; "
        f"once approved, add it to {spec.source}, then create the file.")
    return 2


def stop(data: dict, root: Path) -> int:
    if data.get("stop_hook_active"):
        return 0
    try:
        cfg = build_config(root)
    except ConfigError as e:
        say(f"sefx-layout: config problem, check skipped: {e}")
        return 0
    rep = run_checks(cfg)
    drop_baselined(rep, root)
    if not rep.errors:
        return 0
    lines = [fmt(e) for e in rep.errors]
    more = f"\n... and {len(lines) - MAX_LINES} more" if len(lines) > MAX_LINES else ""
    say("sefx-layout: layout errors remain. Fix the ones this turn caused; for the rest, "
        "tell the user and propose a fix (do not move or split files without approval).\n"
        + "\n".join(lines[:MAX_LINES]) + more)
    return 2


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in ("pre", "stop"):
        say("usage: hook.py pre|stop")
        return 0
    data = read_input()
    root = project_root(data)
    return pre(data, root) if sys.argv[1] == "pre" else stop(data, root)


if __name__ == "__main__":
    sys.exit(main())
