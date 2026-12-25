"""Simulated acquisition accretion, synergy break-even and pro forma leverage model.

All inputs are simulated in-script with a fixed seed. No real company, deal or
employer data is used. This is a modelling exercise, not deal experience.

Method (year 1, Rs crore unless stated):
- Acquirer: 480m shares, EPS Rs 38, share price Rs 620, EBITDA Rs 5,200 cr,
  net debt Rs 10,400 cr (2.0x EBITDA).
- Target per scenario: revenue, EBITDA margin, net income margin, offer P/E,
  financing mix (debt / stock / cash), run-rate synergy as % of target revenue
  phased at 60% in year 1, target net debt at 1.5x its EBITDA.
- Pro forma net income adds target earnings and after-tax phased synergies,
  less after-tax interest on new debt (8.5%) and foregone interest on cash
  used (5.0%); tax 25%. New shares are issued at the acquirer share price.
- Break-even synergy is the full run-rate pre-tax synergy (% of target
  revenue) that makes year-1 EPS exactly neutral.
- Pro forma leverage is pro forma net debt over pro forma EBITDA (including
  phased synergies).
"""
import csv
import json
import os
import random
import statistics

SEED = 20261225
N = 240
ACQ_SHARES_M = 480.0
ACQ_EPS = 38.0
ACQ_PRICE = 620.0
ACQ_EBITDA = 5200.0
ACQ_NET_DEBT = 10400.0
TAX = 0.25
DEBT_RATE = 0.085
CASH_RATE = 0.05
PHASE_IN = 0.60


def simulate():
    rng = random.Random(SEED)
    acq_ni = ACQ_EPS * ACQ_SHARES_M / 10.0  # Rs crore (EPS x shares in m / 10)
    rows = []
    for i in range(1, N + 1):
        revenue = rng.uniform(1800, 6500)
        ebitda_margin = rng.uniform(0.12, 0.26)
        ni_margin = rng.uniform(0.05, 0.14)
        offer_pe = rng.uniform(16, 32)
        debt_frac = rng.uniform(0.0, 0.7)
        stock_frac = rng.uniform(0.0, max(0.0, 0.9 - debt_frac))
        cash_frac = 1.0 - debt_frac - stock_frac
        synergy_pct_rev = rng.uniform(0.0, 0.06)

        target_ebitda = revenue * ebitda_margin
        target_ni = revenue * ni_margin
        equity_value = target_ni * offer_pe
        new_debt = equity_value * debt_frac
        cash_used = equity_value * cash_frac
        stock_consideration = equity_value * stock_frac
        new_shares_m = stock_consideration * 10.0 / ACQ_PRICE
        target_net_debt = 1.5 * target_ebitda

        synergy_pretax_y1 = synergy_pct_rev * revenue * PHASE_IN
        financing_cost_after_tax = (
            new_debt * DEBT_RATE + cash_used * CASH_RATE
        ) * (1 - TAX)
        pf_ni = (
            acq_ni + target_ni + synergy_pretax_y1 * (1 - TAX)
            - financing_cost_after_tax
        )
        pf_shares_m = ACQ_SHARES_M + new_shares_m
        pf_eps = pf_ni * 10.0 / pf_shares_m
        accretion_pct = (pf_eps / ACQ_EPS - 1) * 100

        pf_net_debt = ACQ_NET_DEBT + new_debt + cash_used + target_net_debt
        pf_ebitda = ACQ_EBITDA + target_ebitda + synergy_pretax_y1
        pf_leverage = pf_net_debt / pf_ebitda

        # Break-even: synergy after tax needed for EPS neutrality in year 1.
        ni_needed = ACQ_EPS * pf_shares_m / 10.0
        synergy_after_tax_needed = ni_needed - (
            acq_ni + target_ni - financing_cost_after_tax
        )
        breakeven_synergy_pct_rev = (
            synergy_after_tax_needed / (1 - TAX) / PHASE_IN / revenue * 100
        )

        rows.append({
            "scenario": i,
            "target_revenue_cr": round(revenue, 1),
            "target_ebitda_margin_pct": round(ebitda_margin * 100, 2),
            "offer_pe_x": round(offer_pe, 2),
            "debt_frac_pct": round(debt_frac * 100, 1),
            "stock_frac_pct": round(stock_frac * 100, 1),
            "cash_frac_pct": round(cash_frac * 100, 1),
            "synergy_pct_revenue": round(synergy_pct_rev * 100, 2),
            "equity_value_cr": round(equity_value, 1),
            "eps_accretion_pct": round(accretion_pct, 2),
            "pro_forma_leverage_x": round(pf_leverage, 3),
            "breakeven_synergy_pct_revenue": round(breakeven_synergy_pct_rev, 2),
        })
    return rows


def summarise(rows):
    acc = [r["eps_accretion_pct"] for r in rows]
    lev = [r["pro_forma_leverage_x"] for r in rows]
    be = [r["breakeven_synergy_pct_revenue"] for r in rows]
    high_pe = [r for r in rows if r["offer_pe_x"] >= 26]
    low_pe = [r for r in rows if r["offer_pe_x"] < 20]
    debt_heavy = [r for r in rows if r["debt_frac_pct"] >= 50]
    stock_heavy = [r for r in rows if r["stock_frac_pct"] >= 40]
    return {
        "scenarios": len(rows),
        "accretive_share_pct": round(100 * sum(a > 0 for a in acc) / len(acc), 1),
        "median_accretion_pct": round(statistics.median(acc), 1),
        "median_breakeven_synergy_pct_revenue": round(statistics.median(be), 1),
        "breakeven_above_4pct_share_pct": round(
            100 * sum(b > 4 for b in be) / len(be), 1),
        "median_pro_forma_leverage_x": round(statistics.median(lev), 2),
        "leverage_above_3_5x_share_pct": round(
            100 * sum(x > 3.5 for x in lev) / len(lev), 1),
        "high_pe_median_accretion_pct": round(
            statistics.median([r["eps_accretion_pct"] for r in high_pe]), 1),
        "low_pe_median_accretion_pct": round(
            statistics.median([r["eps_accretion_pct"] for r in low_pe]), 1),
        "debt_heavy_median_accretion_pct": round(
            statistics.median([r["eps_accretion_pct"] for r in debt_heavy]), 1),
        "stock_heavy_median_accretion_pct": round(
            statistics.median([r["eps_accretion_pct"] for r in stock_heavy]), 1),
        "debt_heavy_median_leverage_x": round(
            statistics.median([r["pro_forma_leverage_x"] for r in debt_heavy]), 2),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    rows = simulate()
    summary = summarise(rows)
    with open(os.path.join(here, "scenarios.csv"), "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    with open(os.path.join(here, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))
