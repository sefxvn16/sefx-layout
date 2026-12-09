#!/usr/bin/env python3
"""Layout check for a project, per the sefx-layout skill.

Reads .sefx-layout/config.json when present; command-line options add to it.
Checks the folder map, size limits, references escaping the source folder,
links and orphan design docs, the open-items ledger, language files, large
files and Git LFS, secrets in git, notebook outputs and old backups.

Read-only, except --write-baseline, which writes .sefx-layout/baseline.json.

Usage:
  python check_layout.py <root> [--src DIR] [--profile NAME] [--tier medium|pro]
                         [--design DIR] [--refs DIR] [--base-lang en]
                         [--mode warn|fail] [--new-only] [--write-baseline]
                         [--backup-days 30] [--allow FILE] [--config FILE]
  python check_layout.py <skill or plugin folder> --skill [--names-from DIR] [--mode fail]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import files_check  # noqa: E402
import layout_map  # noqa: E402
import locale_check  # noqa: E402
import profiles  # noqa: E402
import refs_check  # noqa: E402
import skill_check  # noqa: E402
from common import (BASELINE_NAME, CONFIG_DIR, CONFIG_NAME, TIERS, VERSION, Config, Report,  # noqa: E402
                    Source, baseline_key, fmt, load_json_file, read_text, rel)


class ConfigError(Exception):
    pass


def load_config_json(root: Path, cfg_path: Path, explicit: bool) -> dict:
    if not cfg_path.is_file():
        if explicit:
            raise ConfigError(f"config file not found: {cfg_path}")
        return {}
    try:
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ConfigError(f"invalid config {rel(root, cfg_path)}: {e}") from e
    if not isinstance(data, dict):
        raise ConfigError(f"config {rel(root, cfg_path)} must be a JSON object")
    return data


def build_config(root: Path, args: argparse.Namespace | None = None) -> Config:
    a = args or argparse.Namespace(config=None, src=[], profile=None, tier=None, design=[], refs=[],
                                   base_lang=None, backup_days=None, allow=None)
    cfg_path = Path(a.config) if a.config else root / CONFIG_DIR / CONFIG_NAME
    raw = load_config_json(root, cfg_path, bool(a.config))
    cfg = Config(root=root)
    cfg.tier = a.tier or raw.get("tier", "medium")
    if cfg.tier not in TIERS:
        raise ConfigError(f"tier must be one of {', '.join(TIERS)}, got '{cfg.tier}'")
    for s in raw.get("sources", []):
        if isinstance(s, str):
            s = {"path": s}
        cfg.sources.append(Source(root / s["path"], s.get("profile", ""), s.get("framework", "")))
    for s in a.src:
        cfg.sources.append(Source(root / s, a.profile or "", ""))
    if a.profile:
        for s in cfg.sources:
            s.profile = s.profile or a.profile
    for s in cfg.sources:
        if s.profile and s.profile not in profiles.PROFILES:
            raise ConfigError(f"unknown profile '{s.profile}'; use one of {', '.join(profiles.names())}")
    cfg.design = [root / x for x in raw.get("design", [])] + [root / x for x in a.design]
    cfg.refs = [root / x for x in raw.get("refs", [])] + [root / x for x in a.refs]
    cfg.base_lang = a.base_lang or raw.get("base_lang", "en")
    cfg.backup_days = a.backup_days if a.backup_days is not None else int(raw.get("backup_days", 30))
    cfg.allow = [x for x in raw.get("allow", []) if isinstance(x, str)]
    if a.allow:
        cfg.allow += [ln.strip() for ln in (read_text(Path(a.allow)) or "").splitlines()
                      if ln.strip() and not ln.strip().startswith("#")]
    missing = [rel(root, x) for x in cfg.srcs + cfg.design + cfg.refs if not x.is_dir()]
    if missing:
        raise ConfigError(f"folder not found: {', '.join(missing)}")
    return cfg


def run_checks(cfg: Config) -> Report:
    rep = Report()
    layout_map.check_map(cfg, rep)
    files_check.check_sizes(cfg, rep)
    refs_check.check_source(cfg, rep)
    locale_check.run(cfg, rep)
    refs_check.check_links(cfg, rep)
    refs_check.check_ledger(cfg, rep)
    layout_map.check_shape(cfg, rep)
    files_check.check_large(cfg, rep)
    files_check.check_git_hygiene(cfg, rep)
    files_check.check_notebooks(cfg, rep)
    files_check.check_backup_dirs(cfg, rep)
    files_check.check_backups(cfg, rep)
    if not cfg.sources:
        rep.notes.append("note: no source folder (config 'sources' or --src), source checks skipped")
    if not cfg.design:
        rep.notes.append("note: no design folder, orphan and open-items checks skipped")
    return rep


def baseline_path(root: Path) -> Path:
    return root / CONFIG_DIR / BASELINE_NAME


def load_baseline(root: Path) -> set[str]:
    return set(load_json_file(baseline_path(root)).get("errors", []))


def drop_baselined(rep: Report, root: Path) -> int:
    known = load_baseline(root)
    before = len(rep.errors)
    rep.errors = [e for e in rep.errors if baseline_key(e) not in known]
    return before - len(rep.errors)


def write_baseline(rep: Report, root: Path) -> Path:
    p = baseline_path(root)
    p.parent.mkdir(exist_ok=True)
    keys = sorted({baseline_key(e) for e in rep.errors})
    p.write_text(json.dumps({"version": VERSION, "errors": keys}, ensure_ascii=False, indent=2) + "\n",
                 encoding="utf-8")
    return p


def print_report(rep: Report, hidden: int = 0) -> None:
    for title, items in (("ERRORS", [fmt(e) for e in rep.errors]),
                         ("WARNINGS", [fmt(w) for w in rep.warnings]), ("BACKUPS", rep.info)):
        print(f"== {title} ({len(items)})")
        for it in items:
            print(it)
    if hidden:
        print(f"note: {hidden} errors listed in {CONFIG_DIR}/{BASELINE_NAME} hidden (--new-only)")
    for n in rep.notes:
        print(n)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Project layout check (sefx-layout)")
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--config", help=f"config file (default <root>/{CONFIG_DIR}/{CONFIG_NAME})")
    ap.add_argument("--src", action="append", default=[], help="source folder, relative to root")
    ap.add_argument("--profile", choices=profiles.names(), help="profile for --src folders")
    ap.add_argument("--tier", choices=TIERS)
    ap.add_argument("--design", "--docs", dest="design", action="append", default=[],
                    help="settled design folder (--docs is the old name)")
    ap.add_argument("--refs", action="append", default=[], help="reference folder")
    ap.add_argument("--base-lang", help="base language code (default en)")
    ap.add_argument("--mode", choices=("warn", "fail"), default="warn")
    ap.add_argument("--new-only", action="store_true", help=f"ignore errors listed in {CONFIG_DIR}/{BASELINE_NAME}")
    ap.add_argument("--write-baseline", action="store_true", help=f"record current errors in {CONFIG_DIR}/{BASELINE_NAME}")
    ap.add_argument("--backup-days", type=int)
    ap.add_argument("--allow", help="file of glob patterns (relative to root) to skip")
    ap.add_argument("--skill", action="store_true", help="root is a Claude skill or plugin folder")
    ap.add_argument("--names-from", action="append", default=[],
                    help="with --skill: folder of other skills/plugins whose names must not appear")
    ap.add_argument("--version", action="version", version=f"sefx-layout {VERSION}")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    a = parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    root = Path(a.root).resolve()
    if not root.is_dir():
        print(f"error: {root} is not a folder", file=sys.stderr)
        return 2
    if a.skill:
        rep = skill_check.run(root, [Path(x).resolve() for x in a.names_from])
        print_report(rep)
        return 1 if a.mode == "fail" and rep.errors else 0
    try:
        cfg = build_config(root, a)
    except ConfigError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    rep = run_checks(cfg)
    if a.write_baseline:
        p = write_baseline(rep, root)
        print(f"wrote {len(rep.errors)} errors to {rel(root, p)}")
        return 0
    hidden = drop_baselined(rep, root) if a.new_only else 0
    print_report(rep, hidden)
    return 1 if a.mode == "fail" and rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
