# LEADERS-STUDY: frontier-unification (tranche t8, 2026-12-01)

Status: PROPOSE-ONLY research card. This file is a study proposal, not an approved plan and not an implementation. Nothing here authorizes any change to this repository. Merge or close is an owner decision. Scope: public-surface study (GitHub + published standards). Detection rule: every technique carries a source + an applicability test. Unverifiable claims are marked unverified and are not adopted.

## Repository under study (measured 2026-12-01)

frontier-unification: the estate unification program, Python + Lean4/mathlib + Rust + CoFFEE materials science, one vertical. Tracks: lean/ formalization of correction-scheme statements against mathlib; rust/ verified numerical kernels (std-verification campaign method); python/ harness + eval + reproduction pipeline; docs/SPEC.md; PROGRAM.json. docs/ held seven technical spec files (SPEC, aeneas-octants, bundle-member-proof, cubic-octants, diamond, diamond-postprocessing, replay-bundles) and zero study-like files of any name at qualification time (fresh raw docs listing 2026-12-01).

## Domain leaders (formal verification / proof-certificate publishing)

L1. Formal Conjectures benchmark (1,029 open Lean problems). Source: https://arxiv.org/abs/2605.13171 . Absorb candidate: estate correction-scheme conjectures expressed as benchmark-shaped open-problem entries with explicit statement provenance. Test: every entry carries a machine-checkable Lean statement and source receipt; no invented difficulty ranking. NO_RANKING preserved.
L2. Axiom verified math at scale (Weil Conjectures formalized). Source: https://axiommath.ai/research/the-weil-conjectures-formalized-in-lean/ . Absorb candidate: the verified_discoveries + published-proof-certificate pattern: discoveries only count when the certificate ships. Test: a claim without a certificate is UNVERIFIED and fails closed. Depth of the 2026 AxiomProver results: unverified, watch posture on the prover itself.
L3. Certificate Transparency append-only semantics (RFC 6962/9162) for replay-bundles. Source: https://datatracker.ietf.org/doc/html/rfc6962 . Absorb candidate: inclusion proofs + chain-head consistency checks for bundle replay. Test: leaf-hash determinism; a tampered bundle fails a consistency check.
L4. DSSE PAE byte-stability (in-toto). Source: https://github.com/secure-systems-lab/dsse/blob/master/protocol.md . Absorb candidate: freeze canonical byte vectors of bundle-member proofs before any signing is added. Test: byte-identical re-serialization.

## UNAPPROVED absorb candidates (none approved by this card)

A1. Benchmark-shaped open-problem entries for estate conjectures (owner countersign gate for any external submission). A2. Proof-certificate publishing checklist for replay-bundles. A3. Inclusion-proof sketch in docs (proposal text only). A4. Canonical byte-vector freeze note for bundle-member proofs.

## Honest gaps

The vertical is in progress; no end-to-end verified materials result exists yet. Rust kernel coverage and Lean statement coverage UNVERIFIED from public surface. Energy/carbon: UNAVAILABLE (not measured). This study is UNSIGNED and is not an authorization artifact, not Khipu, not a merge approval. Observations are same-day and can drift; re-verify before any use.

## Doctrine preserves

Fail-closed stays the default. MEASURED-only claims. NO_RANKING. A proof certificate is a correctness artifact, never a performance claim. Research pilot only; this card creates no obligation and no deadline.
