import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts_path import ROOT


class Demo(unittest.TestCase):
    def test_demo_runs_from_start_to_finish(self):
        with tempfile.TemporaryDirectory() as temporary:
            # A copy, so that the test does not touch data from a demo someone ran by hand.
            for part in ("examples/demo-app", "skills/llm-razor/scripts"):
                ignore = shutil.ignore_patterns(".llm-razor", "__pycache__")
                shutil.copytree(ROOT / part, Path(temporary) / part, ignore=ignore)
            demo = Path(temporary) / "examples" / "demo-app" / "demo.py"
            result = subprocess.run([sys.executable, str(demo)], capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Collected: 300 examples", result.stdout)
        self.assertIn("checked by a person: 60 of 100, 0 waiting", result.stdout)
        self.assertIn("no crash", result.stdout)


if __name__ == "__main__":
    unittest.main()
