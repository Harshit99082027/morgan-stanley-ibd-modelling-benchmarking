"""Simulated debt capacity and refinancing maturity wall planner.

All issuers are simulated in-script with a fixed seed. No real company, deal
or employer data is used. This is a capital structure exercise, not deal
experience.

Method:
- 160 simulated issuers with EBITDA, existing debt, blended interest rate and
  a maturity profile split across years 1 to 5 and beyond.
- Incremental debt capacity is the lower of a leverage cap (3.5x EBITDA) and
  a coverage cap (EBITDA / interest at least 3.0x at an 8.75% marginal rate),
  less existing debt, floored at zero. The binding constraint is recorded.
- Maturity wall is debt maturing within two years as a share of total debt.
- Refinancing sensitivity reprices debt maturing within two years at
  +150 bps and expresses the extra annual interest as % of EBITDA.
"""
import csv
import json
import math
import os
import random
import statistics

SEED = 20261227
N = 160
MAX_LEVERAGE = 3.5
MIN_COVERAGE = 3.0
MARGINAL_RATE = 0.0875
REFI_SHOCK_BPS = 150


def simulate():
    rng = random.Random(SEED)
    rows = []
    for i in range(1, N + 1):
        ebitda = round(rng.lognormvariate(math.log(900), 0.8), 1)  # Rs crore
        leverage = max(0.4, rng.gauss(2.4, 1.1))
        debt = ebitda * leverage
        blended_rate = rng.uniform(0.07, 0.105)
        # Maturity weights across Y1..Y5 and beyond, front-loaded for some.
        front_load = rng.uniform(0.5, 2.2)
        weights = [rng.random() * front_load, rng.random() * front_load,
                   rng.random(), rng.random(), rng.random(), rng.random() * 1.4]
        total_w = sum(weights)
        maturities = [debt * w / total_w for w in weights]
        due_2y = maturities[0] + maturities[1]

        leverage_capacity = MAX_LEVERAGE * ebitda
        # Coverage cap: total interest at marginal rate on incremental debt
        # plus existing interest must stay at or below EBITDA / MIN_COVERAGE.
        existing_interest = debt * blended_rate
        max_total_interest = ebitda / MIN_COVERAGE
        coverage_capacity = debt + max(
            0.0, (max_total_interest - existing_interest) / MARGINAL_RATE)
        capacity = min(leverage_capacity, coverage_capacity)
        headroom = max(0.0, capacity - debt)
        binding = "leverage" if leverage_capacity <= coverage_capacity else "coverage"
        extra_interest = due_2y * REFI_SHOCK_BPS / 10000

        rows.append({
            "issuer": i,
            "ebitda_cr": ebitda,
            "debt_cr": round(debt, 1),
            "leverage_x": round(leverage, 2),
            "blended_rate_pct": round(blended_rate * 100, 2),
            "interest_coverage_x": round(ebitda / existing_interest, 2),
            "due_within_2y_cr": round(due_2y, 1),
            "due_within_2y_share_pct": round(100 * due_2y / debt, 1),
            "debt_capacity_cr": round(capacity, 1),
            "incremental_headroom_cr": round(headroom, 1),
            "headroom_x_ebitda": round(headroom / ebitda, 2),
            "binding_constraint": binding,
            "refi_extra_interest_cr": round(extra_interest, 1),
            "refi_extra_interest_pct_ebitda": round(100 * extra_interest / ebitda, 2),
        })
    return rows


def summarise(rows):
    headroom_x = [r["headroom_x_ebitda"] for r in rows]
    wall = [r["due_within_2y_share_pct"] for r in rows]
    refi = [r["refi_extra_interest_pct_ebitda"] for r in rows]
    no_headroom = [r for r in rows if r["incremental_headroom_cr"] <= 0]
    coverage_bound = [r for r in rows if r["binding_constraint"] == "coverage"]
    heavy_wall = [r for r in rows if r["due_within_2y_share_pct"] >= 40]
    return {
        "issuers": len(rows),
        "median_leverage_x": round(
            statistics.median([r["leverage_x"] for r in rows]), 1),
        "median_headroom_x_ebitda": round(statistics.median(headroom_x), 2),
        "no_headroom_share_pct": round(100 * len(no_headroom) / len(rows), 1),
        "coverage_bound_share_pct": round(
            100 * len(coverage_bound) / len(rows), 1),
        "median_due_within_2y_share_pct": round(statistics.median(wall), 1),
        "wall_at_least_40pct_share_pct": round(
            100 * len(heavy_wall) / len(rows), 1),
        "median_refi_extra_interest_pct_ebitda": round(
            statistics.median(refi), 2),
        "heavy_wall_median_refi_pct_ebitda": round(
            statistics.median(
                [r["refi_extra_interest_pct_ebitda"] for r in heavy_wall]), 2),
        "median_interest_coverage_x": round(
            statistics.median([r["interest_coverage_x"] for r in rows]), 1),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    rows = simulate()
    summary = summarise(rows)
    with open(os.path.join(here, "issuers.csv"), "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    with open(os.path.join(here, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))
