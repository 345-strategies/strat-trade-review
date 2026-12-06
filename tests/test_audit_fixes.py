"""Unit tests for the audited crash fixes."""
import json
import sys
from datetime import datetime, time, timedelta

import pytest

import import_fills
import strat_review as sr
from conftest import EXAMPLES


def fill(hhmm, sign, qty, price, fees=0.0, net=None, symbol="SPY"):
    h, m = map(int, hhmm.split(":"))
    return sr.Fill(datetime(2026, 10, 7, h, m, tzinfo=sr.ET), symbol, sign, qty, price, fees, net)


def run_review(fills, out, *extra):
    sr.main(["--fills", str(fills), "--bars", str(EXAMPLES / "spy_5m.csv"), "--daily", str(EXAMPLES / "spy_daily.csv"),
             "--no-auto-context", "--out", str(out), *extra])
    return json.loads((out / "review.json").read_text(encoding="utf-8"))


# ---- 1. portable strftime

def test_strf_no_leading_zero():
    t = datetime(2026, 10, 7, 9, 5)
    assert sr.strf(t, "%b %-d, %Y %-I:%M %p") == "Oct 7, 2026 9:05 AM"
    assert sr.strf(datetime(2026, 10, 17, 0, 5), "%-d %-I:%M") == "17 12:05"
    assert sr.strf(datetime(2026, 10, 17, 12, 5), "%-I:%M") == "12:05"
    assert sr.strf(datetime(2026, 10, 17, 23, 5), "%-I:%M") == "11:05"


@pytest.mark.skipif(sys.platform == "win32", reason="%-I / %-d are the POSIX codes being replaced")
def test_strf_matches_posix():
    t = datetime(2026, 1, 1)
    for i in range(0, 60 * 24 * 40, 97):
        x = t + timedelta(minutes=i)
        for fmt in ("%b %d %-I:%M %p", "%-I:%M", "%a %b %-d, %Y"):
            assert sr.strf(x, fmt) == x.strftime(fmt)


def test_clock_fmt():
    c = sr.Clock("America/Los_Angeles")
    assert c.fmt(datetime(2026, 10, 7, 10, 25, tzinfo=sr.ET)) == "7:25 PT (10:25 ET)"
    assert c.fmt(datetime(2026, 10, 7, 3, 5, tzinfo=sr.ET)) == "Oct 07 12:05 AM PT (3:05 AM ET)"


# ---- 2. no bars inside the opening range

def test_empty_opening_range_is_skipped(tmp_path):
    """RTH-only bars for a futures session (opens 18:00 ET): no opening range, and none invented."""
    rep = run_review(EXAMPLES / "broker-exports" / "ninja.csv", tmp_path)
    pos = rep["positions"][0]
    assert pos["asset"] == "future"
    assert "day open" in pos["levels"]
    assert not [k for k in pos["levels"] if k.startswith("opening range")]
    assert "opening range" not in (tmp_path / "review.md").read_text(encoding="utf-8")


def test_opening_range_still_reported(tmp_path):
    rep = run_review(EXAMPLES / "spy_0dte_fills.csv", tmp_path)
    assert "opening range high (30m)" in rep["positions"][0]["levels"]


# ---- 3 / 7. empty positions, duplicate bars, missing underlying

def test_symbol_filter_with_no_match(tmp_path):
    with pytest.raises(SystemExit) as e:
        run_review(EXAMPLES / "spy_0dte_fills.csv", tmp_path, "--symbol", "QQQ")
    assert "No positions match --symbol QQQ" in str(e.value)


def test_zero_qty_fill_is_ignored(tmp_path):
    f = tmp_path / "fills.csv"
    f.write_text("time,symbol,side,qty,price\n2026-10-07 10:00:00 ET,SPY,BUY,0,775\n"
                 "2026-10-07 10:05:00 ET,SPY,BUY,1,775\n2026-10-07 10:30:00 ET,SPY,SELL,1,776\n")
    fills = sr.load_fills(str(f))
    assert [x.qty for x in fills] == [1, 1]


def test_duplicate_bar_timestamps(tmp_path, capsys):
    f = tmp_path / "bars.csv"
    f.write_text("time,open,high,low,close\n" + "2026-10-07T10:30:00-04:00,1,2,0.5,1.5\n" * 2)
    bars = sr.load_bars(str(f))
    assert len(bars) == 2
    assert bars[0].end - bars[0].start == timedelta(minutes=5)
    assert "repeated timestamp" in capsys.readouterr().err


