# Investment Banking Modelling and Benchmarking

Three simulated modelling and benchmarking projects relevant to investment banking analyst work: acquisition accretion and pro forma leverage, equity offering pricing benchmarks, and debt capacity with refinancing maturity walls.

**All data is simulated and labelled as such. No real company, deal or employer data, and no claim of investment banking deal experience.**

Proposed GitHub repository name: `morgan-stanley-ibd-modelling-benchmarking` (repository not yet created; create empty public repository in signed-in Chrome first, then push this folder).

1. `01-acquisition-accretion-synergy-proforma-leverage` - 240 simulated acquisition scenarios, EPS accretion, break-even synergy, pro forma leverage.
2. `02-equity-offering-pricing-aftermarket-benchmarking` - 180 simulated IPO, FPO and QIP offerings, discount, oversubscription, aftermarket return, concession cost.
3. `03-debt-capacity-refinancing-maturity-wall` - 160 simulated issuers, leverage and coverage debt capacity, maturity wall, refinancing sensitivity.

Each folder has `analysis.py` (deterministic, fixed seed), a README with findings, and generated CSV and JSON outputs. Run `python3 analysis.py` inside a folder to reproduce its numbers.
