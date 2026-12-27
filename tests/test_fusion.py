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
        self.report = prepare(self.old, self.new, self.fused)
        self.report.update(decision="merge", reason="preserve icon")
        for case in self.report["cases"]:
            case.update(input=case["kind"], expect="fixture output")
            for result in case["results"].values():
                result.update(status="pass", evidence="fixture")
        self.file.write_text(json.dumps(self.report), encoding="utf-8")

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
