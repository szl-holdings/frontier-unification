# SPEC: frontier-unification

## Lean track (lean/)
Lean 4 + mathlib. Targets: formalize the STATEMENTS of charged-defect correction schemes (FNV, extended FNV/Kumagai) as theorems conditional on published results (AxiomMath conditional-formalization doctrine). First milestone: state the finite-size correction problem, prove scaffolding lemmas building on mathlib analysis. Verify with lake build green before any claim.

## Rust track (rust/)
Verified numerical kernels for materials compute. Method: port the Rust std verification campaign approach to scientific kernels. First milestone: a memory-safe, property-tested Ewald summation kernel. Cargo test green required for all merges.

## Python track (python/)
Harness: reproduce one published CoFFEE formation-energy correction result. Publish reproduction as a wave-logs receipt (recipe in PROGRAM.json).

## Unification
The same correction scheme lives three times: formal statement (Lean), verified kernel (Rust), reproduction harness (Python). Cross-consistency: the Rust kernel must match the Python reference within tolerance; the Lean statement must match the Rust properties.

## Standing rules
LICENSE audit of CoFFEE-derived code before any absorption. Kimi (ollama kimi-estate-ops) drafts proofs/fixes, the seat verifies, receipts unchanged. Merge-if-green only; the ledger is never deleted.