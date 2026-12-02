"""Find and read language files: JSON (one file or one folder per language),
Flutter ARB, Godot CSV, gettext PO, Android strings.xml and Apple .strings.
Each finder returns LocaleSet objects; values are flattened to key -> text."""

from __future__ import annotations

import csv
import io
import json
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

LOCALE_DIRS = {"locale", "locales", "i18n", "lang", "l10n", "translations"}
RE_LANG = re.compile(r"^[a-z]{2,3}(?:[-_][A-Za-z0-9]{2,8})*$")
RE_ARB = re.compile(r"^(?P<prefix>.+)_(?P<lang>[a-z]{2,3}(?:_[A-Za-z0-9]{2,8})*)\.arb$")
RE_STRINGS = re.compile(r'^\s*"((?:[^"\\]|\\.)*)"\s*=\s*"((?:[^"\\]|\\.)*)"\s*;', re.M)
RE_PO_STR = re.compile(r'"((?:[^"\\]|\\.)*)"')
DEFAULT = "default"


class LocaleError(Exception):
    pass


@dataclass
class LocaleSet:
    where: Path
    fmt: str
    base: str
    files: dict[str, Path] = field(default_factory=dict)
    loaded: dict[str, dict[str, object] | None] = field(default_factory=dict)
    check_base_values: bool = True
    errors: dict[str, str] = field(default_factory=dict)


def flatten(obj: object, prefix: str = "") -> dict[str, object]:
    if not isinstance(obj, dict):
        return {prefix: obj}
    out: dict[str, object] = {}
    for k, v in obj.items():
        out.update(flatten(v, f"{prefix}.{k}" if prefix else str(k)))
    return out


def read_json(p: Path) -> dict[str, object]:
    try:
        return flatten(json.loads(p.read_text(encoding="utf-8"), strict=False))
    except (OSError, ValueError) as e:
        raise LocaleError(f"cannot read JSON: {e}") from e


def read_json_lang(p: Path) -> dict[str, object]:
    if p.is_file():
        return read_json(p)
    keys: dict[str, object] = {}
    for f in sorted(p.glob("*.json")):
        keys.update({f"{f.stem}/{k}": v for k, v in read_json(f).items()})
    return keys


def read_arb(p: Path) -> dict[str, object]:
    return {k: v for k, v in read_json(p).items() if not k.split(".")[0].startswith("@")}


def read_po(p: Path) -> dict[str, object]:
    try:
        text = p.read_text(encoding="utf-8")
    except OSError as e:
        raise LocaleError(f"cannot read PO: {e}") from e
    out: dict[str, object] = {}
    entry: dict[str, str] = {}
    cur = ""

    def flush() -> None:
        if entry.get("msgid"):
            key = (entry.get("msgctxt", "") + "\x04" if "msgctxt" in entry else "") + entry["msgid"]
            vals = [v for k, v in entry.items() if k.startswith("msgstr")]
            out[key] = "" if not vals or not all(vals) else vals[0]
        entry.clear()

    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            if not s and entry:
                flush()
            continue
        if s.startswith('"'):
            if cur:
                entry[cur] = entry.get(cur, "") + "".join(RE_PO_STR.findall(s))
            continue
        word = s.split(" ", 1)[0]
        if word == "msgctxt" or (word == "msgid" and "msgid" in entry and any(k.startswith("msgstr") for k in entry)):
            flush()
        cur = word
        entry[cur] = "".join(RE_PO_STR.findall(s[len(word):]))
    flush()
    return out


def read_android(p: Path) -> dict[str, object]:
    try:
        tree = ET.parse(p)
    except (OSError, ET.ParseError) as e:
        raise LocaleError(f"cannot read XML: {e}") from e
    out: dict[str, object] = {}
    for el in tree.getroot():
        name = el.get("name")
        if not name or el.get("translatable") == "false":
            continue
        if el.tag == "string":
            out[name] = "".join(el.itertext())
        elif el.tag in ("plurals", "string-array"):
            items = ["".join(i.itertext()) for i in el]
            out[name] = "" if not items or not all(items) else items[0]
    return out


