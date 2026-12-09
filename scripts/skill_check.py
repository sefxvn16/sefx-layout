"""Checks for a Claude skill or plugin folder (check_layout.py --skill).
Thresholds and sources: references/skill-plugin.md. Standard library only."""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

from common import CODE_EXT, Report, read_text, rel
from files_check import CODE_MAX_LINES, CODE_WARN_LINES, is_generated

NAME_RE = re.compile(r"^[a-z0-9-]{1,64}$")
DESC_MAX = 1024
SKILL_MAX_LINES = 500
EARLY_CHARS = 12_500  # ~5,000 tokens at 2.5 chars/token: an estimate, not measured
TOC_LINES = 100
JUNK_DIRS = {"_backup", ".sandbox", "__pycache__"}
SKIP = {".git", "node_modules", "dist"}
TEXT_EXT = {".md", ".json", ".py", ".mjs", ".js", ".cjs", ".ts", ".ps1", ".sh"}
MD_LINK = re.compile(r"\]\(([^)#\s]+\.md)(?:#[^)]*)?\)")
MD_PATH = re.compile(r"[\w./-]+\.md")
TOC_HEAD = re.compile(r"^#*\s*(mục lục|contents|table of contents)|^mục lục\s*:", re.I)
PRIVATE_PATH = re.compile(r"\b[A-Za-z]:[\\/](?:Users[\\/](?![.<])[\w-][\w.-]*|My Drive)"
                          r"|/(?:Users|home)/(?![.<])[\w-][\w.-]*/")
PLUGIN_ROOT_REF = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s\"']+)")
SOURCES_NAME = "sources.md"
_FILE_EXT = r"\.(?:md|py|mjs|js|ts|json|ya?ml|txt|gd|cs)\b"
# links to a file, not plain names; a URL needs a path after the host (https://agents.md is a site)
FILE_REF = re.compile(rf"\]\((?!https?://[^/)\s]+\))[^)\s]+{_FILE_EXT}[^)]*\)|https?://[^/\s)]+/\S*{_FILE_EXT}")
HARD_RULES = re.compile(r"^(#{1,6})\s*(?:quy tắc cứng|hard rules)\b", re.I | re.M)


