import math
import unittest

from diamond import diamond_rows, gaussian_energies


class GaussianDiamondTests(unittest.TestCase):
    def test_published_values_at_their_reported_precision(self):
        for row, decimals in zip(diamond_rows(), (2, 3, 2)):
            with self.subTest(cell=row["cell"]):
                self.assertEqual(round(row["periodic_eV"], 4), row["published_periodic_eV"])
                self.assertEqual(round(row["isolated_eV"], 2), 2.04)
                self.assertEqual(round(row["lattice_using_published_limit_eV"], decimals),
                                 row["published_lattice_eV"])
                self.assertLess(abs(row["lattice_eV"] - row["published_lattice_eV"]), .006)

    def test_charge_and_dielectric_scaling(self):
        reference = gaussian_energies(1, 2, 16, 2, 4)
        scaled = gaussian_energies(-2, 4, 16, 2, 4)
        for a, b in zip(reference, scaled):
            self.assertAlmostEqual(b, 2*a, places=13)

    def test_zero_mode_excluded_and_first_shell_counted_once(self):
        length = 2*math.pi
        self.assertEqual(gaussian_energies(1, 1, length, 1, .4)[1], 0)
        expected = (2*math.pi/length**3) * 6*math.exp(-1)
        self.assertAlmostEqual(gaussian_energies(1, 1, length, 1, .5)[1], expected)

    def test_nonphysical_and_unrepresentable_cases(self):
        for params in [(1,0,5,1,2), (1,1,5,0,2), (math.nan,1,5,1,2),
                       (1,1,1e100,1,20)]:
            with self.subTest(params=params), self.assertRaises(ValueError):
                gaussian_energies(*params)
