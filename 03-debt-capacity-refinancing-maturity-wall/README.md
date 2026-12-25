# Debt Capacity and Refinancing Maturity Wall Planner

**Data: simulated, labelled as such. No real company, deal or employer data. This is a capital structure exercise, not investment banking deal experience.**

## Question
For simulated issuers, how much incremental debt fits inside leverage and coverage limits, which constraint binds, and how exposed is each issuer to refinancing maturities falling due within two years?

## Method
`analysis.py` generates 160 deterministic simulated issuers (fixed seed) with EBITDA, existing debt, blended interest rate and a maturity profile across years 1 to 5 and beyond. Incremental capacity is the lower of a 3.5x leverage cap and a 3.0x interest coverage floor at an 8.75% marginal rate, less existing debt. The maturity wall is debt due within two years as a share of total debt. Refinancing sensitivity reprices that debt at +150 bps. Outputs: `issuers.csv`, `summary.json`. Run `python3 analysis.py`.

## Findings (simulated)
- Median leverage was 2.6x EBITDA with median incremental headroom of 0.92x EBITDA, yet 20.0% of issuers had no headroom at all under the two caps.
- The coverage floor, not the leverage cap, was the binding constraint for 11.2% of issuers, so a leverage-only capacity number overstates what those issuers can raise.
- Median debt due within two years was 36.0% of total debt, and 38.1% of issuers had at least 40% falling due in that window.
- Repricing two-year maturities at +150 bps cost a median 1.31% of EBITDA in extra annual interest, rising to 1.98% of EBITDA for issuers with a 40% or heavier maturity wall.

## Action and impact
Quote capacity as the lower of the leverage and coverage limits, name the binding constraint, and start refinancing discussion where the two-year wall is heaviest. In a live process this supports capital structure pages and financing memoranda.

## Limitations
Caps are illustrative policy choices, not rating agency criteria. No cash balances, covenants, amortisation, security or market access differences between issuers.
