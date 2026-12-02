"""Shared helpers for the sefx-layout tests: build a project in a temp folder
and run the checks on it."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import check_layout  # noqa: E402
from common import fmt  # noqa: E402

MAP = """# PROJECT_MAP

```
proj/
├── CLAUDE.md
├── AGENTS.md
├── PROJECT_MAP.md
├── README.md
├── app/               # source
│   ├── src/
│   │   └── features/  # (mở)
│   ├── locale/
│   └── tests/
├── design/
│   ├── README.md
│   ├── open.md
│   └── gameplay/
├── refs/
└── prototypes/        # (mở)
```

| Folder | Role |
| --- | --- |
| `refs/drafts/` | drafts |
"""


class Project(unittest.TestCase):
    """Base test case with a temp project and helpers."""

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="sefx-"))

    def tearDown(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)

    def write(self, path: str, text: str = "x\n") -> Path:
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def base(self, config: dict | None = None) -> None:
        self.write("PROJECT_MAP.md", MAP)
        self.write("CLAUDE.md", "@AGENTS.md\n")
        self.write("AGENTS.md", "# A\n\n- Design: @design/README.md\n")
        self.write("README.md", "# R\n")
        self.write("design/README.md", "# D\n\n- [open](open.md)\n- [core](gameplay/core.md)\n")
        self.write("design/open.md", "# Open\n")
        self.write("design/gameplay/core.md", "# Core\n")
        self.write("app/src/main.py", "x = 1\n")
        (self.root / "refs").mkdir(exist_ok=True)
        cfg = {"tier": "medium", "sources": [{"path": "app", "profile": "backend-cli"}],
               "design": ["design"], "refs": ["refs"]}
        cfg.update(config or {})
        self.write(".sefx-layout/config.json", json.dumps(cfg))

    def run_checks(self):
        cfg = check_layout.build_config(self.root)
        return check_layout.run_checks(cfg)

    def errors(self, kind: str | None = None) -> list[str]:
        return [fmt(e) for e in self.run_checks().errors if kind is None or e[0] == kind]

    def warnings(self, kind: str | None = None) -> list[str]:
        return [fmt(w) for w in self.run_checks().warnings if kind is None or w[0] == kind]

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def git_init(self) -> None:
        self.git("init", "-q")
        self.git("config", "user.email", "t@example.invalid")
        self.git("config", "user.name", "t")

    def hook(self, mode: str, payload: dict) -> subprocess.CompletedProcess:
        dst = self.root / ".sefx-layout" / "scripts"
        if not dst.exists():
            shutil.copytree(SCRIPTS, dst, ignore=shutil.ignore_patterns("__pycache__"))
        return subprocess.run([sys.executable, str(dst / "hook.py"), mode],
                              input=json.dumps(payload).encode("utf-8"), capture_output=True)
