"""Simulated equity offering pricing and aftermarket benchmarking analyser.

All offerings are simulated in-script with a fixed seed. No real issuer, deal
or employer data is used. This is a benchmarking exercise, not deal experience.

Method:
- 180 simulated offerings (IPO / FPO / QIP) with issue size, pricing discount
  to a reference price, oversubscription multiple and sector.
- 30-day aftermarket return versus index is generated from the discount and
  log oversubscription plus noise, so the analysis can test whether pricing
  concession and demand predict aftermarket performance in the simulation.
- Pricing concession cost is discount x issue size, the value left on the
  table versus pricing at the reference price.
"""
import csv
import json
import math
import os
import random
import statistics

SEED = 20261226
N = 180
TYPES = ["IPO", "FPO", "QIP"]
SECTORS = ["Financials", "Healthcare", "Consumer", "Industrials", "Technology"]


def pearson(xs, ys):
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den


def simulate():
    rng = random.Random(SEED)
    rows = []
    for i in range(1, N + 1):
        offer_type = rng.choices(TYPES, weights=[0.45, 0.2, 0.35])[0]
        sector = rng.choice(SECTORS)
        size_cr = round(rng.lognormvariate(math.log(1400), 0.75), 1)
        base_discount = {"IPO": 6.5, "FPO": 4.5, "QIP": 3.5}[offer_type]
        discount_pct = max(0.5, rng.gauss(base_discount, 2.4))
        oversubscription = max(0.8, rng.lognormvariate(math.log(2.6), 0.65))
        aftermarket_pct = (
            0.85 * (discount_pct - 5.0)
            + 2.1 * math.log(oversubscription)
            + rng.gauss(0, 5.5)
        )
        rows.append({
            "offering": i,
            "type": offer_type,
            "sector": sector,
            "issue_size_cr": size_cr,
            "discount_pct": round(discount_pct, 2),
            "oversubscription_x": round(oversubscription, 2),
            "aftermarket_30d_vs_index_pct": round(aftermarket_pct, 2),
            "concession_cost_cr": round(size_cr * discount_pct / 100, 1),
        })
    return rows


def summarise(rows):
    discounts = [r["discount_pct"] for r in rows]
    returns = [r["aftermarket_30d_vs_index_pct"] for r in rows]
    overs = sorted(r["oversubscription_x"] for r in rows)
    q1, q3 = overs[len(overs) // 4], overs[3 * len(overs) // 4]
    top_q = [r for r in rows if r["oversubscription_x"] >= q3]
    bottom_q = [r for r in rows if r["oversubscription_x"] <= q1]
    by_type = {}
    for t in TYPES:
        subset = [r for r in rows if r["type"] == t]
        by_type[t] = {
            "count": len(subset),
            "median_discount_pct": round(
                statistics.median([r["discount_pct"] for r in subset]), 1),
            "median_aftermarket_pct": round(
                statistics.median(
                    [r["aftermarket_30d_vs_index_pct"] for r in subset]), 1),
        }
    deep = [r for r in rows if r["discount_pct"] >= 8]
    tight = [r for r in rows if r["discount_pct"] < 3]
    return {
        "offerings": len(rows),
        "median_discount_pct": round(statistics.median(discounts), 1),
        "median_oversubscription_x": round(
            statistics.median([r["oversubscription_x"] for r in rows]), 1),
        "above_issue_at_30d_share_pct": round(
            100 * sum(r > 0 for r in returns) / len(returns), 1),
        "discount_return_correlation": round(pearson(discounts, returns), 2),
        "top_oversubscription_quartile_median_return_pct": round(
            statistics.median(
                [r["aftermarket_30d_vs_index_pct"] for r in top_q]), 1),
        "bottom_oversubscription_quartile_median_return_pct": round(
            statistics.median(
                [r["aftermarket_30d_vs_index_pct"] for r in bottom_q]), 1),
        "deep_discount_median_return_pct": round(
            statistics.median(
                [r["aftermarket_30d_vs_index_pct"] for r in deep]), 1),
        "tight_discount_median_return_pct": round(
            statistics.median(
                [r["aftermarket_30d_vs_index_pct"] for r in tight]), 1),
        "total_concession_cost_cr": round(
            sum(r["concession_cost_cr"] for r in rows), 0),
        "median_concession_cost_cr": round(
            statistics.median([r["concession_cost_cr"] for r in rows]), 0),
        "by_type": by_type,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    rows = simulate()
    summary = summarise(rows)
    with open(os.path.join(here, "offerings.csv"), "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    with open(os.path.join(here, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))