def test_delta_without_underlying_price():
    inst = sr.parse_instrument("SPY261007C00775000", None, None)
    bars = sr.load_bars(str(EXAMPLES / "spy_5m.csv"))
    sess = sr.SessionSpec(time(9, 30), time(16, 0), False)
    pricer = sr.Pricer(inst, bars, [], None, sess)
    assert pricer.delta(bars[0].start - timedelta(days=1)) is None
    assert 0 < pricer.delta(datetime(2026, 10, 7, 11, 0, tzinfo=sr.ET)) < 1


def test_fills_before_the_first_bar_are_skipped_with_a_note(tmp_path):
    bars = tmp_path / "late.csv"
    rows = (EXAMPLES / "spy_5m.csv").read_text().splitlines()
    bars.write_text("\n".join([rows[0]] + [r for r in rows if r.startswith("2026-10-07T12")]) + "\n")
    sr.main(["--fills", str(EXAMPLES / "spy_0dte_fills.csv"), "--bars", str(bars), "--no-auto-context",
             "--out", str(tmp_path / "out")])
    assert "underlying bars start after the entry" in (tmp_path / "out" / "review.md").read_text(encoding="utf-8")


# ---- 4. a fill that crosses through zero

def test_fill_crossing_zero_is_split():
    fills = [fill("10:00", 1, 2, 10.0), fill("10:30", -1, 5, 11.0, fees=1.0, net=54.0), fill("11:00", 1, 3, 10.5)]
    a, b = sr.build_positions(fills, "stock", None)
    assert (a.side, a.status, [f.qty for f in a.fills]) == (1, "closed", [2, 2])
    assert (b.side, b.status, [f.qty for f in b.fills]) == (-1, "closed", [3, 3])
    assert a.direction == "BULL" and b.direction == "BEAR"
    # fees and net are shared out by quantity, nothing lost
    assert a.fills[1].fees + b.fills[0].fees == pytest.approx(1.0)
    assert a.fills[1].net == pytest.approx(54.0 * 2 / 5)
    assert b.fills[0].net == pytest.approx(54.0 * 3 / 5)
    assert fills[1].qty == 5  # the caller's fill is not modified


def test_fill_crossing_zero_left_open():
    a, b = sr.build_positions([fill("10:00", 1, 2, 10.0), fill("10:30", -1, 5, 11.0)], "stock", None)
    assert (a.status, a.pnl()) == ("closed", pytest.approx(2.0))
    assert (b.status, b.side, b.qty()) == ("open", -1, 3)


def test_flat_and_partial_exits_unchanged():
    fills = [fill("10:00", 1, 2, 10.0), fill("10:10", -1, 1, 11.0), fill("10:20", -1, 1, 11.0),
             fill("10:30", 1, 1, 10.0)]
    a, b = sr.build_positions(fills, "stock", None)
    assert [f.qty for f in a.fills] == [2, 1, 1] and a.status == "closed"
    assert [f.qty for f in b.fills] == [1] and b.status == "open"
    assert all(x is y for x, y in zip(a.fills + b.fills, fills))


# ---- 5. zero-quantity rows in Public JSON

def test_from_json_skips_zero_quantity():
    tx = dict(timestamp="2026-10-07T14:25:21Z", type="TRADE", symbol="SPY", side="BUY", netAmount="-775.00",
              principalAmount="-775.00", description="")
    rows = import_fills.from_json({"transactions": [dict(tx, quantity="0", netAmount="0", principalAmount="0"),
                                                    dict(tx, quantity="1")]}, "ET")
    assert len(rows) == 1
    assert (rows[0]["qty"], rows[0]["price"]) == ("1", "775")


# ---- 6. HOD / LOD as the fallback target

def test_session_extreme_is_a_target_on_the_trigger_side(tmp_path):
    """A bull trigger looks up to the high of day, a bear trigger down to the low of day."""
    rep = run_review(EXAMPLES / "spy_0dte_fills.csv", tmp_path)
    pos = rep["positions"][0]
    bear = [e for e in pos["triggers"] if e["dir"] == "BEAR" and e["trigger"] > pos["lod"]]
    bull = [e for e in pos["triggers"] if e["dir"] == "BULL" and e["trigger"] < pos["hod"]]
    assert bear and bull
    for e in bear:
        assert e["target"] is not None and e["target"] < e["trigger"]
        assert e["magnitude"] is not None or e["target"] >= pos["lod"]  # nothing nearer: the low of day
    for e in bull:
        assert e["target"] is not None and e["target"] > e["trigger"]
        assert e["magnitude"] is not None or e["target"] <= pos["hod"]
    assert any(e["target"] == pos["lod"] for e in bear)
