"""Cross-check the Rust real/reciprocal Ewald result against the Python Fourier sum."""
import json
from pathlib import Path
import subprocess
import sys

from diamond import DIAMOND_CELLS, HARTREE_EV, gaussian_energies


def compare(executable):
    cases = [("diamond-{}".format(size), -2, 5.76, length, 2.614) for size, length, _, _ in DIAMOND_CELLS]
    # At sigma/L = 1/2 the real-space overlap term is substantial.
    cases += [("broad-Gaussian", 1, 1, 12, 6), ("uniform-length-scale", -1, 1, 24, 12)]
    results = []
    for case, q, eps, length, sigma in cases:
        iso, periodic = gaussian_energies(q, eps, length, sigma, 20)
        output = subprocess.check_output([str(executable), *map(str, (q, eps, length, sigma))], text=True)
        rust = float(output)
        delta = abs(rust - (iso - periodic))
        if not delta <= 1e-11:
            raise ValueError(f"Cross-check failed in {case}: {delta} Hartree")
        results.append({"case": case, "rust_hartree": rust, "python_hartree": iso - periodic,
                        "difference_hartree": delta, "difference_eV": HARTREE_EV * delta})
    return results


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Pass the built gaussian_lattice example executable")
    print(json.dumps(compare(Path(sys.argv[1]).resolve()), indent=2, allow_nan=False))
