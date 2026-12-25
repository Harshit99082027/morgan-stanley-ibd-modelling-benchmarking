# Acquisition Accretion, Synergy Break-Even and Pro Forma Leverage Model

**Data: simulated, labelled as such. No real company, deal or employer data. This is a modelling exercise, not investment banking deal experience.**

## Question
In a simulated acquisition, what synergy level makes year-1 EPS neutral, and how do offer price and financing mix change accretion and pro forma leverage?

## Method
`analysis.py` generates 240 deterministic scenarios (fixed seed) for one simulated acquirer (480m shares, EPS Rs 38, price Rs 620, EBITDA Rs 5,200 crore, net debt 2.0x EBITDA) buying targets of varying revenue, margins, offer P/E (16x to 32x) and debt, stock and cash financing mix. Year-1 pro forma EPS includes target earnings, phased synergies (60% of run-rate, taxed at 25%), after-tax interest on new debt at 8.5% and foregone interest on cash at 5.0%. Break-even synergy is solved exactly for EPS neutrality. Pro forma leverage is pro forma net debt over pro forma EBITDA. Outputs: `scenarios.csv`, `summary.json`. Run `python3 analysis.py`.

## Findings (simulated)
- Only 36.7% of 240 scenarios were EPS accretive in year 1; median accretion was -2.2%.
- Median break-even synergy was 5.8% of target revenue on a full run-rate basis, and 58.8% of scenarios needed more than 4% of target revenue, a demanding synergy case to underwrite.
- Price discipline dominated: median accretion was 3.0% below a 20x offer P/E against -6.6% at 26x or above.
- Median pro forma leverage was 2.95x, with 21.7% of scenarios above 3.5x, so financing mix has to be set against a leverage ceiling, not only against EPS.

## Action and impact
Screen price first, then solve for break-even synergy and test it against identifiable cost and revenue actions before debating financing mix. In a live process this template would support valuation sensitivity pages and capital structure discussion in client presentations and memoranda.

## Limitations
Single-year EPS accretion only; no purchase price allocation, fees, working capital, tax structuring or share price reaction. Simulated inputs, so levels are illustrative and the sensitivities are the point.
