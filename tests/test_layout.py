"""Tests for the map, reference, size, git and hook checks."""

from __future__ import annotations

import json
import unittest

from helpers import MAP, Project  # noqa: I001  (sets sys.path for the imports below)

import check_layout  # noqa: E402
import files_check  # noqa: E402
import layout_map  # noqa: E402


class MapTests(Project):
    def test_clean_project_has_no_errors(self):
        self.base()
        self.assertEqual(self.errors(), [])

    def test_undeclared_root_entries_are_errors(self):
        self.base()
        self.write("notes.txt")
        self.write("misc/a.txt")
        errs = self.errors("map")
        self.assertTrue(any("notes.txt" in e for e in errs))
        self.assertTrue(any("misc/" in e for e in errs))

    def test_word_in_prose_does_not_declare(self):
        self.base()
        self.write("PROJECT_MAP.md", MAP_WITH_PROSE)
        (self.root / "notes").mkdir()
        self.assertTrue(any("notes/" in e for e in self.errors("map")))

    def test_deep_undeclared_folder_is_error(self):
        self.base()
        self.write("app/src/stray/a.py")
        self.assertTrue(any("app/src/stray/" in e for e in self.errors("map")))

    def test_open_folder_and_table_folder(self):
        self.base()
        self.write("app/src/features/combat/components/foo.py")
        self.write("refs/drafts/ch1.md")
        self.write("prototypes/p1/deep/x/y.txt")
        self.assertEqual(self.errors("map"), [])

    def test_map_from_agents_section(self):
        self.base()
        (self.root / "PROJECT_MAP.md").unlink()
        tree = MAP_TREE.replace("├── PROJECT_MAP.md\n", "")
        self.write("AGENTS.md", "# A\n\n- Design: @design/README.md\n\n## Sơ đồ\n\n" + tree)
        self.assertEqual(self.errors("map"), [])
        self.write("stray.txt")
        self.assertTrue(any("stray.txt" in e for e in self.errors("map")))

    def test_placeholder_at_root_warns(self):
        self.base()
        self.write("PROJECT_MAP.md", MAP.replace("├── app/               # source", "├── <src>/"))
        self.assertTrue(any("placeholder" in w for w in self.warnings("map")))

    def test_new_file_rules(self):
        self.base()
        cfg = check_layout.build_config(self.root)
        spec = layout_map.load_map(self.root)
        ok = lambda p: layout_map.check_new_file(cfg, spec, tuple(p.split("/")))  # noqa: E731
        self.assertIsNone(ok("app/src/new.py"))
        self.assertIsNone(ok("app/src/features/a/b.py"))
        self.assertIsNone(ok("_backup/app/src/main.20260101-000000.py"))
        self.assertIsNone(ok("prototypes/p2/x/y.py"))
        self.assertIn("app/src/other/", ok("app/src/other/x.py"))
        self.assertIn("root file", ok("todo.txt"))

    def test_depth_only_outside_source(self):
        self.base()
        self.write("PROJECT_MAP.md", MAP.replace("└── prototypes/        # (mở)", "├── prototypes/\n└── a/  # (mở)"))
        self.write("app/src/features/x/y/z/w.py")
        self.write("a/b/c/d/e/f.txt")
        warns = self.warnings("depth")
        self.assertTrue(any(w.startswith("[depth] a/b/c/d/e") for w in warns))
        self.assertFalse(any("app/" in w for w in warns))

    def test_three_space_tree_indent(self):
        self.base()
        tree = (
            "```\nproj/\n├── CLAUDE.md\n├── AGENTS.md\n├── PROJECT_MAP.md\n├── README.md\n"
            "├── app/\n│  ├── src/\n│  │  └── features/  # (mở)\n│  └── tests/\n"
            "├── design/\n│  └── gameplay/\n└── refs/\n```\n"
        )
        self.write("PROJECT_MAP.md", tree)
        self.write("app/src/features/a/b.py")
        self.assertEqual(self.errors("map"), [])

    def test_agents_and_claude_folders_exempt(self):
        self.base()
        self.write(".agents/hooks.json", "{}\n")
        self.write(".agents/skills/demo/SKILL.md", "---\nname: demo\n---\n")
        self.write(".claude/settings.json", "{}\n")
        self.write(".studio/project.json", "{}\n")
        self.assertEqual(self.errors("map"), [])


