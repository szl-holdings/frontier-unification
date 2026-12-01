# Comparing complete bundle-member inventories

The executable Lean function walks two lists in order. Each entry contains a path, a byte count, and a digest string. The function accepts exactly when the corresponding entries agree in all three fields and the lists end together. Lean checks the equivalence for arbitrary finite lists by induction on the expected list.

```lean
compareMembers expected observed = true ↔ expected = observed
```

Canonical ordering makes this sequence equality meaningful as an inventory comparison. A reordered list with the same members fails unless the order happens to give the same sequence. The caller supplies both full lists, their order, path spellings, byte counts, and digest strings. The theorem treats digest strings as values. Claims concerning file enumeration, manifest validation, path normalization, hash collision resistance, file stability during reading, JSON decoding, and compilation require separate evidence.

## Run the cross-check

From the repository root, run the following with the toolchain named in `lean/lean-toolchain`.

```sh
python3 python/check_bundle_members.py
```

The script makes a two-file bundle in a temporary directory and runs the existing Python verifier through its public command-line entry point. It separately measures each fixture to build the two canonical lists and invokes Lean's executable. It exercises an intact bundle, an equal-length byte change, a missing file, and an additional file. It verifies the actual Python status, error codes and Lean Boolean in every case. The Python production verifier retains its existing manifest, filename, and filesystem checks.

To compare your own measured lists, provide a JSON object with `expected` and `observed` arrays. Each entry has fields `path`, `bytes`, and `sha256`. From `lean/`, run `lean --run BundleMembers.lean INPUT.json`. The command prints the Boolean decision and returns status 0 for agreement, 1 for disagreement, or 2 for an unreadable/invalid input. The CLI accepts digest strings as supplied. The Python verifier validates the production digest syntax.
