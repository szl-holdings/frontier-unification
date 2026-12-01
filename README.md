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

| Component | Command | Scope |
| --- | --- | --- |
| Python | `python -m unittest discover -s python -v` | Sign, scale, zero coefficient, and invalid physical constants in the schematic correction |
| Rust | `cargo test --manifest-path rust/Cargo.toml --offline` | Three-dimensional pair distances, signed energies, pair counting, and invalid inputs in the bare pairwise sum |

The [workflow runs](https://github.com/szl-holdings/frontier-unification/actions/workflows/reference-kernels.yml) record these two checks. Periodic Ewald summation, Lean proofs, and reproduction of a published CoFFEE result are open milestones.
