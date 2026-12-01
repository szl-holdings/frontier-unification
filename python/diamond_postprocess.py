"""Recompute the published CoFFEE diamond fit and 4×4×4 potential corrections.

Runs offline using digitized scalar observations in the companion source manifest.
With --source-dir, also verifies the SHA-256 of all five public profile files
and extracts their x=0 values directly. No external package is needed.
"""
import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path


def fit_cell_energies(cell_sizes, energies, lattice_parameter):
    rows = []
    for size, energy in zip(cell_sizes, energies, strict=True):
        inverse_length = 1 / (size * lattice_parameter)
        rows.append([Fraction(1), inverse_length, inverse_length**3, energy])
    for column in range(len(rows)):
        pivot = rows[column][column]
        if not pivot:
            raise ValueError("The selected supercells do not determine the fit")
        rows[column] = [value / pivot for value in rows[column]]
        for row_index, row in enumerate(rows):
            if row_index == column:
                continue
            ratio = row[column]
            rows[row_index] = [a - ratio * b for a, b in zip(row, rows[column])]
    return [row[-1] for row in rows]


def samples(manifest, directory):
    values = {}
    for row in manifest["profiles"]:
        value = Fraction(row["origin_eV"])
        if directory:
            data = (directory / row["path"]).read_bytes()
            if hashlib.sha256(data).hexdigest() != row["sha256"]:
                raise ValueError(f"Unexpected file content: {row['path']}")
            grid = [list(map(Fraction, line.split())) for line in data.decode("ascii").splitlines() if line.strip()]
            if len(grid) != row["sample_count"] or grid[0] != [0, value]:
                raise ValueError(f"Unexpected grid or exterior sample: {row['path']}")
            value = grid[0][1]
        values[row["role"]] = value
    if values["neutral_q"] != values["neutral_p"]:
        raise ValueError("Neutral profiles at x=0 disagree")
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path)
    args = parser.parse_args()
    src = json.loads(Path(__file__).with_name("diamond_postprocess_sources.json").read_text())
    energy = list(map(Fraction, src["fit_energies_eV"]))
    cell = Fraction(src["lattice_bohr"]) * Fraction(src["angstrom_per_bohr"])
    f1, f2, f3 = fit_cell_energies(src["cells"], energy, cell)
    p = samples(src, args.source_dir)
    charged_minus_model = -(p["charged"] - p["neutral_q"]) - p["model"]
    neutral_shift = -2 * (p["neutral_p"] - p["pristine"])
    lattice = f1 - energy[0]
    total = lattice + neutral_shift  # Published recipe treats the charged alignment as negligible.
    rounded = round(total, 2)
    baseline = Fraction(src["formation_without_correction_eV"])
    checks = {
        "all_three_fit_coefficients_at_paper_precision": [round(x, 2) for x in (f1, f2, f3)] == list(map(Fraction, ["2.04", "-14.19", "120.85"])),
        "lattice_at_example_precision": round(lattice, 2) == Fraction("0.97"),
        "charged_minus_model_residual_sub_5_meV": abs(charged_minus_model) < Fraction("0.005"),
        "neutral_alignment_at_example_precision": round(neutral_shift, 1) == Fraction("0.1"),
        "total_at_example_precision": rounded == Fraction("1.07"),
        "formation_using_authors_rounded_correction": baseline + rounded == Fraction("14.259"),
        "wrong_neutral_alignment_sign_rejected": round(lattice - neutral_shift, 2) != Fraction("1.07"),
        "omitting_lattice_rejected": round(neutral_shift, 2) != Fraction("1.07"),
    }
    print(json.dumps({
        "source_commit": src["commit"],
        "fit_coefficients_eV_eVA_eVA3": [float(x) for x in (f1, f2, f3)],
        "cell4_lattice_eV": float(lattice),
        "cell4_charged_minus_model_at_origin_eV": float(charged_minus_model),
        "cell4_neutral_alignment_at_origin_eV": float(neutral_shift),
        "cell4_total_unrounded_eV": float(total),
        "cell4_total_published_precision_eV": float(rounded),
        "formation_eV_with_unrounded_correction": float(baseline + total),
        "formation_eV_with_published_rounded_correction": float(baseline + rounded),
        "all_five_profiles_hashed_in_this_run": bool(args.source_dir),
        "checks": checks, "passed": all(checks.values()),
        "scope": "Postprocessing published model energies and supplied potential profiles at x=0. The authors describe the charged/model far-field residual as negligible. The full DFT electronic calculation was not regenerated."
    }, indent=2))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
