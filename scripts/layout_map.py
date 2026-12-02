"""Read the folder map from PROJECT_MAP.md (or the "## Sơ đồ" section of
AGENTS.md) and check the tree against it: every folder and every root file
must be declared; depth and crowding limits."""

from __future__ import annotations

import fnmatch
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from common import (BACKUP_DIR, JUNK_FILES, PROTOTYPES_DIR, ROOT_ALWAYS_OK, SANDBOX_DIR,
                    VENDOR_DIRS, Config, Report, is_allowed, keep_dir, read_text, rel)

DIR_MAX_FILES = 20
DIR_MAX_DEPTH = 4
MAP_SECTION_TITLES = ("sơ đồ", "map")
OPEN_MARKERS = ("(mở)", "(open)")

RE_FENCE = re.compile(r"```[^\n]*\n(.*?)```", re.S)
RE_INDENT = re.compile(r"[│|]\s{2,3}|\s{3,4}")
RE_TREE = re.compile(r"^(?P<pre>(?:[│|]\s{2,3}|\s{3,4})*)(?:├──|└──|\|--|`--)\s+(?P<name>[^\s#]+)(?P<rest>.*)$")
RE_BASE = re.compile(r"^(?P<name>[^\s│├└#|]\S*/)\s*(?:#.*)?$")
RE_TABLE_DIR = re.compile(r"`([^`\s]+/)`")
RE_PLACEHOLDER = re.compile(r"<[^>]*>")


@dataclass
class Entry:
    parts: tuple[str, ...]
    is_dir: bool
    open: bool = False


@dataclass
class MapSpec:
    source: str
    entries: list[Entry] = field(default_factory=list)

    def _match(self, parts: tuple[str, ...], pat: tuple[str, ...]) -> bool:
        return all(fnmatch.fnmatchcase(a, b) for a, b in zip(parts, pat))

    def dir_declared(self, parts: tuple[str, ...]) -> bool:
        for e in self.entries:
            if e.is_dir and len(parts) <= len(e.parts) and self._match(parts, e.parts):
                return True
            if len(parts) > len(e.parts) and self._match(parts, e.parts):
                if e.is_dir and e.open:
                    return True
        return False

    def dir_open(self, parts: tuple[str, ...]) -> bool:
        return any(e.is_dir and e.open and len(parts) >= len(e.parts) and self._match(parts, e.parts)
                   for e in self.entries)

    def file_declared(self, parts: tuple[str, ...]) -> bool:
        return any(not e.is_dir and len(parts) == len(e.parts) and self._match(parts, e.parts)
                   for e in self.entries)


def map_text(root: Path) -> tuple[str, str] | None:
    pm = root / "PROJECT_MAP.md"
    if pm.is_file():
        return "PROJECT_MAP.md", read_text(pm) or ""
    text = read_text(root / "AGENTS.md")
    if not text:
        return None
    out, on = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            on = line[3:].strip().lower().startswith(MAP_SECTION_TITLES)
            continue
        if on:
            out.append(line)
    return ("AGENTS.md", "\n".join(out)) if out else None


def clean(name: str) -> tuple[str, ...]:
    name = RE_PLACEHOLDER.sub("*", name.strip().strip("/"))
    return tuple(x for x in name.split("/") if x)


def parse_map(text: str, source: str) -> MapSpec:
    spec = MapSpec(source)
    first = True
    for block in RE_FENCE.findall(text):
        lines = [ln for ln in block.splitlines() if ln.strip()]
        if not any(RE_TREE.match(ln) for ln in lines):
            continue
        base: tuple[str, ...] = ()
        m = RE_BASE.match(lines[0]) if lines else None
        if m and not first:
            base = clean(m.group("name"))
            spec.entries.append(Entry(base, True))
        first = False
        stack: list[tuple[str, ...]] = []
        for ln in lines:
            t = RE_TREE.match(ln)
            if not t:
                continue
            depth = len(RE_INDENT.findall(t.group("pre")))
            raw = t.group("name")
            parts = clean(raw)
            if not parts:
                continue
            stack = stack[:depth]
            parent = tuple(x for s in stack for x in s)
            full = base + parent + parts
            is_open = any(mk in t.group("rest").lower() for mk in OPEN_MARKERS)
            spec.entries.append(Entry(full, raw.endswith("/"), is_open))
            stack.append(parts)
    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            for raw in RE_TABLE_DIR.findall(line):
                parts = clean(raw)
                if parts and "://" not in raw:
                    spec.entries.append(Entry(parts, True, any(mk in line.lower() for mk in OPEN_MARKERS)))
    return spec


