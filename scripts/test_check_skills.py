"""Regression checks using in-memory examples and read-only repository fixtures."""

import re
import unittest
import yaml
from pathlib import Path
from unittest.mock import patch

from check_skills import audit, index_errors, inspect_lines, metadata


class SkillChecks(unittest.TestCase):
    def test_each_skill_has_a_behavior_case(self):
        """Ensure trigger, counterexample and fallback coverage without judging answers."""
        root = Path(__file__).resolve().parents[1]
        cases = (root / "docs/skill-acceptance.md").read_text(encoding="utf-8")
        rows = [line.strip("|").split("|") for line in cases.splitlines()
                if re.match(r"^\| [a-z0-9-]+ \|", line)]
        self.assertCountEqual([r[0].strip() for r in rows],
                              [p.parent.name for p in (root / "skills").glob("*/SKILL.md")])
        for row in rows:
            with self.subTest(skill=row[0]):
                self.assertEqual(len(row), 4)
                self.assertTrue(all(cell.strip() for cell in row))
                self.assertIn("→", row[1])
                self.assertIn("→", row[3])

    def test_folded_description(self):
        text = "---\nname: demo\ndescription: >-\n  第一行\n  第二行\n---\n"
        self.assertEqual(metadata(text, "demo"), (6, []))

    def test_invalid_headers(self):
        for fields in ["name: demo", "name: demo\ndescription: [",
                       "name: other\ndescription: ok", "name: demo\ndescription: true",
                       "name: demo\ndescription: a\ndescription: b"]:
            with self.subTest(fields=fields):
                self.assertTrue(metadata(f"---\n{fields}\n---\n", "demo")[1])
        self.assertTrue(metadata("no header", "demo")[1])

    def test_index_ignores_install_examples(self):
        table = "## 技能列表\n| **demo** | text |\n"
        extra = "| **other** | text |\n"
        self.assertFalse(list(index_errors(table + "## Install\n" + extra, {"demo": 1})))
        for problem in [table + table.splitlines()[1], table + extra, "## 技能列表\n"]:
            self.assertTrue(list(index_errors(problem, {"demo": 1})))

    def test_links_ignore_code_and_external_sources(self):
        text = ("~~~md\n[example](01-<topic>.md)\n~~~\n"
                "`[inline](fake.md)` [web](https://example.org) [same](#part)\n"
                "[guide](notes%20here.md#intro)")
        self.assertEqual(list(inspect_lines(text)), [(5, "link", "notes here.md")])

    def test_local_path_and_version_have_different_severity(self):
        text = "Q:/demo/file\n~~~\n/home/example/file\n~~~\ntool@v9"
        self.assertEqual([k for _, k, _ in inspect_lines(text)], ["error", "review", "review"])

    def test_missing_link_and_cross_skill_link(self):
        # Inject examples into one existing document without changing files on disk.
        root = Path(__file__).resolve().parents[1]
        sample = next((root / "skills").glob("*/SKILL.md"))
        read = Path.read_text

        def inject(path, *args, **kwargs):
            text = read(path, *args, **kwargs)
            if path == sample:
                text += "\n[broken](missing-test-document.md) [external](../another/guide.md)\n"
            return text

        with patch.object(Path, "read_text", inject):
            findings = {(kind, msg) for kind, _, msg in audit(root)}
        self.assertIn(("error", "missing link: missing-test-document.md"), findings)
        self.assertIn(("review", "link outside skill"), findings)


class PagesTemplateChecks(unittest.TestCase):
    """Render synthetic values in memory. Never publish a workflow."""

    def setUp(self):
        root = Path(__file__).resolve().parents[1]
        template = root / "skills/changelogkit-setup/assets/pages.yml.tpl"
        self.source = template.read_text(encoding="utf-8")
        self.refs = {
            "checkout": "CHECKOUT_REF", "setup-python": "SETUP_PYTHON_REF",
            "configure-pages": "CONFIGURE_PAGES_REF",
            "upload-pages-artifact": "UPLOAD_PAGES_REF", "deploy-pages": "DEPLOY_PAGES_REF",
        }

    def render(self, branch):
        values = {key: f"fixture-{name}" for name, key in self.refs.items()}
        values.update(BRANCH=branch.replace("'", "''"), PYTHON_VERSION="fixture-python")
        rendered = re.sub(r"<([A-Z_]+)>", lambda m: values[m[1]], self.source)
        self.assertNotRegex(rendered, r"<[A-Z_]+>")
        # BaseLoader preserves the workflow's "on" key as a string.
        return yaml.load(rendered, Loader=yaml.BaseLoader)

    def test_inputs_reach_the_correct_actions(self):
        jobs = self.render("sample")["jobs"]
        steps = [step for job in jobs.values() for step in job["steps"]]
        self.assertCountEqual([s["uses"] for s in steps if "uses" in s],
                              [f"actions/{n}@fixture-{n}" for n in self.refs])
        setup = next(s for s in steps if s.get("uses", "").startswith("actions/setup-python@"))
        self.assertEqual(setup["with"]["python-version"], "fixture-python")

    def test_branch_is_data_not_shell_code(self):
        for branch in ("release/example", "docs/中文", "user's-topic", "topic/$draft"):
            with self.subTest(branch=branch):
                workflow = self.render(branch)
                self.assertEqual(workflow["on"]["push"]["branches"], [branch])
                build = workflow["jobs"]["build"]
                self.assertIn(branch.replace("'", "''"), build["if"])
                shell = "\n".join(s.get("run", "") for s in build["steps"])
                self.assertNotIn(branch, shell)
                self.assertIn('--branch "$GITHUB_REF_NAME"', shell)

    def test_publish_permissions_are_scoped_to_deploy(self):
        workflow = self.render("sample")
        build = workflow["jobs"]["build"]
        deploy = workflow["jobs"]["deploy"]
        self.assertNotIn("write", build.get("permissions", workflow["permissions"]).values())
        self.assertEqual(deploy["needs"], "build")
        self.assertEqual(deploy["permissions"]["pages"], "write")
        self.assertEqual(deploy["permissions"]["id-token"], "write")

    def test_upload_uses_the_isolated_export(self):
        steps = self.render("sample")["jobs"]["build"]["steps"]
        export = next(s for s in steps if s.get("id") == "export_site")
        upload = next(s for s in steps if s.get("uses", "").startswith("actions/upload-pages-artifact@"))
        self.assertLess(steps.index(export), steps.index(upload))
        self.assertIn('mktemp -d "$RUNNER_TEMP/', export["run"])
        self.assertIn('export "$output"', export["run"])
        self.assertIn('>> "$GITHUB_OUTPUT"', export["run"])
        self.assertEqual(upload["with"]["path"], "${{ steps.export_site.outputs.path }}")


if __name__ == "__main__":
    unittest.main()
