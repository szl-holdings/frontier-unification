"""Cross-check the production Python verifier and the proved Lean list checker on small bundles."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
LEAN_SOURCE = ROOT / "lean" / "BundleMembers.lean"
PYTHON_VERIFIER = ROOT / "python" / "verify_bundle.py"


def member(path, content):
    return {"path": path, "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}


def measure(directory):
    rows = [member(path.relative_to(directory).as_posix(), path.read_bytes())
            for path in directory.rglob("*") if path.is_file() and path != directory / "manifest.json"]
    return sorted(rows, key=lambda row: row["path"])


def check_case(name, directory, expected_members, target, expected_status, expected_error):
    observed = measure(directory)
    target.write_text(json.dumps({"expected": expected_members, "observed": observed}), encoding="utf-8")
    verifier = subprocess.run([sys.executable, str(PYTHON_VERIFIER), str(directory)],
                              check=False, capture_output=True, text=True)
    actual = json.loads(verifier.stdout)
    lean = subprocess.run(["lean", "--run", str(LEAN_SOURCE), str(target)],
                          cwd=LEAN_SOURCE.parent, capture_output=True, text=True, check=False)
    if verifier.returncode != expected_status or lean.returncode != expected_status:
        raise RuntimeError(f"{name}: Python {verifier.returncode}, Lean {lean.returncode}, {lean.stderr}")
    accepted = expected_status == 0
    if actual["ok"] != accepted or lean.stdout.strip() != str(accepted).lower():
        raise RuntimeError(f"{name}: verdicts disagree")
    errors = [row["code"] for row in actual["errors"]]
    if errors != expected_error:
        raise RuntimeError(f"{name}: unexpected Python errors {errors}")
    return {"case": name, "python_status": verifier.returncode, "python_checked": actual["checked"],
            "python_errors": errors, "lean_status": lean.returncode, "accepted": accepted}


def main():
    if not shutil.which("lean"):
        raise SystemExit("The pinned Lean executable is required")
    outcomes = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        directory = root / "bundle"
        (directory / "nested").mkdir(parents=True)
        first, second = directory / "a.txt", directory / "nested" / "b.bin"
        first.write_bytes(b"abc")
        second.write_bytes(bytes([0, 255]))
        expected = measure(directory)
        (directory / "manifest.json").write_text(json.dumps({
            "schema": "szl.replay.bundle/v1", "files": expected
        }), encoding="utf-8")
        target = root / "input.json"
        outcomes.append(check_case("valid", directory, expected, target, 0, []))
        first.write_bytes(b"abd")
        outcomes.append(check_case("same-size byte change", directory, expected, target, 1, ["digest_mismatch"]))
        first.write_bytes(b"abc")
        second.unlink()
        outcomes.append(check_case("missing member", directory, expected, target, 1, ["file_missing"]))
        second.write_bytes(bytes([0, 255]))
        (directory / "extra.txt").write_bytes(b"more")
        outcomes.append(check_case("extra member", directory, expected, target, 1, ["file_unlisted"]))
    print(json.dumps(outcomes, indent=2))


if __name__ == "__main__":
    main()