class RefTests(Project):
    def test_absolute_path_in_tests_and_comments_ignored(self):
        self.base()
        self.write("app/tests/test_p.py", 'assert norm("C:\\\\foo") == "C:/foo"\n')
        self.write("app/src/a.py", "# see C:\\Users\\me\\x\n")
        self.assertEqual(self.errors("outbound"), [])

    def test_absolute_and_parent_paths_in_code(self):
        self.base()
        self.write("app/src/a.py", 'P = "C:\\\\Users\\\\me\\\\data"\nQ = "../../design/x.md"\n')
        errs = self.errors("outbound")
        self.assertEqual(len(errs), 2)

    def test_import_reaches_and_broken_import(self):
        self.base()
        self.assertEqual(self.errors("orphan"), [])
        self.write("AGENTS.md", "# A\n\n@design/README.md\n@design/missing.md\n")
        self.assertTrue(any("missing.md" in e for e in self.errors("link")))

    def test_import_in_code_span_is_not_import(self):
        self.base()
        self.write("AGENTS.md", "# A\n\n`@design/README.md`\n")
        self.assertTrue(any("design/README.md" in e for e in self.errors("orphan")))

    def test_md_link_in_code_ignored(self):
        self.base()
        self.write("design/gameplay/core.md", "Ví dụ `[broken](nope.md)` và:\n```markdown\n[broken](also-nope.md)\n```\n")
        self.write("design/README.md", "- [core](gameplay/core.md)\n- [open](open.md)\n")
        self.assertEqual(self.errors("link"), [])

    def test_unsettled_markers(self):
        self.base()
        self.write("design/gameplay/core.md", "Không đưa giả định vào file này.\n")
        self.assertEqual(self.warnings("unsettled"), [])
        self.write("design/gameplay/core.md", "Giá: TBD\n- [giả định] tiền xu\nChưa chốt màu\n")
        self.assertEqual(len(self.warnings("unsettled")), 3)

    def test_ledger_over_limit(self):
        self.base()
        self.write("design/open.md", "".join(f"### O-{i:03d} · nhẹ · x\n" for i in range(21)))
        self.assertTrue(self.warnings("ledger"))


class FileTests(Project):
    def test_size_limits(self):
        self.base()
        self.write("app/src/big.py", "x = 1\n" * 601)
        self.write("app/src/mid.py", "x = 1\n" * 401)
        self.write("AGENTS.md", "@design/README.md\n" + "- x\n" * 151)
        errs = self.errors("size")
        self.assertTrue(any("big.py" in e for e in errs))
        self.assertTrue(any("AGENTS.md" in e for e in errs))
        self.assertTrue(any("mid.py" in w for w in self.warnings("size")))

    def test_sources_file_exempt_from_size(self):
        self.base()
        self.write("design/SOURCES.md", "x" * 45_000 + "\n")
        self.write("design/README.md", "# D\n\n- [open](open.md)\n- [core](gameplay/core.md)\n- [s](SOURCES.md)\n")
        self.assertFalse(any("SOURCES.md" in e for e in self.errors("size")))
        self.assertFalse(any("SOURCES.md" in w for w in self.warnings("size")))

    def test_large_file_thresholds(self):
        self.base()
        self.write("app/src/blob.bin", "x" * 50_000)
        old = files_check.LARGE_WARN, files_check.LARGE_MAX
        files_check.LARGE_WARN, files_check.LARGE_MAX = 20_000, 40_000
        try:
            self.assertTrue(self.errors("large"))
            self.write(".gitattributes", "*.bin filter=lfs diff=lfs merge=lfs -text\n")
            self.assertEqual(self.errors("large"), [])
        finally:
            files_check.LARGE_WARN, files_check.LARGE_MAX = old

    def test_pro_game_binary_needs_lfs(self):
        self.base({"tier": "pro", "sources": [{"path": "app", "profile": "game"}]})
        self.write("app/src/hero.png", "png")
        self.git_init()
        self.assertTrue(any("hero.png" in e for e in self.errors("lfs")))
        self.write(".gitattributes", "*.png filter=lfs diff=lfs merge=lfs -text\n")
        self.write("PROJECT_MAP.md", MAP.replace("├── README.md", "├── README.md\n├── .gitattributes"))
        self.assertEqual(self.errors("lfs"), [])

    def test_tracked_env_and_gitignore(self):
        self.base()
        self.git_init()
        warns = self.warnings("gitignore")
        self.assertTrue(any("_backup/" in w for w in warns))
        self.assertTrue(any(".sandbox/" in w for w in warns))
        self.write(".gitignore", "_backup/\n.sandbox/\n")
        self.assertEqual(self.warnings("gitignore"), [])
        self.write("app/.env", "KEY=1\n")
        self.write("app/.env.example", "KEY=\n")
        (self.root / "_backup").mkdir()
        self.write("_backup/a.txt")
        self.git("add", "-A")
        errs = self.errors("secret")
        self.assertEqual(len(errs), 1)
        self.assertEqual(self.warnings("gitignore"), [])

    def test_notebook_outputs(self):
        self.base()
        nb = {"cells": [{"cell_type": "code", "outputs": [{"text": "1"}], "source": []}]}
        self.write("app/src/a.ipynb", json.dumps(nb))
        self.assertTrue(self.warnings("notebook"))

    def test_backup_beside_files_and_expired(self):
        self.base()
        self.write("design/_backup/x.md")
        self.assertTrue(self.warnings("backup"))
        self.write("_backup/app/src/main.20200101-000000.py")
        info = check_layout.run_checks(check_layout.build_config(self.root)).info
        self.assertTrue(any("backup-expired" in i for i in info))


