# Visual evidence and offline BI
**SYNTHETIC_DEMO**

Open `examples/cloud_reference/dashboard.html` locally for the fixed cloud example. It has six inline SVG figures, a numerical diagnostics table and a rounded posterior results table; links navigate to sections. No remote assets or external report connection. Charts are also standalone files.

| Panel | Reading guide |
|---|---|
| probabilities.svg | Equal-group target, x=0 versus x=1; central interval and median per U/W |
| PD.svg | Probability difference x=1 minus x=0 in percentage points |
| PR.svg | Marginal probability ratio x=1 divided by x=0 |
| conditional_OR.svg | Conditional odds ratio; distinct from PR |
| hierarchy.svg | Filled posterior medians/intervals, open fictional raw rates |
| predictive.svg | Jointly scaled frequency curves for prior and U posterior predictive counts; dashed synthetic observed count |

Teal denotes ordinary posterior and amber weighted pseudo-posterior in contrast plots; W intervals are not design-calibrated. Prior sensitivity panels use independent slope SDs 0.5 and 2. Axes and units are stated next to data. See exact CSV for full precision and labels. Numerical grid refinement is numerical QA, not MCMC diagnostics.

Six cloud SVGs were rasterized and inspected and the independent verifier checks exact embedded markup, labels, table binding and three contrast forests' coordinate binding. Windows passed static content verification. HTML runtime is not certified; no claim of native BI deployment or accessibility/runtime acceptance.
