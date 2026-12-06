"""Run the review end to end over every sample export. No network: --no-auto-context."""
import json
import subprocess
import sys

import pytest

import import_fills
import strat_review
from conftest import EXAMPLES, SKILL

EXPORTS = sorted((EXAMPLES / "broker-exports").iterdir())


def review(fills, out, *extra):
    strat_review.main(["--fills", str(fills), "--bars", str(EXAMPLES / "spy_5m.csv"),
                       "--daily", str(EXAMPLES / "spy_daily.csv"), "--no-auto-context",
                       "--out", str(out), *extra])
    return json.loads((out / "review.json").read_text(encoding="utf-8"))


def test_samples_exist():
    assert EXPORTS


@pytest.mark.parametrize("export", EXPORTS, ids=lambda p: p.name)
def test_import_sample(export):
    kind, rows = import_fills.convert(str(export))
    assert kind != "generic"
    assert rows
    assert all(float(r["qty"]) > 0 for r in rows)


@pytest.mark.parametrize("export", EXPORTS, ids=lambda p: p.name)
def test_review_sample(export, tmp_path):
    rep = review(export, tmp_path)
    assert len(rep["positions"]) >= 1
    assert (tmp_path / "review.md").read_text(encoding="utf-8").startswith("# TheStrat trade review")


def test_documented_example(tmp_path):
    rep = review(EXAMPLES / "spy_0dte_fills.csv", tmp_path,
                 "--contract-bars", str(EXAMPLES / "spy775c_5m.csv"), "--max-daily-loss", "150")
    assert [p["qty"] for p in rep["positions"]] == [1, 4]
    assert rep["positions"][1]["pnl"] == pytest.approx(91.14)


def test_cli_subprocess(tmp_path):
    """The script as people run it, through the console's own encoding."""
    r = subprocess.run([sys.executable, str(SKILL / "scripts" / "strat_review.py"),
                        "--fills", str(EXAMPLES / "spy_0dte_fills.csv"), "--bars", str(EXAMPLES / "spy_5m.csv"),
                        "--daily", str(EXAMPLES / "spy_daily.csv"), "--no-auto-context", "--out", str(tmp_path)],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    assert "Traceback" not in r.stderr
