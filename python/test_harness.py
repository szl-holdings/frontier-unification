import unittest

from harness import fnv_correction


class SchematicCorrectionTests(unittest.TestCase):
    def test_signed_reference_and_zero_coefficient(self):
        self.assertEqual(fnv_correction(6, dielectric=4, length=3), -0.25)
        self.assertEqual(fnv_correction(0, dielectric=4, length=3), 0.0)

    def test_invalid_length_or_dielectric(self):
        for dielectric, length in ((0, 3), (-1, 3), (4, 0), (4, -1)):
            with self.subTest(dielectric=dielectric, length=length):
                with self.assertRaises(ValueError):
                    fnv_correction(6, dielectric=dielectric, length=length)
