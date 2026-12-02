"""Locale checks: key parity across language files, and display strings left in
code (non-ASCII letters in quotes, plus per-profile English UI patterns).
Read-only, standard library only."""

from __future__ import annotations

import os
import re
from pathlib import Path

import profiles
from common import (BACKUP_DIR, CODE_EXT, SANDBOX_DIR, TEST_DIRS, VENDOR_DIRS, Config, Report,
                    is_allowed, is_comment, rel)
from locale_formats import LOCALE_DIRS, LocaleSet, find_in_dir

RE_KEY = re.compile(r"^[A-Za-z0-9_.\-/\x04]+$")
NON_ASCII_LETTER = r"(?:(?![\x00-\x7f])[^\W\d_])"
RE_NON_ASCII_STRING = re.compile(
    r"\"[^\"\n]*" + NON_ASCII_LETTER + r"[^\"\n]*\"|'[^'\n]*" + NON_ASCII_LETTER + r"[^'\n]*'")
UI_EXT = {".tscn", ".tres"}


def find_sets(cfg: Config, src: Path) -> list[LocaleSet]:
    sets: list[LocaleSet] = []
    skip = cfg.skip_dirs | VENDOR_DIRS | {BACKUP_DIR, SANDBOX_DIR}
    for dirpath, dirnames, _ in os.walk(src):
        d = Path(dirpath)
        dirnames[:] = [n for n in dirnames if n not in skip and not is_allowed(cfg, d / n)]
        if is_allowed(cfg, d):
            continue
        for ls in find_in_dir(d, cfg.base_lang):
            ls.files = {k: v for k, v in ls.files.items() if not is_allowed(cfg, v)}
            ls.loaded = {k: v for k, v in ls.loaded.items() if k in ls.files}
            if len(ls.files) >= 2:
                sets.append(ls)
    return sets


def check_set(cfg: Config, ls: LocaleSet, rep: Report) -> None:
    def r(lang: str) -> str:
        return rel(cfg.root, ls.files[lang])

    for lang, err in ls.errors.items():
        if lang in ls.files:
            rep.error("locale", r(lang), err)
    base = ls.base
    if base not in ls.files:
        fallback = sorted(ls.files)[0]
        rep.warn("locale", rel(cfg.root, ls.where), f"base language '{base}' not found; using '{fallback}'")
        base = fallback
    ref = ls.loaded.get(base)
    if ref is None:
        return
    for k, v in ref.items():
        if ls.fmt not in ("po", "strings") and not RE_KEY.match(k):
            rep.warn("locale", r(base), f"key is not ASCII English: {k[:60]}")
        if ls.check_base_values and v in ("", None):
            rep.warn("locale", r(base), f"empty value for {k[:60]}")
    for lang, keys in sorted(ls.loaded.items()):
        if lang == base or keys is None:
            continue
        missing = sorted(set(ref) - set(keys))
        extra = sorted(set(keys) - set(ref))
        empty = sorted(k for k, v in keys.items() if v in ("", None))
        where = r(lang) if ls.fmt != "csv" else f"{r(lang)} [{lang}]"
        if extra:
            rep.error("locale", where, f"{len(extra)} keys not in '{base}': {', '.join(x[:40] for x in extra[:5])}")
        if missing:
            rep.warn("locale", where, f"{len(missing)} keys missing (fall back to '{base}'): {', '.join(x[:40] for x in missing[:5])}")
        if empty:
            rep.warn("locale", where, f"{len(empty)} untranslated (empty) values: {', '.join(x[:40] for x in empty[:5])}")


def code_files(cfg: Config, src: Path):
    skip = cfg.skip_dirs | VENDOR_DIRS | {BACKUP_DIR, SANDBOX_DIR}
    for dirpath, dirnames, filenames in os.walk(src):
        d = Path(dirpath)
        dirnames[:] = [n for n in dirnames if n not in skip and n.lower() not in LOCALE_DIRS | TEST_DIRS
                       and not is_allowed(cfg, d / n)]
        for n in filenames:
            p = d / n
            if p.suffix.lower() in CODE_EXT | UI_EXT and not is_allowed(cfg, p):
                yield p


def check_code_strings(cfg: Config, src_profile: str, src: Path, rep: Report) -> None:
    patterns = profiles.UI_PATTERNS.get(src_profile, [])
    for p in code_files(cfg, src):
        try:
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        ext = p.suffix.lower()
        non_ascii, english = [], []
        for i, line in enumerate(lines, 1):
            if is_comment(line):
                continue
            if ext in CODE_EXT and RE_NON_ASCII_STRING.search(line):
                non_ascii.append(i)
            elif any(ext in exts and rx.search(line) for exts, rx in patterns):
                english.append(i)
        if non_ascii:
            rep.warn("locale", f"{rel(cfg.root, p)}:{non_ascii[0]}",
                     f"{len(non_ascii)} lines with non-ASCII text in quotes; move display strings to locale files")
        if english:
            rep.warn("locale-ui", f"{rel(cfg.root, p)}:{english[0]}",
                     f"{len(english)} lines look like display text written in code (heuristic); use a locale key")


def run(cfg: Config, rep: Report) -> None:
    for src in cfg.sources:
        sets = find_sets(cfg, src.path)
        for ls in sets:
            check_set(cfg, ls, rep)
        if sets:
            check_code_strings(cfg, src.profile, src.path, rep)
