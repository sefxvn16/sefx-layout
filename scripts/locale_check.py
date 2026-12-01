"""Locale checks for check_layout.py: key parity across language files, and
display strings left in code. Read-only, standard library only."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

LOCALE_DIRS = {"locale", "locales", "i18n", "lang"}
TEST_DIRS = {"tests", "test", "fixtures", "__tests__", "spec"}
RE_LANG = re.compile(r"^[a-z]{2,3}(?:[-_][A-Za-z0-9]{2,8})*$")
RE_KEY = re.compile(r"^[A-Za-z0-9_.\-/]+$")
RE_NON_ASCII_STRING = re.compile(r"\"[^\"\n]*[^\x00-\x7f][^\"\n]*\"|'[^'\n]*[^\x00-\x7f][^'\n]*'")


def flatten(obj: object, prefix: str = "") -> dict[str, object]:
    if not isinstance(obj, dict):
        return {prefix: obj}
    out: dict[str, object] = {}
    for k, v in obj.items():
        out.update(flatten(v, f"{prefix}.{k}" if prefix else str(k)))
    return out


def load_json(p: Path, rep, rel) -> dict[str, object] | None:
    try:
        return flatten(json.loads(p.read_text(encoding="utf-8"), strict=False))
    except (OSError, ValueError) as e:
        rep.error("locale", rel(p), f"cannot read JSON: {e}")
        return None


def load_lang(p: Path, rep, rel) -> dict[str, object] | None:
    if p.is_file():
        return load_json(p, rep, rel)
    keys: dict[str, object] = {}
    for f in sorted(p.glob("*.json")):
        data = load_json(f, rep, rel)
        if data is None:
            return None
        keys.update({f"{f.stem}/{k}": v for k, v in data.items()})
    return keys


def find_sets(srcs: list[Path], skip: set[str]) -> list[tuple[Path, dict[str, Path]]]:
    sets = []
    for src in srcs:
        for dirpath, dirnames, _ in os.walk(src):
            d = Path(dirpath)
            dirnames[:] = [n for n in dirnames if n not in skip]
            if d.name.lower() not in LOCALE_DIRS:
                continue
            langs: dict[str, Path] = {}
            for q in d.iterdir():
                if q.is_file() and q.suffix.lower() == ".json" and RE_LANG.match(q.stem):
                    langs[q.stem] = q
                elif q.is_dir() and RE_LANG.match(q.name) and any(q.glob("*.json")):
                    langs[q.name] = q
            if len(langs) >= 2:
                sets.append((d, langs))
    return sets


def check_set(d: Path, langs: dict[str, Path], base: str, rep, rel) -> None:
    if base not in langs:
        rep.warn("locale", rel(d), f"base language '{base}' not found; using '{sorted(langs)[0]}'")
        base = sorted(langs)[0]
    loaded = {lang: load_lang(p, rep, rel) for lang, p in sorted(langs.items())}
    ref = loaded[base]
    if ref is None:
        return
    for k, v in ref.items():
        if not RE_KEY.match(k):
            rep.warn("locale", rel(langs[base]), f"key is not ASCII English: {k[:60]}")
        if v in ("", None):
            rep.warn("locale", rel(langs[base]), f"empty value for {k}")
    for lang, keys in loaded.items():
        if lang == base or keys is None:
            continue
        missing = sorted(set(ref) - set(keys))
        extra = sorted(set(keys) - set(ref))
        empty = sorted(k for k, v in keys.items() if v in ("", None))
        r = rel(langs[lang])
        if extra:
            rep.error("locale", r, f"{len(extra)} keys not in '{base}': {', '.join(extra[:5])}")
        if missing:
            rep.warn("locale", r, f"{len(missing)} keys missing (fall back to '{base}'): {', '.join(missing[:5])}")
        if empty:
            rep.warn("locale", r, f"{len(empty)} empty values: {', '.join(empty[:5])}")


def check_code_strings(srcs: list[Path], code_ext: set[str], skip: set[str], rep, rel) -> None:
    for src in srcs:
        for dirpath, dirnames, filenames in os.walk(src):
            dirnames[:] = [n for n in dirnames
                           if n not in skip and n.lower() not in LOCALE_DIRS | TEST_DIRS]
            for n in filenames:
                p = Path(dirpath) / n
                if p.suffix.lower() not in code_ext:
                    continue
                try:
                    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
                except OSError:
                    continue
                hits = [i for i, line in enumerate(lines, 1) if RE_NON_ASCII_STRING.search(line)]
                if hits:
                    rep.warn("locale", f"{rel(p)}:{hits[0]}",
                             f"{len(hits)} lines with non-ASCII text in quotes; move display strings to locale files")


def run(srcs: list[Path], base: str, code_ext: set[str], skip: set[str], rep, rel) -> None:
    sets = find_sets(srcs, skip)
    for d, langs in sets:
        check_set(d, langs, base, rep, rel)
    if sets:
        check_code_strings(srcs, code_ext, skip, rep, rel)
