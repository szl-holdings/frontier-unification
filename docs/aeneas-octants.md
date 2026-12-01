# Source-level proof of cubic octant multiplicities

Charon extracts `crate::cubic::octant_weight` from the real Rust crate. Aeneas translates its signed 32-bit conversions, checked additions and shift into a Lean function of type `Bool → Bool → Bool → Result I32`. A separate theorem proves that the function returns `.ok` with weight 1, 2, 4 or 8 when zero, one, two or three inputs are true. Its eight cases reduce by definitional equality. The all-false input checks the helper's whole domain. The surrounding lattice sum skips the origin.

## Reproduce on x86-64 Linux

Use the following immutable source revisions and the corresponding upstream release archives. The Aeneas archive contains both the translator and its compiled Lean backend. Charon's Rust driver requires the matching Linux compiler. The three SHA-256 values are for the downloaded release files.

| Release file | SHA-256 |
| --- | --- |
| [aeneas-linux-x86_64.tar.gz](https://github.com/AeneasVerif/aeneas/releases/tag/nightly-2026.09.07-8d58d14) | `a39d9b3d4123b255e4faad428c3ca0f43af79a5f6587625568f7a286d8bc1040` |
| [charon-linux-x86_64.tar.gz](https://github.com/AeneasVerif/charon/releases/tag/nightly-2026.09.06) | `b1da5f98e885450cf3fd4ccdfe9007135110b374c27061d8764b8e2bb8b676a3` |
| [lean-4.31.0-linux.tar.zst](https://github.com/leanprover/lean4/releases/tag/v4.31.0) | `07a633cc8d9151cbc08825ea4cdda50d4b02a2c9cb852c0131b13046f49cad7f` |

Aeneas revision `8d58d14ad655b3d871af1038c203c3f524ab4df9` pins Charon revision `b82d2748c1e5bfd9519cd9401f9186d33b44a7f1`. The packaged backend pins Lean 4.31.0 and Mathlib `fabf563a7c95a166b8d7b6efca11c8b4dc9d911f`. These releases of Aeneas and Charon carry Apache-2.0 licenses. [Upstream Charon pin](https://github.com/AeneasVerif/aeneas/blob/8d58d14ad655b3d871af1038c203c3f524ab4df9/charon-pin) · [Aeneas license](https://github.com/AeneasVerif/aeneas/blob/8d58d14ad655b3d871af1038c203c3f524ab4df9/LICENSE.md) · [Charon license](https://github.com/AeneasVerif/charon/blob/b82d2748c1e5bfd9519cd9401f9186d33b44a7f1/LICENSE.md)

On a host with Bash, Git, curl, tar, zstd and rustup, download the three files into a tools directory and check their SHA-256 values against the table. From that directory, prepare the backend once.

```bash
tools=$(pwd)
tar xzf aeneas-linux-x86_64.tar.gz aeneas backends/lean
tar xzf charon-linux-x86_64.tar.gz charon charon-driver
tar xf lean-4.31.0-linux.tar.zst
export PATH="$tools:$tools/lean-4.31.0-linux/bin:$PATH"
export RUSTUP_TOOLCHAIN=nightly-2026-08-18
rustup toolchain install "$RUSTUP_TOOLCHAIN" --profile minimal
export LD_LIBRARY_PATH="$(rustc --print sysroot)/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
(cd "$tools/backends/lean" && lake update && lake exe cache get)
```

From this repository root, run the checker in the same environment.

```bash
bash verification/aeneas/check-octants.sh "$tools/backends/lean"
```

The runner copies the crate source to temporary storage, invokes Charon on the actual item, invokes Aeneas, typechecks the emitted module, and checks the independent theorem. It then changes the expected three-axis weight from 8 to 7 and requires the corresponding proof to fail. The reference run used Rust nightly `8fa1c96cfd489e4c27654c144ae871ce2c4db6c6` on source commit `f591cdc35109f868c37038532ad7a357a3c7aad2`. Its generated `FrontierKernels.lean` was 1,042 bytes with SHA-256 `b64347d483aeafb3b4009cd306f90ceaa1e48c212f475a59ea17d7b194286bd8`. Lean reported `propext`, `Classical.choice` and `Quot.sound` as the theorem's axioms.

The proof relies on rustc's intermediate representation, Charon, Aeneas, the backend model for Boolean-to-I32 conversion and Lean's kernel. The separate compiled truth-table check supplies an independent comparison on the tested target. Loop bounds, signed coordinate enumeration by the caller, floating-point rounding, rounding-error bounds for special functions and the complete Ewald sum remain outside the source-level theorem. [Compiled truth-table check](cubic-octants.md)