def git_ignored(root: Path, path: str) -> bool:
    """True when git ignores path; works when root is inside a repository."""
    try:
        out = subprocess.run(["git", "-C", str(root), "check-ignore", "-q", path], capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return False
    return out.returncode == 0


def files(root: Path):
    for p in sorted(root.rglob("*")):
        if not any(part in SKIP for part in p.relative_to(root).parts):
            yield p


def frontmatter(text: str) -> dict[str, str]:
    """name/description from YAML frontmatter: plain, quoted or block scalar."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    out: dict[str, str] = {}
    key = None
    for ln in lines[1:]:
        if ln.strip() == "---":
            break
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", ln)
        if m and not ln.startswith((" ", "\t")):
            key, val = m.group(1), m.group(2).strip()
            if val in (">", ">-", "|", "|-", ">+", "|+"):
                val = ""
            elif len(val) >= 2 and val[0] == val[-1] and val[0] in "'\"":
                val = val[1:-1].replace("''", "'") if val[0] == "'" else val[1:-1]
            out[key] = val
        elif key and ln.strip():
            out[key] = (out[key] + " " + ln.strip()).strip()
    return out


def has_toc(text: str) -> bool:
    head = text.splitlines()[:30]
    return any(TOC_HEAD.search(ln.strip()) for ln in head) or sum("](#" in ln for ln in head) >= 3


def hard_rules_end(text: str) -> int | None:
    """Char offset where the hard-rules section ends (next heading of the same or a higher level)."""
    m = HARD_RULES.search(text)
    if not m:
        return None
    level = len(m.group(1))
    nxt = re.compile(rf"^#{{1,{level}}}\s", re.M).search(text, m.end())
    return nxt.start() if nxt else len(text)


def collect_names(base: Path) -> set[str]:
    """Skill names (SKILL.md frontmatter) and plugin/marketplace names under base."""
    names: set[str] = set()
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [n for n in dirnames if n not in SKIP | JUNK_DIRS]
        d = Path(dirpath)
        if "SKILL.md" in filenames:
            n = frontmatter(read_text(d / "SKILL.md") or "").get("name", "")
            if n:
                names.add(n)
        if d.name == ".claude-plugin":
            for f in ("plugin.json", "marketplace.json"):
                if f in filenames:
                    try:
                        data = json.loads((d / f).read_text(encoding="utf-8"))
                    except (OSError, ValueError):
                        continue
                    names.update(x for x in [data.get("name")] + [p.get("name") for p in data.get("plugins", [])
                                 if isinstance(p, dict)] if isinstance(x, str) and x)
    return names


def own_names(root: Path) -> set[str]:
    """Names of this skill/plugin: its skills, agents, commands and the marketplace in its parent folder."""
    names = collect_names(root)
    if (root.parent / ".claude-plugin").is_dir():
        names |= collect_names(root.parent / ".claude-plugin")
    for sub in ("agents", "commands"):
        for p in (root / sub).glob("*.md"):
            names |= {p.stem, frontmatter(read_text(p) or "").get("name", "")} - {""}
    return names


def name_pattern(name: str) -> re.Pattern:
    """Hyphenated names match as words; one-word names only as skill name, plugin name,
    name@x, x@name or name:x, so common words and commands (human, init, `start`) are not flagged."""
    n = re.escape(name)
    if "-" in name:
        return re.compile(rf"(?<![\w-]){n}(?![\w-])")
    return re.compile(rf"\b(?:skill|plugin)\s+`?{n}\b|(?<![\w-]){n}[@:][\w-]|[\w-]@{n}(?![\w-])", re.I)


def check_xref(root: Path, others: set[str], rep: Report) -> None:
    """Other names may appear only in the sources file, and there by name, not as a path to a file."""
    pats = {n: name_pattern(n) for n in sorted(others)}
    for p in files(root):
        if (p.is_dir() or p.suffix not in TEXT_EXT
                or any(x in JUNK_DIRS for x in p.relative_to(root).parts)):
            continue
        if p.name.lower() == SOURCES_NAME:
            for i, ln in enumerate((read_text(p) or "").splitlines(), 1):
                m = FILE_REF.search(ln)
                if m:
                    rep.warn("skill-source", f"{rel(root, p)}:{i}", f"cite the source by name, not a file: {m.group(0)}")
            continue
        for i, ln in enumerate((read_text(p) or "").splitlines(), 1):
            hit = [n for n, pat in pats.items() if pat.search(ln)]
            if hit:
                rep.warn("skill-xref", f"{rel(root, p)}:{i}", f"names another skill/plugin: {', '.join(hit)}")


def check_skill(root: Path, sk: Path, rep: Report) -> None:
    r = rel(root, sk)
    text = read_text(sk) or ""
    fm = frontmatter(text)
    name, desc = fm.get("name", ""), fm.get("description", "")
    if name and not NAME_RE.match(name):
        rep.error("skill-name", r, f"name '{name}': at most 64 chars, lowercase letters, digits, hyphens")
    if not desc:
        rep.error("skill-desc", r, "frontmatter has no description")
    elif len(desc) > DESC_MAX:
        rep.error("skill-desc", r, f"description {len(desc)} chars > {DESC_MAX}")
    n_lines, n_chars = len(text.splitlines()), len(text)
    if n_lines > SKILL_MAX_LINES:
        rep.error("skill-size", r, f"{n_lines} lines > {SKILL_MAX_LINES}")
    end = hard_rules_end(text)
    if end is not None and end > EARLY_CHARS:
        rep.warn("skill-early", r, f"hard-rules section ends at char {end} > {EARLY_CHARS} (estimate of what "
                 "survives compaction): move it up or shorten it")
    elif end is None and n_chars > EARLY_CHARS:
        rep.warn("skill-early", r, f"{n_chars} chars and no '## Quy tắc cứng' / '## Hard rules' section: put the "
                 f"hard rules in one such section ending before char {EARLY_CHARS}")
    d = sk.parent
    for p in d.glob("SKILL*.md"):
        if p.name != "SKILL.md":
            rep.warn("skill-dup", rel(root, p), "translation inside the skill folder; move it outside")
    named = {(d / m).resolve() for m in MD_PATH.findall(text)}
    for p in sorted((d / "references").rglob("*.md")):
        if any(part in SKIP | JUNK_DIRS for part in p.relative_to(d).parts) or p.name.lower() == SOURCES_NAME:
            continue
        t = read_text(p) or ""
        if len(t.splitlines()) > TOC_LINES and not has_toc(t):
            rep.warn("skill-toc", rel(root, p), f"{len(t.splitlines())} lines, no table of contents at the top")
        for m in sorted(set(MD_LINK.findall(t))):
            q = (p.parent / m).resolve()
            if q.is_file() and q != sk.resolve() and q not in named:
                rep.warn("skill-depth", rel(root, p), f"links to {m}, which SKILL.md does not name")


def check_json(root: Path, p: Path, rep: Report) -> dict | list | None:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        rep.error("skill-json", rel(root, p), f"invalid JSON: {e}")
        return None


def check_plugin(root: Path, rep: Report) -> None:
    for p in (root / ".claude-plugin" / "plugin.json", root / ".claude-plugin" / "marketplace.json"):
        if p.is_file():
            check_json(root, p, rep)
    hooks = root / "hooks" / "hooks.json"
    if hooks.is_file() and check_json(root, hooks, rep) is not None:
        for target in PLUGIN_ROOT_REF.findall(read_text(hooks) or ""):
            if not (root / target).exists():
                rep.error("skill-hook", rel(root, hooks), f"${{CLAUDE_PLUGIN_ROOT}}/{target} not found")


def check_files(root: Path, rep: Report) -> None:
    for p in files(root):
        r = rel(root, p)
        if p.is_dir():
            if p.name in JUNK_DIRS and not any(x in JUNK_DIRS for x in p.relative_to(root).parts[:-1]):
                if git_ignored(root, r):
                    rep.warn("skill-junk", r + "/", "gitignored, but still inside the folder")
                else:
                    rep.error("skill-junk", r + "/", "must not ship: move to the repo-root _backup/ or delete")
            continue
        if any(x in JUNK_DIRS for x in p.relative_to(root).parts) or p.suffix not in TEXT_EXT | CODE_EXT:
            continue
        text = read_text(p) or ""
        for i, ln in enumerate(text.splitlines(), 1):
            if PRIVATE_PATH.search(ln):
                rep.warn("skill-path", f"{r}:{i}", "machine-specific path")
        if p.suffix in CODE_EXT and not is_generated(p.name, text):
            n = len(text.splitlines())
            if n > CODE_MAX_LINES:
                rep.error("size", r, f"{n} lines > {CODE_MAX_LINES}")
            elif n > CODE_WARN_LINES:
                rep.warn("size", r, f"{n} lines > {CODE_WARN_LINES}")


def run(root: Path, names_from: list[Path] | None = None) -> Report:
    rep = Report()
    skills = [p for p in [root / "SKILL.md", *sorted((root / "skills").glob("*/SKILL.md"))] if p.is_file()]
    is_plugin = (root / ".claude-plugin").is_dir() or (root / "hooks" / "hooks.json").is_file()
    if not skills and not is_plugin:
        rep.error("skill", ".", "no SKILL.md, skills/<name>/SKILL.md or .claude-plugin/ found")
        return rep
    for sk in skills:
        check_skill(root, sk, rep)
    check_plugin(root, rep)
    check_files(root, rep)
    if names_from:
        others = set().union(*(collect_names(b) for b in names_from)) - own_names(root)
        check_xref(root, others, rep)
        rep.notes.append(f"note: checked against {len(others)} other skill/plugin names")
    else:
        rep.notes.append("note: names of other skills/plugins not checked (use --names-from DIR)")
    return rep
