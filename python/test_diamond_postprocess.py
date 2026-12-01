import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from diamond_postprocess import fit_cell_energies, samples


class DiamondPostprocessTests(unittest.TestCase):
    def test_cli_recovers_all_published_figures(self):
        script = Path(__file__).with_name("diamond_postprocess.py")
        result = subprocess.run([sys.executable, script], check=True, text=True, capture_output=True)
        observed = json.loads(result.stdout)
        self.assertTrue(all(observed["checks"].values()))
        self.assertEqual(observed["cell4_total_published_precision_eV"], 1.07)
        self.assertEqual(observed["formation_eV_with_published_rounded_correction"], 14.259)
        self.assertAlmostEqual(observed["formation_eV_with_unrounded_correction"], 14.258015395675676)
        self.assertFalse(observed["all_five_profiles_hashed_in_this_run"])

    def test_exact_fit_on_known_coefficients(self):
        lengths = [3, 5, 7]
        expected = [Fraction(5, 3), Fraction(-2), Fraction(1, 7)]
        energies = [expected[0] + expected[1] / x + expected[2] / x**3 for x in lengths]
        self.assertEqual(fit_cell_energies(lengths, energies, Fraction(1)), expected)

    def test_optional_profile_readback_and_changed_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            raw = b"0.00 0.24\n0.10 0.82\n"
            filename = "original-synthetic.profile"
            manifest = {"profiles": [
                {"path": filename, "sha256": hashlib.sha256(raw).hexdigest(),
                 "origin_eV": "0.24", "role": role, "sample_count": 2}
                for role in ("neutral_q", "neutral_p")
            ]}
            (directory / filename).write_bytes(raw)
            self.assertEqual(samples(manifest, directory)["neutral_p"], Fraction("0.24"))
            (directory / filename).write_bytes(raw.replace(b"0.82", b"0.83"))
            with self.assertRaisesRegex(ValueError, "Unexpected file content"):
                samples(manifest, directory)

    def test_duplicate_supercells_cannot_determine_three_coefficients(self):
        with self.assertRaisesRegex(ValueError, "do not determine"):
            fit_cell_energies([4, 4, 6], [1, 2, 3], Fraction(1))


if __name__ == "__main__":
    unittest.main()
