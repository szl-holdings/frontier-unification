# frontier-unification

The SZL estate unification program: Python + Lean4/mathlib + Rust + CoFFEE (materials), one vertical, push the frontier.

## Scope and data boundary

The repository covers verified materials science with CoFFEE defect physics, Rust verified numerics, and Lean formal guarantees. The excerpt does not establish that the repository is not a clinical tool or synthetic-only; patient-data and PHI handling are also UNKNOWN.

## Mission
Verified materials science: CoFFEE defect physics + Rust verified numerics + Lean formal guarantees, under the estate receipt doctrine (append-only ledger, publish-then-readback, no manufactured green).

SZL's COFFEE DSL in szl-verified-frontier (Composition Of Fluids, Films, Elements and Environments) is unrelated to qtm-iisc/CoFFEE; no endorsement by the Indian Institute of Science or the CoFFEE authors is implied.

## Tracks
1. lean/ - formalize correction-scheme statements against mathlib
2. rust/ - verified numerical kernels (std-verification campaign method, arxiv 2606.17374)
3. python/ - harness + eval + reproduction pipeline (CoFFEE, arxiv 1705.01491)
4. docs/SPEC.md - the full technical spec
5. PROGRAM.json - the master handoff summary

## Doctrine
Every claim a published, readback-verified receipt. LICENSE audits before absorbing external code. Merge-if-green only. Attribution for extracted observations from the IISc CoFFEE diamond example is in [NOTICE](NOTICE).
## Reproduce the current results

Run these commands from the repository root with Python 3.10 or later, Cargo and the Lean toolchain pinned in `lean/lean-toolchain`. Building the Lean package for the first time requires its pinned dependencies.

| Check | Command |
| --- | --- |
| Run the Python suite | `python -m unittest discover -s python -v` |
| Run the Rust suite | `cargo test --manifest-path rust/Cargo.toml --offline` |
| Recompute three periodic diamond model energies | `python python/diamond.py` |
| Build the Rust lattice-energy example | `cargo build --manifest-path rust/Cargo.toml --example gaussian_lattice --offline` |
| Compare Rust Ewald and Python Fourier results after the build | `python python/check_rust.py rust/target/debug/examples/gaussian_lattice` |
| Fit the published diamond model energies and reconstruct the 4×4×4 correction | `python python/diamond_postprocess.py` |
| Check the six conditional Lean identities | `cd lean && lake build --wfail` (run in a separate shell) |
| Check all eight compiled Rust octant weights in Lean, including a wrong-weight control | `python python/check_octants.py` |
| Verify a local evidence bundle against its manifest | `python python/verify_bundle.py BUNDLE_DIRECTORY` |

The cubic Gaussian model reproduces the three published diamond periodic energies at their tabulated precision. An independent Rust Ewald sum checks the isolated-minus-periodic lattice term against the Python reciprocal-space calculation. The model documentation records the units, convergence checks and matching criteria. [Cubic model and references](docs/diamond.md)

Using the authors’ published potential samples and their negligible charged-alignment convention, the postprocessor gives **1.069015396 eV**, which rounds to the published **1.07 eV** correction. To verify all five complete profile files before extracting samples, run `python python/diamond_postprocess.py --source-dir DIAMOND_DIRECTORY` with the upstream directory layout. A fresh density-functional calculation of the defect and its potentials, and an independent assessment of spatial sensitivity, remain open. [Postprocessing inputs and results](docs/diamond-postprocessing.md)

Six Lean theorems check identities for the FNV and Kumagai–Oba correction formulas under their stated hypotheses in exact real arithmetic. A separate finite check compares the eight observed outputs of the compiled Rust octant helper to the Lean product rule. A source-level Charon/Aeneas translation proves the helper returns the expected signed 32-bit weight on every input. Error bounds for the full floating-point Ewald sum remain open. [Source-level proof and reproduction](docs/aeneas-octants.md) [Conditional theorems](lean/README.md) · [Compiled octant check](docs/cubic-octants.md)

The evidence verifier checks file membership, byte counts and SHA-256 values in a private snapshot against the supplied manifest. Its documentation specifies the manifest format and exit codes. [Bundle verification](docs/replay-bundles.md) · [Reference CI](.github/workflows/reference-kernels.yml) · [Lean and octant CI](.github/workflows/conditional-corrections.yml)



## What this is NOT

- SZL's COFFEE DSL is unrelated to qtm-iisc/CoFFEE; no endorsement by the Indian Institute of Science or the CoFFEE authors is implied.
- Error bounds for the full floating-point Ewald sum remain open.
- A fresh density-functional calculation of the defect and its potentials remains open.
- An independent assessment of spatial sensitivity remains open.
- External code requires LICENSE audits before absorption, and merges are green-only.
