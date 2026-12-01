#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "Usage: bash verification/aeneas/check-octants.sh PATH_TO_AENEAS_LEAN_BACKEND" >&2
  exit 2
fi
backend=$(cd "$1" && pwd)
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../.." && pwd)
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT

mkdir -p "$work/input" "$work/output"
cp -R "$root/rust/src" "$work/input/src"
(
  cd "$work/input"
  charon rustc --preset=aeneas --sysroot default \
    --start-from 'crate::cubic::octant_weight' --dest-file "$work/frontier_kernels.llbc" \
    -- --crate-type=lib --edition=2021 --crate-name frontier_kernels src/lib.rs
)
aeneas -backend lean -dest "$work/output" "$work/frontier_kernels.llbc"
sha256sum "$work/output/FrontierKernels.lean"

# Load the backend's pinned dependency search path before extending it with our module.
(
  cd "$backend"
  lake env bash -euc '
    cd "$1"
    lean -o FrontierKernels.olean FrontierKernels.lean
    export LEAN_PATH="$PWD:${LEAN_PATH:-}"
    lean "$2"
    sed "s/| _ => 8#i32/| _ => 7#i32/" "$2" > WrongOctant.lean
    if lean WrongOctant.lean > negative.log 2>&1; then
      echo "The wrong-weight control unexpectedly passed." >&2
      exit 1
    fi
    grep -q "rfl" negative.log
    echo "Lean rejected the 8-to-7 negative control."
  ' -- "$work/output" "$here/OctantWeight.lean"
)
