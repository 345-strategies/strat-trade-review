import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "strat-trade-review"
EXAMPLES = SKILL / "examples"

sys.path.insert(0, str(SKILL / "scripts"))
