#!/usr/bin/env python3
"""Hook entry for sefx-layout (Claude Code and Antigravity).

  hook.py pre       Claude Code PreToolUse (Write): exit 2 + stderr blocks.
  hook.py stop      Claude Code Stop: exit 2 + stderr blocks (once per turn).
  hook.py agy-pre   Antigravity PreToolUse (write_file): JSON stdout decision.
  hook.py agy-stop  Antigravity Stop: JSON stdout decision (once per turn).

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
AGY_SKIP_TERMINATIONS = {
    "USER_CANCELED", "ERROR", "MAX_INVOCATIONS", "MAX_FORCED_INVOCATIONS", "MAX_TOKEN_BUDGET_EXCEEDED"
}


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
    ws = data.get("workspacePaths")
    first_ws = ws[0] if isinstance(ws, list) and ws else None
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or first_ws or ".").resolve()


def say(msg: str) -> None:
    sys.stderr.buffer.write((msg + "\n").encode("utf-8"))


def say_json(obj: dict) -> None:
    sys.stdout.buffer.write((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))


def pre_reason(root: Path, raw_path: str | None) -> tuple[str | None, str | None]:
    """Return (block_reason, warning_note) for creating a file at raw_path."""
    if not raw_path:
        return None, None
    p = Path(raw_path).resolve()
    if p.exists():
        return None, None
    try:
        parts = p.relative_to(root).parts
    except ValueError:
        return None, None
    try:
        cfg = build_config(root)
    except ConfigError as e:
        return None, f"sefx-layout: config problem, map check skipped: {e}"
    spec = layout_map.load_map(root)
    if spec is None or not spec.entries:
        return None, None
    reason = layout_map.check_new_file(cfg, spec, parts)
    if reason is None:
        return None, None
    return (f"sefx-layout: {reason}. Propose the location to the user with a reason; "
            f"once approved, add it to {spec.source}, then create the file."), None


def stop_message(root: Path) -> tuple[str | None, str | None]:
    """Return (block_message, warning_note) when layout errors remain."""
    try:
        cfg = build_config(root)
    except ConfigError as e:
        return None, f"sefx-layout: config problem, check skipped: {e}"
    rep = run_checks(cfg)
    drop_baselined(rep, root)
    if not rep.errors:
        return None, None
    lines = [fmt(e) for e in rep.errors]
    more = f"\n... and {len(lines) - MAX_LINES} more" if len(lines) > MAX_LINES else ""
    return ("sefx-layout: layout errors remain. Fix the ones this turn caused; for the rest, "
            "tell the user and propose a fix (do not move or split files without approval).\n"
            + "\n".join(lines[:MAX_LINES]) + more), None


def pre(data: dict, root: Path) -> int:
    raw = (data.get("tool_input") or {}).get("file_path")
    msg, note = pre_reason(root, raw)
    if note:
        say(note)
    if msg:
        say(msg)
        return 2
    return 0


def stop(data: dict, root: Path) -> int:
    if data.get("stop_hook_active"):
        return 0
    msg, note = stop_message(root)
    if note:
        say(note)
    if msg:
        say(msg)
        return 2
    return 0


def agy_pre(data: dict, root: Path) -> int:
    args = (data.get("toolCall") or {}).get("args") or {}
    raw = args.get("Path") or args.get("path")
    msg, note = pre_reason(root, raw)
    if note:
        say(note)
    say_json({"decision": "deny", "reason": msg} if msg else {"decision": "allow"})
    return 0


def agy_stop(data: dict, root: Path) -> int:
    if data.get("continuationActive") or data.get("terminationReason") in AGY_SKIP_TERMINATIONS:
        say_json({})
        return 0
    msg, note = stop_message(root)
    if note:
        say(note)
    say_json({"decision": "continue", "reason": msg} if msg else {})
    return 0


def main() -> int:
    modes = {"pre": pre, "stop": stop, "agy-pre": agy_pre, "agy-stop": agy_stop}
    if len(sys.argv) != 2 or sys.argv[1] not in modes:
        say("usage: hook.py pre|stop|agy-pre|agy-stop")
        return 0
    data = read_input()
    root = project_root(data)
    return modes[sys.argv[1]](data, root)


if __name__ == "__main__":
    sys.exit(main())