def load_map(root: Path) -> MapSpec | None:
    found = map_text(root)
    return parse_map(found[1], found[0]) if found else None


def free_area(cfg: Config, parts: tuple[str, ...]) -> bool:
    """Areas whose inside is not checked against the map."""
    if not parts:
        return False
    if parts[0] in ROOT_ALWAYS_OK:
        return True
    if parts[0] == PROTOTYPES_DIR and len(parts) >= 3:
        return True
    return any(x in VENDOR_DIRS for x in parts[:-1])


def check_new_file(cfg: Config, spec: MapSpec, parts: tuple[str, ...]) -> str | None:
    """Reason a new file at this path breaks the map, or None when allowed."""
    if not parts or free_area(cfg, parts) or is_allowed(cfg, cfg.root.joinpath(*parts)):
        return None
    if len(parts) == 1:
        if parts[0] in ROOT_ALWAYS_OK or parts[0] in JUNK_FILES or spec.file_declared(parts):
            return None
        return f"root file '{parts[0]}' is not declared in {spec.source}"
    for i in range(1, len(parts)):
        anc = parts[:i]
        if anc[-1] in cfg.skip_dirs or free_area(cfg, anc + ("x",)):
            return None
        if spec.dir_open(anc):
            return None
        if not spec.dir_declared(anc):
            return f"folder '{'/'.join(anc)}/' is not declared in {spec.source}"
    return None


def check_map(cfg: Config, rep: Report) -> MapSpec | None:
    spec = load_map(cfg.root)
    if spec is None or not spec.entries:
        rep.warn("map", "PROJECT_MAP.md", "no folder map found (PROJECT_MAP.md, or '## Sơ đồ' in AGENTS.md)")
        return None
    root = cfg.root
    if any(len(e.parts) == 1 and "*" in e.parts[0] for e in spec.entries):
        rep.warn("map", spec.source, "a root entry is still a placeholder (<...>); it matches any name, replace it")
    for entry in sorted(root.iterdir()):
        n = entry.name
        if n in ROOT_ALWAYS_OK or n in JUNK_FILES or is_allowed(cfg, entry):
            continue
        if entry.is_dir():
            if n not in cfg.skip_dirs and not spec.dir_declared((n,)):
                rep.error("map", n + "/", f"root folder not declared in {spec.source}")
        elif not spec.file_declared((n,)):
            rep.error("map", n, f"root file not declared in {spec.source}")
    for dirpath, dirnames, _ in os.walk(root):
        d = Path(dirpath)
        keep = []
        for n in dirnames:
            q = d / n
            parts = tuple(rel(root, q).split("/"))
            if not keep_dir(cfg, d, n, {BACKUP_DIR, SANDBOX_DIR}) or free_area(cfg, parts):
                continue
            if len(parts) > 1 and not spec.dir_declared(parts):
                rep.error("map", rel(root, q) + "/", f"folder not declared in {spec.source}")
                continue
            if spec.dir_open(parts) or n in VENDOR_DIRS:
                continue
            keep.append(n)
        dirnames[:] = keep
    return spec


def check_shape(cfg: Config, rep: Report) -> None:
    root = cfg.root
    src_parts = [tuple(rel(root, s).split("/")) for s in cfg.srcs]
    for dirpath, dirnames, filenames in os.walk(root):
        d = Path(dirpath)
        parts = tuple(rel(root, d).split("/")) if d != root else ()
        dirnames[:] = [n for n in dirnames
                       if keep_dir(cfg, d, n, VENDOR_DIRS | {BACKUP_DIR, SANDBOX_DIR})
                       and not free_area(cfg, parts + (n, "x"))]
        in_src = any(parts[:len(s)] == s for s in src_parts)
        if not in_src and len(parts) > DIR_MAX_DEPTH:
            rep.warn("depth", rel(root, d), f"{len(parts)} levels deep outside the source folder; limit {DIR_MAX_DEPTH}")
            dirnames[:] = []
        if not any(x.lower() in cfg.crowd_exempt for x in parts):
            files = [n for n in filenames if not n.endswith((".import", ".uid", ".meta")) and n not in JUNK_FILES]
            if len(files) > DIR_MAX_FILES:
                rep.warn("crowded", rel(root, d) or ".", f"{len(files)} files; limit {DIR_MAX_FILES}")
