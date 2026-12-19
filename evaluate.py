#!/usr/bin/env python3
"""Recompute the Kickoff Report prediction record from the CSV.

Usage:
    python3 evaluate.py [path/to/predictions.csv]

Prints the hit rate, the ranked probability score (RPS), the always-home and
one-in-three baselines, the exact-score rate and the calibration table. Every
number comes from the CSV rows; nothing is hardcoded. Only the standard library
is used, so it runs anywhere with Python 3.8+.
"""
import csv
import sys
from collections import defaultdict


def rps(p_home, p_draw, outcome):
    """Ranked probability score for (home, draw, away); 0 is perfect."""
    y_home = 1.0 if outcome == "H" else 0.0
    y_draw = 1.0 if outcome == "D" else 0.0
    c1 = p_home - y_home
    c2 = (p_home + p_draw) - (y_home + y_draw)
    return (c1 * c1 + c2 * c2) / 2.0


def evaluate(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise SystemExit("no rows in %s" % path)

    n = len(rows)
    hits = sum(1 for r in rows if r["correct"] == "1")
    home_wins = sum(1 for r in rows if r["result_90"] == "H")
    model_rps = sum(
        rps(float(r["p_home"]), float(r["p_draw"]), r["result_90"]) for r in rows
    ) / n
    no_skill_rps = sum(
        rps(1.0 / 3, 1.0 / 3, r["result_90"]) for r in rows
    ) / n

    exact_n = exact_hits = 0
    for r in rows:
        if r["predicted_home_goals"] == "" or r.get("ended") != "regular":
            continue
        exact_n += 1
        if (
            r["predicted_home_goals"] == r["home_goals"]
            and r["predicted_away_goals"] == r["away_goals"]
        ):
            exact_hits += 1

    bins = defaultdict(lambda: [0, 0.0, 0])
    for r in rows:
        probs = {
            "H": float(r["p_home"]),
            "D": float(r["p_draw"]),
            "A": float(r["p_away"]),
        }
        fav = probs[r["pick"]]
        lo = min(90, int(fav * 10) * 10)
        b = bins[lo]
        b[0] += 1
        b[1] += fav
        b[2] += 1 if r["correct"] == "1" else 0

    print("file: %s" % path)
    print("rows: %d (%s to %s)" % (n, min(r["date"] for r in rows), max(r["date"] for r in rows)))
    print("competitions: %d" % len({r["competition"] for r in rows}))
    print("hit rate: %.1f%% (%d of %d)" % (100.0 * hits / n, hits, n))
    print("always home: %.1f%% (%d of %d)" % (100.0 * home_wins / n, home_wins, n))
    print("RPS: %.4f" % model_rps)
    print("one-in-three RPS: %.4f" % no_skill_rps)
    if exact_n:
        print("exact score: %.1f%% (%d of %d normal-time rows)" % (100.0 * exact_hits / exact_n, exact_hits, exact_n))
    print("calibration:")
    print("  chance bin  n    stated   observed")
    for lo in sorted(bins):
        bn, stated_sum, wins = bins[lo]
        print(
            "  %d-%d%%    %4d  %5.1f%%  %5.1f%%"
            % (lo, lo + 10, bn, 100.0 * stated_sum / bn, 100.0 * wins / bn)
        )


if __name__ == "__main__":
    evaluate(sys.argv[1] if len(sys.argv) > 1 else "data/predictions-2026-12-18.csv")
