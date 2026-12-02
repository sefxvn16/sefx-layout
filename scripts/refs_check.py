"""Reference checks: paths escaping the source folder, broken links and
@imports, orphan design docs, the open-items ledger and unsettled markers."""

from __future__ import annotations

import os
import re
from pathlib import Path

from common import (BACKUP_DIR, CODE_EXT, CONFIG_EXT, DOC_EXT, SANDBOX_DIR, TEST_DIRS,
                    VENDOR_DIRS, Config, Report, is_allowed, is_comment, is_link,
                    is_under, read_text, rel, walk)

ROOT_STARTS = ("AGENTS.md", "CLAUDE.md", "PROJECT_MAP.md", "README.md")
LEDGER_NAME = "open"
LEDGER_MAX_ITEMS = 20

RE_MD_LINK = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
RE_CODE_PATH = re.compile(r"`([^`\s]+\.md)`")
RE_IMPORT = re.compile(r"(?<![\w@`/\\])@((?:[^\s`'\"()<>\\]|\\ )+)")
RE_FENCE = re.compile(r"```.*?```", re.S)
RE_SPAN = re.compile(r"`[^`\n]*`")
RE_ABS_PATH = re.compile(r"(?<![A-Za-z0-9])([A-Za-z]:[\\/][^\s\"'<>`)]*|/(?:Users|home)/[^\s\"'<>`)]+)")
RE_PARENT_TOKEN = re.compile(r"[^\s\"'<>`()=,;]*\.\.[\\/][^\s\"'<>`()=,;]*")
PLACEHOLDER = set("{}<>$*~")
RE_LEDGER_ITEM = re.compile(r"^#{2,4}\s+O-\d+\b", re.M)
RE_UNSETTLED = re.compile(r"[Cc]hưa chốt|\bTBD\b|\bTODO\b|\[giả định\]")


def is_placeholder(token: str) -> bool:
    return any(c in PLACEHOLDER for c in token) or "..." in token.replace("../", "").replace("..\\", "")


def check_source(cfg: Config, rep: Report) -> None:
    for src in cfg.srcs:
        for dirpath, dirnames, filenames in os.walk(src):
            d = Path(dirpath)
            for n in list(dirnames):
                q = d / n
                if is_link(q):
                    rep.error("link", rel(cfg.root, q), "symlink or junction inside source folder")
                    dirnames.remove(n)
                elif n in {BACKUP_DIR, SANDBOX_DIR}:
                    rep.error("src", rel(cfg.root, q), "backup or temp folder inside source folder")
                    dirnames.remove(n)
                elif n in cfg.skip_dirs or n in VENDOR_DIRS or is_allowed(cfg, q):
                    dirnames.remove(n)
            in_test = bool(TEST_DIRS & set(Path(rel(src, d)).parts))
            for n in filenames:
                p = d / n
                if is_allowed(cfg, p):
                    continue
                if is_link(p):
                    rep.error("link", rel(cfg.root, p), "symlink inside source folder")
                elif p.suffix.lower() in CODE_EXT | DOC_EXT | CONFIG_EXT or n.startswith(".env"):
                    scan_refs(cfg.root, src, p, in_test, rep)


def scan_refs(root: Path, src: Path, p: Path, in_test: bool, rep: Report) -> None:
    text = read_text(p)
    if text is None:
        return
    r = rel(root, p)
    for i, line in enumerate(text.splitlines(), 1):
        if is_comment(line):
            continue
        if not in_test:
            for m in RE_ABS_PATH.finditer(line):
                if not is_placeholder(m.group(1)):
                    rep.error("outbound", f"{r}:{i}", f"absolute path {m.group(1)[:80]}")
        for m in RE_PARENT_TOKEN.finditer(line):
            token = m.group(0)
            if token.startswith("res://"):
                target = (src / token[len("res://"):].replace("\\", "/")).resolve()
            elif "://" in token or is_placeholder(token):
                continue
            else:
                target = (p.parent / token.replace("\\", "/")).resolve()
            if not is_under(target, src):
                rep.error("outbound", f"{r}:{i}", f"{token[:80]} resolves outside {rel(root, src)}")


