"""Tests for the skill/plugin checks (check_layout.py --skill)."""

from __future__ import annotations

import json
import unittest

from helpers import Project  # noqa: I001  (sets sys.path for the imports below)

import check_layout  # noqa: E402
import skill_check  # noqa: E402
from common import fmt  # noqa: E402

SKILL = "---\nname: demo-skill\ndescription: Does one thing. Use when X.\n---\n\n# Demo\n\n- [ref](references/a.md)\n"
TOC = "# A\n\nMục lục: [x](#x) · [y](#y)\n\n"


class SkillTests(Project):
    def check(self):
        return skill_check.run(self.root)

    def kinds(self, items) -> list[str]:
        return [fmt(i) for i in items]

    def test_clean_skill_has_no_findings(self):
        self.write("SKILL.md", SKILL)
        self.write("references/a.md", "# A\n")
        rep = self.check()
        self.assertEqual(rep.errors, [])
        self.assertEqual(rep.warnings, [])

    def test_frontmatter_block_scalar_and_quotes(self):
        fm = skill_check.frontmatter("---\nname: x\ndescription: >-\n  one\n  two\n---\n")
        self.assertEqual(fm["description"], "one two")
        fm = skill_check.frontmatter("---\nname: x\ndescription: 'it''s ok'\n---\n")
        self.assertEqual(fm["description"], "it's ok")

    def test_bad_name_long_description_and_size(self):
        body = "x\n" * 501
        self.write("SKILL.md", f"---\nname: Bad_Name\ndescription: {'d' * 1025}\n---\n{body}")
        errs = self.kinds(self.check().errors)
        for kind in ("skill-name", "skill-desc", "skill-size"):
            self.assertTrue(any(f"[{kind}]" in e for e in errs), kind)

    def test_long_skill_warns_about_compaction(self):
        self.write("SKILL.md", SKILL + "y" * 13_000 + "\n")
        self.assertTrue(any("[skill-early]" in w for w in self.kinds(self.check().warnings)))

    def test_reference_toc_and_depth(self):
        self.write("SKILL.md", SKILL)
        self.write("references/a.md", "# A\n" + "line\n" * 120 + "[b](b.md)\n")
        self.write("references/b.md", "# B\n")
        warns = self.kinds(self.check().warnings)
        self.assertTrue(any("[skill-toc]" in w for w in warns))
        self.assertTrue(any("[skill-depth]" in w for w in warns))
        self.write("references/a.md", TOC + "line\n" * 120)
        self.assertFalse(any("[skill-toc]" in w for w in self.kinds(self.check().warnings)))

    def test_toc_and_depth_only_apply_to_references(self):
        self.write("SKILL.md", SKILL)
        self.write("references/a.md", "# A\n")
        self.write("README.md", "# R\n" + "line\n" * 120 + "[b](templates/b.md)\n")
        self.write("templates/b.md", "# B\n" + "line\n" * 120 + "[c](c.md)\n")
        self.write("templates/c.md", "# C\n")
        self.assertEqual(self.check().warnings, [])

    def test_junk_translation_and_private_path(self):
        self.write("SKILL.md", SKILL)
        self.write("references/a.md", "# A\nsee C:\\Users\\alice\\x\n")
        self.write("SKILL.en.md", "x\n")
        self.write("_backup/SKILL.20260101-000000.md", "x\n")
        rep = self.check()
        self.assertTrue(any("[skill-junk] _backup/" in e for e in self.kinds(rep.errors)))
        warns = self.kinds(rep.warnings)
        self.assertTrue(any("[skill-dup] SKILL.en.md" in w for w in warns))
        self.assertTrue(any("[skill-path] references/a.md:2" in w for w in warns))

    def test_placeholder_path_is_not_private(self):
        self.write("SKILL.md", SKILL + "Install to C:\\Users\\<you>\\.claude or ~/.claude/skills/x\n")
        self.write("references/a.md", "# A\n")
        self.assertEqual(self.check().warnings, [])

    def test_plugin_json_and_hook_targets(self):
        self.write(".claude-plugin/plugin.json", "{bad")
        self.write("skills/demo-skill/SKILL.md", SKILL)
        self.write("skills/demo-skill/references/a.md", "# A\n")
        hooks = {"hooks": {"Stop": [{"hooks": [{"type": "command",
                                                "command": "node ${CLAUDE_PLUGIN_ROOT}/hooks/missing.mjs"}]}]}}
        self.write("hooks/hooks.json", json.dumps(hooks))
        errs = self.kinds(self.check().errors)
        self.assertTrue(any("[skill-json] .claude-plugin/plugin.json" in e for e in errs))
        self.assertTrue(any("[skill-hook]" in e and "missing.mjs" in e for e in errs))

    def test_empty_folder_is_an_error(self):
        self.assertTrue(any("[skill]" in e for e in self.kinds(self.check().errors)))

    def test_cli_mode_fail_exit_code(self):
        self.write("SKILL.md", "---\nname: x\n---\n")
        self.assertEqual(check_layout.main([str(self.root), "--skill", "--mode", "fail"]), 1)
        self.write("SKILL.md", SKILL)
        self.write("references/a.md", "# A\n")
        self.assertEqual(check_layout.main([str(self.root), "--skill", "--mode", "fail"]), 0)


if __name__ == "__main__":
    unittest.main()