class ConfigAndBaselineTests(Project):
    def test_bad_config(self):
        self.base({"sources": [{"path": "app", "profile": "nope"}]})
        with self.assertRaises(check_layout.ConfigError):
            check_layout.build_config(self.root)
        self.base({"design": ["missing"]})
        with self.assertRaises(check_layout.ConfigError):
            check_layout.build_config(self.root)
        self.write(".sefx-layout/config.json", "{bad json")
        with self.assertRaises(check_layout.ConfigError):
            check_layout.build_config(self.root)

    def test_baseline_hides_known_errors_only(self):
        self.base()
        self.write("app/src/big.py", "x = 1\n" * 601)
        rep = check_layout.run_checks(check_layout.build_config(self.root))
        check_layout.write_baseline(rep, self.root)
        self.write("app/src/big2.py", "x = 1\n" * 601)
        rep = check_layout.run_checks(check_layout.build_config(self.root))
        hidden = check_layout.drop_baselined(rep, self.root)
        self.assertEqual(hidden, 1)
        self.assertEqual([e[1] for e in rep.errors], ["app/src/big2.py"])

    def test_cli_exit_codes(self):
        self.base()
        self.write("stray.txt")
        self.assertEqual(check_layout.main([str(self.root)]), 0)
        self.assertEqual(check_layout.main([str(self.root), "--mode", "fail"]), 1)
        self.assertEqual(check_layout.main([str(self.root), "--src", "nope"]), 2)


class HookTests(Project):
    def test_pre_blocks_undeclared_folder(self):
        self.base()
        bad = self.hook("pre", {"tool_name": "Write", "tool_input": {"file_path": str(self.root / "app/other/x.py")}})
        self.assertEqual(bad.returncode, 2)
        self.assertIn(b"app/other/", bad.stderr)
        good = self.hook("pre", {"tool_name": "Write", "tool_input": {"file_path": str(self.root / "app/src/y.py")}})
        self.assertEqual(good.returncode, 0)

    def test_stop_blocks_once(self):
        self.base()
        self.write("stray.txt")
        self.assertEqual(self.hook("stop", {"stop_hook_active": False}).returncode, 2)
        self.assertEqual(self.hook("stop", {"stop_hook_active": True}).returncode, 0)
        (self.root / "stray.txt").unlink()
        self.assertEqual(self.hook("stop", {}).returncode, 0)

    def test_agy_pre_blocks_undeclared_folder(self):
        self.base()
        bad = self.hook("agy-pre", {"toolCall": {"name": "write_file",
                                                "args": {"Path": str(self.root / "app/other/x.py")}}})
        self.assertEqual(bad.returncode, 0)
        bad_out = json.loads(bad.stdout.decode("utf-8"))
        self.assertEqual(bad_out["decision"], "deny")
        self.assertIn("app/other/", bad_out["reason"])
        good = self.hook("agy-pre", {"toolCall": {"name": "write_file",
                                                 "args": {"Path": str(self.root / "app/src/y.py")}}})
        self.assertEqual(good.returncode, 0)
        self.assertEqual(json.loads(good.stdout.decode("utf-8")), {"decision": "allow"})

    def test_agy_stop_blocks_once_and_respects_cancel(self):
        self.base()
        self.write("stray.txt")
        first = self.hook("agy-stop", {"continuationActive": False, "terminationReason": "NO_TOOL_CALL"})
        self.assertEqual(first.returncode, 0)
        first_out = json.loads(first.stdout.decode("utf-8"))
        self.assertEqual(first_out["decision"], "continue")
        self.assertIn("stray.txt", first_out["reason"])
        second = self.hook("agy-stop", {"continuationActive": True, "terminationReason": "NO_TOOL_CALL"})
        self.assertEqual(json.loads(second.stdout.decode("utf-8")), {})
        canceled = self.hook("agy-stop", {"continuationActive": False, "terminationReason": "USER_CANCELED"})
        self.assertEqual(json.loads(canceled.stdout.decode("utf-8")), {})
        (self.root / "stray.txt").unlink()
        clean = self.hook("agy-stop", {"continuationActive": False, "terminationReason": "NO_TOOL_CALL"})
        self.assertEqual(json.loads(clean.stdout.decode("utf-8")), {})


MAP_TREE = """```
proj/
├── CLAUDE.md
├── AGENTS.md
├── PROJECT_MAP.md
├── README.md
├── app/
│   ├── src/
│   │   └── features/  # (mở)
│   ├── locale/
│   └── tests/
├── design/
│   └── gameplay/
├── refs/
└── prototypes/        # (mở)
```
"""
MAP_WITH_PROSE = MAP_TREE + "\nGhi chú: không có notes nào ở đây.\n"

if __name__ == "__main__":
    unittest.main()
