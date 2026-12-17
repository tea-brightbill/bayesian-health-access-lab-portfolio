# Reproducibility qualification architecture
**SYNTHETIC_DEMO**

A private, separately controlled GitHub-hosted qualification exercised the unchanged synthetic core with one Linux and one Windows x64 job, followed by an independent cross-platform comparator. See [measured results](HOSTED_REPRODUCIBILITY.md).

- Explicit, one-time manual dispatch; read-only source checkout and no external research data, custom secrets, persistent credentials or publication jobs.
- Two exact interpreter and dependency profiles; binary wheels pinned by SHA-256 in the included lockfiles. A disposable virtual environment for each profile; no cached dependencies, package upgrades, source builds or optional extras.
- Three exclusive output directories per profile, single numerical thread, independent verifier per generation, exact output roster, 16-file manifest verification and 48 within-platform byte comparisons.
- Comparison of the prescribed byte-identical payloads, selected numerical fields under their registered unit-specific tolerances, and final grid decisions. Separate comparisons against the frozen reference.
- Bounded runtime and memory, fail-closed checks and sanitized evidence receipts, reviewed independently against the exact tested inputs.

This document is an architecture summary, not an executable workflow or a public CI result. The private workflow, run logs, receipts and administrative identifiers are intentionally excluded from the standalone repository. The portable generator, verifier and wheel lockfiles are included so readers can reproduce the example without private account access. Public CI would be a separate qualification, not a continuation of the private run.
