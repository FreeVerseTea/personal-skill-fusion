import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from contextlib import redirect_stderr
import io

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from compare import compare
from callers import mentions
from proposal import propose, verify_choice
from review import check, prepare
from scaffold import create
from scan import groups, inventory
from skill_tree import fingerprint, metadata, validate
from switch import switch


class Trials(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.home = self.root / "home"
        self.old = self.home / "skills/demo"
        self.new = self.root / "新版/demo"
        self.fused = self.root / "stage/demo"
        for folder in (self.old, self.new, self.fused):
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_text(
                "---\nname: demo\ndescription: >\n  文档\n  检查\n---\n# Demo\n", encoding="utf-8")
            (folder / "icon.bin").write_bytes(b"\0" + folder.parent.name.encode())
        self.file = self.root / "review.json"
        self.plan = propose(self.old, self.new)
        self.plan.update(baseline="old", differences="Different icon", consent="Use A as baseline and merge")
        self.report = prepare(self.old, self.new, self.fused, self.plan)
        self.report.update(decision="merge", reason="preserve icon")
        for case in self.report["cases"]:
            case.update(input=case["kind"], expect="fixture output")
            for result in case["results"].values():
                result.update(status="pass", evidence="fixture")
        self.file.write_text(json.dumps(self.report), encoding="utf-8")

    def test_read_only_choice(self):
        before = [fingerprint(x) for x in (self.old, self.new)]
        plan = propose(self.old, self.new)
        self.assertFalse(plan["baseline"])
        self.assertFalse(plan["consent"])
        self.assertEqual([fingerprint(x) for x in (self.old, self.new)], before)
        self.assertIn("icon.bin", plan["files"]["changed"])
        with self.assertRaises(ValueError):
            propose(self.old, self.old)

    def test_consent_and_selection_are_independent(self):
        for key in ("consent", "baseline", "differences"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                prepare(self.old, self.new, self.fused, dict(self.plan, **{key: " "}))
        with self.assertRaises(ValueError):
            prepare(self.old, self.new, self.fused, dict(self.plan, baseline="unsure"))

    def test_choose_new_as_baseline(self):
        choice = dict(self.plan, baseline="new", consent="Use B as baseline and merge")
        result = prepare(self.old, self.new, self.fused, choice)
        self.assertEqual(result["approval"]["baseline"], "new")
        self.assertEqual(result["roots"]["old"], str(self.old))

    def test_reject_unconfirmed_install(self):
        original = fingerprint(self.old)
        self.report.pop("approval")
        self.file.write_text(json.dumps(self.report))
        with self.assertRaises(ValueError):
            switch(self.home, self.file, apply=True)
        self.assertEqual(fingerprint(self.old), original)
        self.assertFalse((self.home / "skill-backups").exists())

    def test_sources_bound_to_choice(self):
        with self.assertRaises(ValueError):
            verify_choice(self.plan, self.new, self.old)
        (self.new / "notes.md").write_text("changed")
        with self.assertRaises(ValueError):
            prepare(self.old, self.new, self.fused, self.plan)

    def test_combination_needs_its_own_evidence(self):
        required = {"normal", "old_only", "new_only", "combined"}
        self.assertTrue(required <= {c["kind"] for c in self.report["cases"]})
        for kind in required:
            partial = dict(self.report, cases=[case for case in self.report["cases"] if case["kind"] != kind])
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                check(partial)

    def test_old_name_calls(self):
        entry = self.root / "AGENTS.md"
        entry.write_text("$old-name\n/old-name\n../old-name/SKILL.md\nold-name-extra\n", encoding="utf8")
        hits = list(mentions("old-name", [entry, self.root]))
        self.assertEqual([h["line"] for h in hits], [1, 2, 3])
        self.assertTrue(all(set(h) == {"file", "line"} for h in hits))
        self.assertFalse(list(mentions("other", [self.root])))

    def test_framework(self):
        self.assertEqual(validate(ROOT)["name"], "personal-skill-fusion")
        self.assertEqual(validate(self.old)["description"], "文档 检查")
        with self.assertRaises(ValueError):
            metadata("---\nname: a\nname: b\n---\n")

    def test_scaffold(self):
        staged = create(self.root, "trial", "处理表格")
        self.assertEqual(len(json.loads((staged / "evals/cases.json").read_bytes())), 3)
        with self.assertRaises(ValueError):
            validate(staged)
        with self.assertRaises(FileExistsError):
            create(self.root, "trial", "again")
        with self.assertRaises(ValueError):
            create(self.root, "../bad", "example")

    def test_inventory(self):
        rows = inventory([self.root, self.old], deep=True)
        self.assertEqual(len(rows), 3)
        self.assertEqual(len({item["tree_sha256"] for item in rows}), 3)
        self.assertFalse(next(groups(rows))["identical"])
        issues = []
        with redirect_stderr(io.StringIO()):
            inventory([self.root / "absent"], issues=issues)
        self.assertEqual(len(issues), 1)

    def test_diff(self):
        self.assertTrue(compare(self.old, self.old, True)["same_directory"])
        (self.new / "SKILL.md").write_bytes(b"\xef\xbb\xbf" + (self.old / "SKILL.md").read_bytes())
        changes = compare(self.old, self.new, True)["changed"]
        by_name = {item["path"]: item for item in changes}
        self.assertTrue(by_name["SKILL.md"]["normalized_equal"])
        self.assertNotIn("diff", by_name["icon.bin"])

    def test_incomplete(self):
        for status in ("blocked", "pending", "fail"):
            self.report["cases"][0]["results"]["fused"]["status"] = status
            with self.assertRaises(ValueError):
                check(self.report)
        self.report["cases"].pop()
        with self.assertRaises(ValueError):
            check(self.report)

    def test_choice(self):
        self.report["decision"] = "replace"
        with self.assertRaises(ValueError):
            check(self.report)
        self.report["decision"] = "keep"
        self.file.write_text(json.dumps(self.report))
        with self.assertRaises(ValueError):
            switch(self.home, self.file, apply=True)

    def test_drift(self):
        (self.fused / "asset.txt").write_text("drift")
        with self.assertRaises(ValueError):
            switch(self.home, self.file, apply=True)

    def test_ignored(self):
        (self.fused / ".git").mkdir()
        with self.assertRaises(ValueError):
            switch(self.home, self.file, apply=True)

    def test_rollback(self):
        original = fingerprint(self.old)
        switch(self.home, self.file)
        self.assertFalse((self.home / "skill-backups").exists())
        switch(self.home, self.file, apply=True)
        self.assertEqual(fingerprint(self.old), fingerprint(self.fused))
        folder = next((self.home / "skill-backups").iterdir())
        self.assertEqual(fingerprint(folder / "demo"), original)
        switch(self.home, restore=folder, apply=True)
        self.assertEqual(fingerprint(self.old), original)

    def test_restore_drift(self):
        switch(self.home, self.file, apply=True)
        folder = next((self.home / "skill-backups").iterdir())
        (self.old / "notes").write_text("user edits")
        with self.assertRaises(ValueError):
            switch(self.home, restore=folder, apply=True)

    def test_busy_folder(self):
        rename = Path.rename

        def busy(path, dest):
            if path == self.old:
                raise PermissionError("busy directory")
            return rename(path, dest)

        with patch.object(Path, "rename", busy):
            switch(self.home, self.file, apply=True)
        self.assertEqual(fingerprint(self.old), fingerprint(self.fused))

    def test_failure_recovers(self):
        original = fingerprint(self.old)
        rename = Path.rename

        def fail_staging(path, dest):
            if path.name == "staged":
                raise OSError("simulated")
            return rename(path, dest)

        with patch.object(Path, "rename", fail_staging), self.assertRaises(OSError):
            switch(self.home, self.file, apply=True)
        self.assertEqual(fingerprint(self.old), original)
