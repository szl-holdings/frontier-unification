"""Cubic bulk Gaussian model of Naik and Jain, CPC 226, 114 (2018), Eqs. 4, 5, 9."""
import math

HARTREE_EV = 27.211386245981
DIAMOND_CELLS = (
    (4, 26.594331775231996, 1.0744, 0.97),
    (5, 33.242914719, 1.2549, 0.785),
    (6, 39.89149, 1.3800, 0.66),
)


def gaussian_energies(charge, dielectric, length, sigma, cutoff):
    """Return (isolated, periodic) energies in Hartree. Lengths in bohr, cutoff in Hartree.

    A cubic cell contains one Gaussian with standard deviation sigma in each direction.
    The G=0 potential is zero and the cell has a uniform compensating background.
    """
    if not math.isfinite(charge) or any(not math.isfinite(v) or v <= 0
                                        for v in (dielectric, length, sigma, cutoff)):
        raise ValueError("Expected finite charge and positive finite physical parameters")
    radius = (math.sqrt(cutoff) * (length / (2 * math.pi))) * math.sqrt(2)
    if not math.isfinite(radius) or radius > 128:
        raise ValueError("Reference sum supports at most 128 reciprocal steps per axis")
    width = 2 * math.pi * (sigma / length)
    width_squared = width * width
    limit = math.floor(radius)

    def terms():
        for h in range(limit + 1):
            for k in range(limit + 1):
                for m in range(limit + 1):
                    n2 = h*h + k*k + m*m
                    if n2 and n2 <= radius * radius:
                        multiplicity = 2 ** ((h > 0) + (k > 0) + (m > 0))
                        yield multiplicity * math.exp(-width_squared * n2) / n2

    iso = (charge / dielectric) * (charge / sigma) / (2 * math.sqrt(math.pi))
    periodic = ((charge / dielectric) * (charge / length) / (2 * math.pi)) * math.fsum(terms())
    if not (math.isfinite(iso) and math.isfinite(periodic)):
        raise ValueError("Model energy exceeds floating-point range")
    return iso, periodic


def diamond_rows():
    for cell, length, published_periodic, published_lattice in DIAMOND_CELLS:
        iso, periodic = gaussian_energies(-2, 5.76, length, 2.614, 20)
        yield {"cell": cell, "length_bohr": length, "isolated_eV": HARTREE_EV * iso,
               "periodic_eV": HARTREE_EV * periodic, "published_periodic_eV": published_periodic,
               "lattice_eV": HARTREE_EV * (iso - periodic), "published_lattice_eV": published_lattice,
               "lattice_using_published_limit_eV": 2.04 - HARTREE_EV * periodic}


if __name__ == "__main__":
    import json
    print(json.dumps(list(diamond_rows()), indent=2, allow_nan=False))
