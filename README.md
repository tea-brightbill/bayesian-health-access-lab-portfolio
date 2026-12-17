# Bayesian Health Access Lab
**SYNTHETIC_DEMO · portfolio v1.0.0**

A reproducible Bayesian data science demonstration using independently fabricated binary outcomes, ordinary and weighted pseudo-posterior logistic inference, numerical integration, hierarchical partial pooling and offline reporting. It illustrates statistical engineering and uncertainty communication, not real health findings.

![Synthetic probability difference intervals](examples/cloud_reference/PD.svg)

*Figure: synthetic posterior medians and central 95% credible intervals (ordinary U) or pseudo-credible interval (weighted W). The target is fictional, fixed and identical across models; probability differences are percentage points.*

## What this project demonstrates
- Deterministic artificial data engineering: 240 records, 4 strata, 24 toy clusters; 8 independent fictional hierarchy groups.
- Low-dimensional tensor-grid Bayesian integration, stable log normalization, exact weighted CDF midpoints, bounded slab refinement, independent numerical checks.
- Ordinary U and mean-one weighted W inference; marginal probabilities, probability difference (PD), probability ratio (PR), conditional odds ratio (OR), prior sensitivity and hierarchical partial pooling.
- Prior and posterior predictive count checks for a single fictional dataset; no empirical calibration claim.
- Portable, dependency-light offline HTML dashboard, six SVG charts and machine-readable artifact manifests.

## Reproduce the example
Use the exact qualified Python, NumPy and SciPy profile for your platform. [Reproducibility instructions](docs/REPRODUCIBILITY.md) include the binary-wheel hash locks and optional fresh-environment setup. From the project root with the environment active:
```bash
python -B -m demo --output demo_output
python -B -m tests.verify demo_output independent_qa.json
```
The output directory must not exist. The generator requires no external data input or network access and never installs packages. Open `demo_output/dashboard.html` in a local browser. The included [offline example dashboard](examples/cloud_reference/dashboard.html) is from the cloud-qualified synthetic run; the HTML browser runtime is not independently certified.

## Synthetic illustration
| Model | PD median (pp) | PR median | Conditional OR median |
|---|---:|---:|---:|
| U (ordinary) | 16.02 | 1.554 | 2.040 |
| W (weighted pseudo) | 13.76 | 1.469 | 1.841 |
| U with tighter prior | 13.50 | 1.441 | 1.799 |
| U with wider prior | 16.99 | 1.594 | 2.124 |

These are rounded medians of separate posterior/grid-point contrasts in the included fictional example, not differences or ratios of marginal medians. See [posterior output](examples/cloud_reference/posterior_summary.csv) for intervals, means and units. Weighting does not establish design-calibrated uncertainty, population generalizability or causal inference.

## Verification
The unchanged synthetic core and locked dependencies were independently qualified on Ubuntu 24.04 and Windows Server 2025 in a single private GitHub-hosted workflow. Three fixed generations per platform passed **330/330 independent verifier checks**, **96/96 within-platform file-hash comparisons**, and **528/528 selected numerical comparisons** across platforms and to the frozen cloud reference. All 11 prescribed exact-match payloads and the final integration grids matched. Peak measured process memory was below 512 MiB on both platforms. This establishes bounded synthetic reproducibility in the tested profiles, not general portability or empirical validity. [Hosted qualification summary](docs/HOSTED_REPRODUCIBILITY.md) documents the evidence and limits; [reproduction instructions](docs/REPRODUCIBILITY.md) support local replication. The standalone portfolio does not expose the private workflow, logs or receipts and has no active public CI workflow.

## Explore
- [Methodology](docs/METHODOLOGY.md) — likelihoods, priors, targets, integration and hierarchy.
- [Architecture and source map](docs/SOURCE_MAP.md) — modules, data lineage, output contract.
- [Reproducibility](docs/REPRODUCIBILITY.md) — environments, commands, testing and file verification.
- [Scientific scope and limitations](docs/LIMITATIONS.md) — appropriate and excluded claims.
- [Visual and BI guide](docs/VISUAL_EVIDENCE.md) — chart interpretation and offline reporting.
- [Qualification architecture](docs/CI_DESIGN.md) — private hosted test design and public reproducibility boundary.
- [Hosted qualification summary](docs/HOSTED_REPRODUCIBILITY.md) — measured results and cross-platform comparisons.
- [Dependency and attribution notes](docs/THIRD_PARTY.md) — observed metadata and boundaries.

**License:** [MIT](LICENSE), covering the demonstration source, documentation and independently generated examples. [Cite this software](CITATION.cff). No empirical data, original research artifacts or historical research code are included. The project illustrates methods on fabricated data, not findings about human health.
