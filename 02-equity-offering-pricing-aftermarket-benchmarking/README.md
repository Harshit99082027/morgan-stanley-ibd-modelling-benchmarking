# Equity Offering Pricing and Aftermarket Benchmarking Analyser

**Data: simulated, labelled as such. No real issuer, deal or employer data. This is a benchmarking exercise, not investment banking deal experience.**

## Question
In simulated equity offerings, how do pricing discount and oversubscription relate to 30-day aftermarket performance, and what does the pricing concession cost the issuer?

## Method
`analysis.py` generates 180 deterministic simulated offerings (81 IPO, 34 FPO, 65 QIP; fixed seed) with issue size, discount to a reference price, oversubscription multiple and sector. The 30-day aftermarket return versus index is generated from discount and log oversubscription plus noise, which lets the analysis test the benchmarking logic end to end. Concession cost is discount multiplied by issue size. Outputs: `offerings.csv`, `summary.json`. Run `python3 analysis.py`.

## Findings (simulated)
- Median discount was 5.6% at 2.7x median oversubscription, and 63.3% of offerings traded above issue at 30 days versus index.
- Discount and aftermarket return correlated at 0.45 in the simulation: offerings priced at an 8% or deeper discount returned a median 5.7% versus index, against -2.4% for discounts under 3%.
- Demand separated outcomes too: the top oversubscription quartile returned a median 5.0% versus index, against 0.0% for the bottom quartile.
- Median discount differed by type (IPO 6.8%, FPO 5.7%, QIP 4.1%), and the median concession cost was Rs 66 crore per offering, so tighter pricing is worth real money if aftermarket risk allows.

## Action and impact
Benchmark discount by offering type first, then read oversubscription quality before final pricing, and show the concession cost in rupees beside the discount percentage. In a live process this supports precedent benchmarking pages and pricing discussion in client presentations.

## Limitations
Aftermarket returns are generated from the same variables being tested, so correlations show the method works, not a market truth. No allocation, lock-in, index composition or liquidity effects.