def link_target(base: Path, target: str) -> Path | None:
    if "://" in target or target.startswith(("mailto:", "#")) or is_placeholder(target):
        return None
    target = target.split("#", 1)[0]
    return (base / target).resolve() if target else None


def strip_code(text: str) -> str:
    return RE_SPAN.sub("", RE_FENCE.sub("", text))


def imports(text: str) -> list[str]:
    """@path imports as Claude Code reads them: not inside code spans or fences."""
    text = strip_code(text)
    out = []
    for m in RE_IMPORT.finditer(text):
        t = m.group(1).replace("\\ ", " ").rstrip(".,;:")
        if "/" in t or "." in t:
            out.append(t)
    return out


def mention_target(root: Path, base: Path, target: str) -> Path | None:
    for b in (base, root):
        q = link_target(b, target)
        if q is not None and q.exists():
            return q
    return None


def check_links(cfg: Config, rep: Report) -> None:
    root = cfg.root
    starts = [root / n for n in ROOT_STARTS if (root / n).is_file()]
    doc_files = {p.resolve() for d in cfg.design for p in walk(cfg, d, {BACKUP_DIR, SANDBOX_DIR})
                 if p.suffix.lower() == ".md"}
    reached: set[Path] = set()
    queue = [p.resolve() for p in starts]
    while queue:
        p = queue.pop()
        if p in reached:
            continue
        reached.add(p)
        text = read_text(p) or ""
        plain = strip_code(text)
        targets = [link_target(p.parent, t) for t in RE_MD_LINK.findall(plain)]
        targets += [link_target(p.parent, t) for t in imports(text)]
        targets += [mention_target(root, p.parent, t) for t in RE_CODE_PATH.findall(text)]
        for q in targets:
            if q is None or not q.exists():
                continue
            if q.is_dir() and (q / "README.md").is_file():
                q = (q / "README.md").resolve()
            if q.is_file() and q.suffix.lower() == ".md" and q not in reached:
                queue.append(q)
    plan = root / "PLAN.md"
    for p in sorted(reached | ({plan.resolve()} if plan.is_file() else set())):
        text = read_text(p) or ""
        plain = strip_code(text)
        for raw in RE_MD_LINK.findall(plain):
            q = link_target(p.parent, raw)
            if q is not None and not q.exists():
                rep.error("link", rel(root, p), f"broken link {raw}")
        for raw in imports(text):
            q = link_target(p.parent, raw)
            if q is not None and not q.exists() and raw.endswith(".md"):
                rep.error("link", rel(root, p), f"broken @import {raw}")
    for p in sorted(doc_files - reached):
        rep.error("orphan", rel(root, p), "not reachable from AGENTS.md, CLAUDE.md, README.md or PROJECT_MAP.md")


def is_ledger(p: Path, base: Path) -> bool:
    r = p.resolve().relative_to(base.resolve()).parts
    return r == (LEDGER_NAME + ".md",) or (len(r) == 2 and r[0] == LEDGER_NAME and p.suffix.lower() == ".md")


def check_ledger(cfg: Config, rep: Report) -> None:
    for base in cfg.design:
        items = 0
        for p in walk(cfg, base, {BACKUP_DIR, SANDBOX_DIR}):
            if p.suffix.lower() != ".md" or p.name.lower() == "readme.md":
                continue
            text = read_text(p) or ""
            if is_ledger(p, base):
                items += len(RE_LEDGER_ITEM.findall(text))
                continue
            for i, line in enumerate(text.splitlines(), 1):
                m = RE_UNSETTLED.search(line)
                if m:
                    rep.warn("unsettled", f"{rel(cfg.root, p)}:{i}",
                             f"'{m.group(0)}' in a settled design file; move to {LEDGER_NAME}.md if not settled")
        if items > LEDGER_MAX_ITEMS:
            rep.warn("ledger", rel(cfg.root, base), f"{items} open items; limit {LEDGER_MAX_ITEMS}. Ask the user to settle or drop them")

