# frontier-unification

The SZL estate unification program: Python + Lean4/mathlib + Rust + CoFFEE (materials), one vertical, push the frontier.

## Mission
Verified materials science: CoFFEE defect physics + Rust verified numerics + Lean formal guarantees, under the estate receipt doctrine (append-only ledger, publish-then-readback, no manufactured green).

## Tracks
1. lean/ - formalize correction-scheme statements against mathlib
2. rust/ - verified numerical kernels (std-verification campaign method, arxiv 2606.17374)
3. python/ - harness + eval + reproduction pipeline (CoFFEE, arxiv 1705.01491)
4. docs/SPEC.md - the full technical spec
5. PROGRAM.json - the master handoff summary

## Doctrine
Every claim a published, readback-verified receipt. LICENSE audits before absorbing external code. Merge-if-green only.
## Run the reference checks

| Component | Command |
| --- | --- |
| Python reference tests | `python -m unittest discover -s python -v` |
| Rust kernel tests | `cargo test --manifest-path rust/Cargo.toml --offline` |
| Reproduce the diamond model table | `python python/diamond.py` |
| Build the Ewald example | `cargo build --manifest-path rust/Cargo.toml --example gaussian_lattice --offline` |
| Compare both implementations | `python python/check_rust.py rust/target/debug/examples/gaussian_lattice` |

The cubic bulk Gaussian model reproduces the three published CoFFEE diamond periodic model energies to their tabulated precision. The independent Rust Ewald implementation evaluates the isolated-minus-periodic lattice term. The [model assumptions, reference values and reproduction scope](docs/diamond.md) specify which results can be compared. The [CI workflow](.github/workflows/reference-kernels.yml) runs both test suites and the numerical comparison. DFT potential alignment, total defect formation energy and a Lean proof remain open.
