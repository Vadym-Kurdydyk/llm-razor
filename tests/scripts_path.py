"""Makes the skill's scripts importable. They are standalone files, not a package."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "llm-razor" / "scripts"
sys.path.insert(0, str(SCRIPTS))
