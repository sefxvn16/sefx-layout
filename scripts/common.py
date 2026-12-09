"""Shared constants, configuration and helpers for the sefx-layout checks.
Standard library only."""

from __future__ import annotations

import fnmatch
import json
import os
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import profiles

VERSION = "2.2.0"
CONFIG_DIR = ".sefx-layout"
CONFIG_NAME = "config.json"
BASELINE_NAME = "baseline.json"
BACKUP_DIR = "_backup"
SANDBOX_DIR = ".sandbox"
PROTOTYPES_DIR = "prototypes"
TIERS = ("medium", "pro")

DOC_EXT = {".md", ".txt", ".rst"}
CODE_EXT = {
    ".gd", ".gdshader", ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".vue",
    ".svelte", ".astro", ".rs", ".go", ".cs", ".java", ".kt", ".kts", ".swift", ".m", ".mm",
    ".dart", ".c", ".cc", ".cpp", ".h", ".hpp", ".lua", ".rb", ".php", ".sh", ".ps1",
    ".css", ".scss", ".html", ".r", ".jl", ".scala", ".ex", ".exs", ".sql",
}
CONFIG_EXT = {".json", ".tscn", ".tres", ".cfg", ".toml", ".yaml", ".yml", ".godot", ".ini",
              ".csproj", ".xml", ".env", ".gradle", ".plist"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", "target",
             ".cache", ".idea"}
SKIP_PATHS = {".claude/worktrees", ".claude/skills", ".claude/plugins", ".agents/skills", ".agents/plugins"}
VENDOR_DIRS = {"vendor", "addons", "third_party", "ThirdParty", "Plugins"}
ROOT_ALWAYS_OK = {".git", ".gitignore", ".gitattributes", ".claude", ".agents", ".studio", ".vscode",
                  ".idea", SANDBOX_DIR, CONFIG_DIR, BACKUP_DIR}
JUNK_FILES = {".DS_Store", "Thumbs.db", "desktop.ini"}
TEST_DIRS = {"tests", "test", "__tests__", "spec", "fixtures", "testdata"}
CROWD_EXEMPT = {"assets", "data", "fixtures", "locale", "locales", "i18n", "lang", "maps",
                "images", "icons", "audio"}
COMMENT_PREFIXES = ("#", "//", "/*", "*", "--", ";", "<!--", "%")


class Report:
    def __init__(self) -> None:
        self.errors: list[tuple[str, str, str]] = []
        self.warnings: list[tuple[str, str, str]] = []
        self.info: list[str] = []
        self.notes: list[str] = []

    def error(self, kind: str, path: str, msg: str) -> None:
        self.errors.append((kind, path, msg))

    def warn(self, kind: str, path: str, msg: str) -> None:
        self.warnings.append((kind, path, msg))


def fmt(item: tuple[str, str, str]) -> str:
    return f"[{item[0]}] {item[1]}: {item[2]}"


def baseline_key(item: tuple[str, str, str]) -> str:
    """Kind and path without the line number, so a baseline survives edits."""
    path = item[1].rsplit(":", 1)[0] if item[1].rsplit(":", 1)[-1].isdigit() else item[1]
    return f"{item[0]}|{path}"


@dataclass
class Source:
    path: Path
    profile: str = ""
    framework: str = ""


@dataclass
class Config:
    root: Path
    tier: str = "medium"
    sources: list[Source] = field(default_factory=list)
    design: list[Path] = field(default_factory=list)
    refs: list[Path] = field(default_factory=list)
    base_lang: str = "en"
    allow: list[str] = field(default_factory=list)
    backup_days: int = 30

    @property
    def srcs(self) -> list[Path]:
        return [s.path for s in self.sources]

    @property
    def profile_names(self) -> set[str]:
        return {s.profile for s in self.sources if s.profile}

    @property
    def skip_dirs(self) -> set[str]:
        return SKIP_DIRS | profiles.union(self.profile_names, "skip")

    @property
    def crowd_exempt(self) -> set[str]:
        return CROWD_EXEMPT | {x.lower() for x in profiles.union(self.profile_names, "exempt")}

    def source_of(self, p: Path) -> Source | None:
        for s in self.sources:
            if is_under(p, s.path):
                return s
        return None


def load_json_file(p: Path) -> dict:
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def rel(root: Path, p: Path) -> str:
    try:
        return p.relative_to(root).as_posix()
    except ValueError:
        try:
            return p.resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            return p.as_posix()


def read_text(p: Path) -> str | None:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def is_link(p: Path) -> bool:
    return p.is_symlink() or getattr(os.path, "isjunction", lambda _: False)(p)


def is_under(p: Path, base: Path) -> bool:
    try:
        p.resolve().relative_to(base.resolve())
        return True
    except ValueError:
        return False


def is_allowed(cfg: Config, p: Path) -> bool:
    r = rel(cfg.root, p)
    return any(fnmatch.fnmatch(r, pat) or fnmatch.fnmatch(r + "/", pat) for pat in cfg.allow)


def is_comment(line: str) -> bool:
    return line.lstrip().startswith(COMMENT_PREFIXES)


def keep_dir(cfg: Config, d: Path, n: str, extra: set[str] = frozenset()) -> bool:
    q = d / n
    return (n not in cfg.skip_dirs and n not in extra and not is_link(q)
            and rel(cfg.root, q) not in SKIP_PATHS and not is_allowed(cfg, q))


def walk(cfg: Config, base: Path, extra: set[str] = frozenset()):
    """Yield files under base, skipping build output, links and allowed paths."""
    for dirpath, dirnames, filenames in os.walk(base):
        d = Path(dirpath)
        dirnames[:] = [n for n in dirnames if keep_dir(cfg, d, n, extra)]
        for n in filenames:
            p = d / n
            if n not in JUNK_FILES and not is_allowed(cfg, p):
                yield p


def in_vendor(p: Path, srcs: list[Path]) -> bool:
    for s in srcs:
        if is_under(p, s):
            parts = p.resolve().relative_to(s.resolve()).parts[:-1]
            if any(x in VENDOR_DIRS for x in parts):
                return True
    return False


def git(root: Path, *args: str) -> str | None:
    """Run a read-only git command; None when git or the repository is missing."""
    if not (root / ".git").exists():
        return None
    try:
        out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.decode("utf-8", errors="replace") if out.returncode in (0, 1) else None


def git_files(root: Path, tracked_only: bool = False) -> set[str] | None:
    args = ["ls-files", "-z"] if tracked_only else ["ls-files", "-z", "-co", "--exclude-standard"]
    out = git(root, *args)
    return None if out is None else {x for x in out.split("\0") if x}


def git_ignored(root: Path, path: str) -> bool | None:
    out = git(root, "check-ignore", path)
    return None if out is None else bool(out.strip())
