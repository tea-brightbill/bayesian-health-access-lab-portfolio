# Reproducibility and dependencies
**SYNTHETIC_DEMO**

## Qualified profiles

| | Linux x64 | Windows x64 |
|---|---|---|
| Tested hosted runner label | ubuntu-24.04 | windows-2025 |
| CPython | 3.12.16 | 3.13.17 |
| NumPy | 2.3.5 | 2.5.5 |
| SciPy | 1.17.0 | 1.18.1 |
| Exact wheel lock | [requirements-linux.lock](../requirements-linux.lock) | [requirements-windows.lock](../requirements-windows.lock) |

Fresh binary-wheel installation, interpreter versions, dependency check and exact runtime package roster passed in the private hosted run. The plain requirements TXT files are observed version records; the hash lockfiles are the exact two-wheel profiles for the listed architectures and CPython versions. Other operating systems, architectures, Python builds, wheels and future availability are not covered. The runner images are moving images, not fully immutable environments.

## Reproduce locally

If you already have an isolated environment with the exact versions, skip the setup. Otherwise, using an existing **exact x64 CPython interpreter for your platform**, create a new disposable environment and install only the two approved wheels from the official index. These commands are instructions for an optional reader-controlled installation, not code executed by the demo. Check the interpreter version before creating the environment. The lockfiles reject unlisted wheels or changed hashes. No project package installation is needed.

**Linux shell**
```bash
python --version  # must be 3.12.16
python -m venv .venv
.venv/bin/python -m pip --isolated --disable-pip-version-check install --no-cache-dir --only-binary=:all: --require-hashes --no-deps --index-url https://pypi.org/simple -r requirements-linux.lock
.venv/bin/python -m pip --isolated check
source .venv/bin/activate
```

**Windows PowerShell**
```powershell
python --version  # must be 3.13.17
python -m venv .venv
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --no-cache-dir --only-binary=:all: --require-hashes --no-deps --index-url https://pypi.org/simple -r requirements-windows.lock
.\.venv\Scripts\python.exe -m pip --isolated check
```

On Windows, if activation is unavailable, use `.\.venv\Scripts\python.exe` instead of `python` in the following commands. Verify Python, NumPy and SciPy:
```text
python -c "import sys,numpy,scipy; print(sys.version.split()[0],numpy.__version__,scipy.__version__)"
```

Match the hosted thread and runtime settings before both generation and verification:

Linux:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
```

Windows PowerShell:

```powershell
$env:OPENBLAS_NUM_THREADS='1'; $env:OMP_NUM_THREADS='1'; $env:MKL_NUM_THREADS='1'
$env:NUMEXPR_NUM_THREADS='1'; $env:BLIS_NUM_THREADS='1'; $env:VECLIB_MAXIMUM_THREADS='1'
$env:PYTHONHASHSEED='0'; $env:PYTHONDONTWRITEBYTECODE='1'
```

Use the CLI from the repository root (output directories must not exist):
```bash
python -B -m demo --output synthetic_run_1
python -B -m tests.verify synthetic_run_1 synthetic_qa_1.json
python -B -m demo --output synthetic_run_2
python -B -m tests.verify synthetic_run_2 synthetic_qa_2.json
python -B -m demo --output synthetic_run_3
python -B -m tests.verify synthetic_run_3 synthetic_qa_3.json
```

Each verifier should report 55/55 checks. The generated manifest lists each of the 15 payloads; each run contains 16 files including the manifest itself. For the same qualified environment, compare all 16 files across all three run pairs. For different platform profiles, apply the registered numerical tolerances rather than require all serialized bytes to match. The CLI sets four of these thread controls before importing the numerical stack; set all six explicitly for the generator and verifier to match the hosted profile. Ensure at least 2 GiB available RAM and 2 GiB free temporary disk; the private hosted measurement was below 512 MiB peak per measured module process, not a universal resource guarantee.

Portfolio version 1.0.0 refers to the standalone distribution and citation; the internal module version marker 0.1.0 is retained unchanged from the qualified core. The included `examples/cloud_reference` is a previously verified synthetic reference; review it with the verifier using a new result path. The included HTML report can be opened locally; browser-runtime and accessibility certification are not claimed. Scientific defaults are in `demo/config.py`; `config.json` is descriptive. There are no external data paths or hidden external data inputs.

## Registered numerical comparison

The two initial qualified environments matched 11/16 artifact hashes and all 176 selected numerical fields. The later hosted qualification repeated the selected-field comparison across platforms and against the frozen cloud reference on both platforms, passing 528/528 fields in total. All final integration grid choices matched.

| Field class | Comparisons per comparison | Registered absolute tolerance |
|---|---:|---:|
| Posterior log-odds means | 12 | 0.04 |
| Posterior log-odds quantiles | 36 | 0.04 |
| Posterior probability means | 8 | 0.005 |
| Posterior probability quantiles | 24 | 0.04 |
| Posterior PD means (percentage points) | 4 | 0.5 |
| Posterior PD quantiles (percentage points) | 12 | 4 |
| Posterior ratio means | 8 | 0.04 |
| Posterior ratio quantiles | 24 | 0.04 |
| Hierarchy probabilities | 48 | 0.005 |

See [hosted qualification results](HOSTED_REPRODUCIBILITY.md) and [scientific limitations](LIMITATIONS.md). This is selected numerical agreement on an independently fabricated example, not empirical replication, design calibration, clinical validation or general cross-platform identity. No active public CI workflow or public CI result is claimed.
