# Conditional correction identities

Run `lake build` from this directory. The package pins Lean 4.35.0 and Mathlib's matching release commit. Both upstreams publish Apache-2.0 licenses. The Lean source in this repository is original.

The planar branch states the electrostatic correction using the model's isolated and periodic energies and the far-field planar potential offset. The extended branch consumes the anisotropic point-charge image energy and the atomic-site offset supplied by a separate physical calculation. The neutral-versus-pristine alignment of the formation-energy reference is a distinct term.

Six identities cover a common shift of the potential reference, conditional cancellation of the modeled error for each scheme, the exact difference between the schemes, and sufficient conditions for them to agree, and sensitivity to a shifted planar offset. The physical assumptions are hypotheses. These proofs concern exact real algebra. Selecting valid far-field samples, solving the anisotropic Poisson equation, validating convergence and connecting Rust floating-point semantics each require separate evidence.

Sources are [Naik and Jain, equations 4 and 6](https://arxiv.org/abs/1705.01491v4) and [Kumagai and Oba, equation 11](https://arxiv.org/abs/1402.1226).
