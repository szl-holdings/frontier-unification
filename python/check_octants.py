"""Check all eight compiled Rust octant weights with Lean's kernel and a negative control."""
import itertools
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
TRACE = re.compile(r"SZL-OCTANT (true|false) (true|false) (true|false) ([0-9]+)\b")


def rust_observations():
    command = ["cargo", "test", "--manifest-path", str(ROOT / "rust/Cargo.toml"), "--offline",
               "cubic::tests::trace_octant_weights", "--", "--exact", "--nocapture", "--test-threads=1"]
    output = subprocess.check_output(command, text=True)
    observed = {}
    for h, k, m, weight in TRACE.findall(output):
        key = (h, k, m)
        if key in observed:
            raise ValueError("Repeated input in compiled Rust trace")
        observed[key] = int(weight)
    if set(observed) != set(itertools.product(("false", "true"), repeat=3)):
        raise ValueError("Incomplete Rust input coverage")
    return observed


def lean_source(observed):
    cases = "\n".join(f"  | {h}, {k}, {m} => {weight}" for (h, k, m), weight in sorted(observed.items()))
    return f"""def observed : Bool → Bool → Bool → Nat
{cases}

def axisCopies (nonzero : Bool) : Nat := if nonzero then 2 else 1

theorem observed_weight (h k m : Bool) :
    observed h k m = axisCopies h * axisCopies k * axisCopies m := by
  cases h <;> cases k <;> cases m <;> decide
#print axioms observed_weight
"""


def lean_check(observed):
    return subprocess.run(["lean", "-DwarningAsError=true", "--stdin"], cwd=ROOT / "lean",
                          input=lean_source(observed), capture_output=True, encoding="utf-8")


def main():
    observed = rust_observations()
    accepted = lean_check(observed)
    if accepted.returncode:
        raise RuntimeError(accepted.stdout + accepted.stderr)
    changed = dict(observed)
    changed[("true", "true", "true")] -= 1
    rejected = lean_check(changed)
    if rejected.returncode == 0 or "decide" not in rejected.stdout + rejected.stderr:
        raise RuntimeError("The intentionally altered all-nonzero observation was not rejected by the proof")
    print(json.dumps({"inputs_checked":len(observed), "ordered_weights":list(dict(sorted(observed.items())).values()),
                      "positive_proof":"accepted", "altered_weight":"rejected",
                      "axiom_readback":accepted.stdout.strip()}, indent=2))


if __name__ == "__main__":
    main()
