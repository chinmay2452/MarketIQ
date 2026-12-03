
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestMarketIQRepository(unittest.TestCase):

    def test_readme_exists(self):
        self.assertTrue((ROOT / "README.md").is_file())

    def test_sas_programs_exist(self):
        sas_files = list(ROOT.rglob("*.sas"))
        self.assertGreater(len(sas_files), 0)

    def test_sas_programs_are_not_empty(self):
        sas_files = list(ROOT.rglob("*.sas"))
        self.assertTrue(sas_files)

        for sas_file in sas_files:
            with self.subTest(file=sas_file.name):
                self.assertGreater(sas_file.stat().st_size, 0)

    def test_github_actions_workflow_exists(self):
        workflow = ROOT / ".github" / "workflows" / "ci.yml"
        self.assertTrue(workflow.is_file())


if __name__ == "__main__":
    unittest.main()
