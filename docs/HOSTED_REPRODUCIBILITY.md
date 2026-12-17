# Hosted synthetic reproducibility — verified qualification summary
**SYNTHETIC_DEMO · 17 December 2026**

A single private GitHub-hosted qualification of the unchanged demonstration core and exact dependency profiles completed successfully. The original qualification repository and its complete evidence remain private. The following is a sanitized summary of independently verified synthetic test results, not a claim that this standalone portfolio repository has executed public CI.

| Measurement | Linux (ubuntu-24.04) | Windows (windows-2025) |
|---|---:|---:|
| CPython x64 | 3.12.16 | 3.13.17 |
| NumPy | 2.3.5 | 2.5.5 |
| SciPy | 1.17.0 | 1.18.1 |
| Fixed synthetic generations | 3 | 3 |
| Independent verifier checks (55/run) | 165/165 | 165/165 |
| Pairwise file hashes (16 files × 3 pairs) | 48/48 | 48/48 |
| Qualification runtime (seconds) | 64.424 | 79.838 |
| Peak measured module process memory (MiB) | 468.08 | 440.20 |

Total hosted workflow wall time: 2 minutes, 6 seconds. Comparator job and both platform jobs passed; fresh installations used precisely the included hash-locked binary wheels.

| Comparison | Identical artifact bytes (of 16) | Selected numeric fields within original tolerance | Final grids |
|---|---:|---:|---|
| Linux vs. Windows | 11 | 176/176 | Match |
| Frozen cloud reference vs. Linux | 12 | 176/176 | Match |
| Frozen cloud reference vs. Windows | 11 | 176/176 | Match |

Across comparisons, all 11 prescribed exact-match payloads matched. The selected numerical fields passed the prespecified unit-specific tolerances; total 528/528. The distinct serialized summaries and environment manifests do not imply full bitwise identity. The largest observed absolute discrepancy relative to its registered tolerance was less than 3.3 × 10⁻¹³. This is an engineering agreement measure, not a scientific effect size.

Independent review authenticated all three job receipts and three complete artifact archives, including the two 16-file synthetic reference sets, and recalculated the three numerical comparisons and manifest hashes without rerunning the statistical generator. The preserved historical records are kept separate from the standalone portfolio; they include no empirical experiment in this qualification.

See [reproduction instructions](REPRODUCIBILITY.md), [qualification architecture](CI_DESIGN.md) and [limitations](LIMITATIONS.md). These results apply only to the declared synthetic design, models, seeds, dependency profiles, numerical thresholds and tested environment. No claim of public CI, future runner availability, general design calibration, MCMC, real health inference, survey-design calibrated uncertainty, browser-runtime certification or empirical reproducibility follows.
