# Architecture, provenance and output contract
**SYNTHETIC_DEMO**

```mermaid
flowchart TD
    A["Fixed PCG64 seeds + fabricated DGP"] --> B["Synthetic rows + groups"]
    B --> C["Schema and roster validation"]
    C --> D["Ordinary & weighted four-cell likelihoods"]
    C --> E["Eight-group beta-binomial hierarchy"]
    D --> F["Grid / slab integration and numerical checks"]
    F --> G["Standardized contrasts & predictive counts"]
    E --> H["Mixture summaries and independent quadrature"]
    G --> I["CSV / JSON / six SVGs / offline HTML"]
    H --> I
    I --> J["Independent QA + artifact manifest"]
```

All sources are freshly generated synthetic software and toy data. No private model, dataset, notebook, dashboard artifact or code is reused.

| Path | Responsibility |
|---|---|
| `demo/config.py`, `config.json` | Actual constants and descriptive contract snapshot; config.json is not a runtime override |
| `demo/synthetic_data.py` | Fixed fictional generator and independent group data |
| `demo/validation.py` | Reject malformed rosters, labels and values |
| `demo/modeling.py`, `refinement.py`, `diagnostics.py` | Stable grid likelihood, bounded slab integration, quantiles, independent CDF |
| `demo/standardization.py` | Common fixed equal-group target and contrasts |
| `demo/hierarchy.py` | Fixed-concentration beta mixture and adaptive reference |
| `demo/predictive.py`, `sensitivity.py` | Predictive counts and artificial missingness fixture |
| `demo/pipeline.py`, `demo/__main__.py` | Isolated output directory, BOM-free UTF-8, manifest |
| `demo/visualization.py` | Local SVG and HTML, no network resources |
| `tests/verify.py` | Independent reference, structure, binding and artifact checks |

## Output grain
| Output | Rows / scope |
|---|---|
| synthetic_rows.csv | 240 fictional binary records; artificial ID, stratum, cluster, exposure, group, weight, outcome |
| synthetic_groups.csv | 8 fictional group records, n and successes |
| sufficient_statistics.csv | 16 model/exposure/group records (fractional W cells) |
| posterior_summary.csv | 32 model/estimand rows, means, medians, central 95% limits, units |
| hierarchical_summary.csv | 8 groups, raw, partial-pooled intervals and independent reference mean |
| predictive.csv | 482 distribution/count rows; 2,000 draws each for prior and ordinary posterior |
| numerical_diagnostics.json | Registered grid and hierarchy comparisons |
| missingness_fixture.json | Explicit toy denominator and rejection status |
| six SVGs and dashboard.html | Static scientific figures and exact rounded results table |
| artifact_manifest.json | 15 generated payload sizes and SHA-256 digests plus actual runtime versions |

The examples contain one verified cloud run, not any private empirical outputs. The manifest excludes itself. The repository file inventory is separate from the generated output manifest. The private hosted qualification is summarized in [HOSTED_REPRODUCIBILITY.md](HOSTED_REPRODUCIBILITY.md); private execution code, logs and evidence archives are not part of this standalone project.