def read_strings(p: Path) -> dict[str, object]:
    raw = p.read_bytes()
    text = raw.decode("utf-16") if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else raw.decode("utf-8", "replace")
    return {k: v for k, v in RE_STRINGS.findall(text)}


def read_csv_set(p: Path) -> tuple[list[str], dict[str, dict[str, object]]] | None:
    try:
        rows = list(csv.reader(io.StringIO(p.read_text(encoding="utf-8-sig"))))
    except (OSError, csv.Error, UnicodeDecodeError):
        return None
    if not rows or len(rows[0]) < 3 or rows[0][0].strip().lower() not in ("keys", "key", "id"):
        return None
    langs = [c.strip() for c in rows[0][1:]]
    if not all(RE_LANG.match(x) for x in langs):
        return None
    data: dict[str, dict[str, object]] = {x: {} for x in langs}
    for row in rows[1:]:
        if not row or not row[0].strip():
            continue
        for i, lang in enumerate(langs, 1):
            data[lang][row[0]] = row[i] if i < len(row) else ""
    return langs, data


def load(ls: LocaleSet, reader) -> None:
    for lang, p in sorted(ls.files.items()):
        try:
            ls.loaded[lang] = reader(p)
        except LocaleError as e:
            ls.loaded[lang] = None
            ls.errors[lang] = str(e)


def find_in_dir(d: Path, base: str) -> list[LocaleSet]:
    """Sets inside one folder of the walk."""
    out: list[LocaleSet] = []
    if d.name.lower() in LOCALE_DIRS:
        js = LocaleSet(d, "json", base)
        po = LocaleSet(d, "po", base)
        for q in sorted(d.iterdir()):
            if q.is_file() and q.suffix.lower() == ".json" and RE_LANG.match(q.stem):
                js.files[q.stem] = q
            elif q.is_dir() and RE_LANG.match(q.name) and any(q.glob("*.json")):
                js.files[q.name] = q
            elif q.is_file() and q.suffix.lower() == ".po" and RE_LANG.match(q.stem):
                po.files[q.stem] = q
            elif q.is_dir() and RE_LANG.match(q.name) and any((q / "LC_MESSAGES").glob("*.po")):
                po.files[q.name] = sorted((q / "LC_MESSAGES").glob("*.po"))[0]
            elif q.is_file() and q.suffix.lower() == ".pot":
                po.files["(template)"] = q
                po.base = "(template)"
                po.check_base_values = False
        if len(js.files) >= 2:
            load(js, read_json_lang)
            out.append(js)
        if len(po.files) >= 2:
            load(po, read_po)
            out.append(po)
    arbs: dict[str, LocaleSet] = {}
    for q in d.glob("*.arb"):
        m = RE_ARB.match(q.name)
        if m:
            arbs.setdefault(m["prefix"], LocaleSet(d, "arb", base)).files[m["lang"]] = q
    for ls in arbs.values():
        if len(ls.files) >= 2:
            load(ls, read_arb)
            out.append(ls)
    for q in d.glob("*.csv"):
        got = read_csv_set(q)
        if got and len(got[0]) >= 2:
            ls = LocaleSet(q, "csv", base, {x: q for x in got[0]}, dict(got[1]))
            out.append(ls)
    if d.name == "res" and (d / "values" / "strings.xml").is_file():
        ls = LocaleSet(d, "android", DEFAULT, {DEFAULT: d / "values" / "strings.xml"})
        for q in d.glob("values-*/strings.xml"):
            code = q.parent.name[len("values-"):].replace("-r", "-").replace("b+", "").replace("+", "-")
            if RE_LANG.match(code):
                ls.files[code] = q
        if len(ls.files) >= 2:
            load(ls, read_android)
            out.append(ls)
    lprojs = [q for q in d.glob("*.lproj") if q.is_dir()]
    if len(lprojs) >= 2:
        names = {f.name for q in lprojs for f in q.glob("*.strings")}
        for fname in sorted(names):
            ls = LocaleSet(d / fname, "strings", base)
            for q in lprojs:
                if (q / fname).is_file():
                    ls.files[q.stem] = q / fname
            if base not in ls.files and "Base" in ls.files:
                ls.base = "Base"
            if len(ls.files) >= 2:
                load(ls, read_strings)
                out.append(ls)
    return out
