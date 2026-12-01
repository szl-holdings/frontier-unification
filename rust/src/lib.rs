//! frontier-kernels: verified numerical kernels for materials science.
//! Method: the Rust std verification campaign applied to scientific compute.

pub mod cubic;

/// Bare pairwise Coulomb sum in normalized units, with one 3D position per charge.
/// Finite inputs and distinct positions are required. No periodic correction is applied.
///
/// # Panics
/// Panics for mismatched shapes, non-finite inputs, or coincident positions.
pub fn pairwise_energy(charges: &[f64], coords: &[f64]) -> f64 {
    assert!(
        charges.len().checked_mul(3) == Some(coords.len()),
        "expected one 3D position per charge"
    );
    assert!(
        charges.iter().chain(coords).all(|value| value.is_finite()),
        "charges and coordinates must be finite"
    );
    let mut energy = 0.0;
    for i in 0..charges.len() {
        for j in (i + 1)..charges.len() {
            let dx = coords[3 * i] - coords[3 * j];
            let dy = coords[3 * i + 1] - coords[3 * j + 1];
            let dz = coords[3 * i + 2] - coords[3 * j + 2];
            let distance = dx.hypot(dy).hypot(dz);
            assert!(distance > 0.0, "coincident positions");
            energy += charges[i] * charges[j] / distance;
        }
    }
    energy
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn signed_energy_uses_all_three_coordinates() {
        let coords = [0.0, 0.0, 0.0, 2.0, 3.0, 6.0];
        assert!((pairwise_energy(&[2.0, -3.0], &coords) + 6.0 / 7.0).abs() < 1e-14);
    }

    #[test]
    fn sums_each_pair_once() {
        let coords = [0., 0., 0., 1., 0., 0., 2., 0., 0.];
        assert_eq!(pairwise_energy(&[1., 2., -1.], &coords), -0.5);
        assert_eq!(pairwise_energy(&[], &[]), 0.);
    }

    #[test]
    fn large_finite_separation_preserves_inverse_distance() {
        let energy = pairwise_energy(&[1., 1.], &[0., 0., 0., 1e200, 0., 0.]);
        assert!((energy * 1e200 - 1.).abs() < 1e-14);
    }

    #[test]
    #[should_panic(expected = "one 3D position")]
    fn rejects_unmatched_positions() {
        pairwise_energy(&[1.], &[0.; 6]);
    }

    #[test]
    #[should_panic(expected = "coincident positions")]
    fn rejects_zero_separation() {
        pairwise_energy(&[1., -1.], &[0.; 6]);
    }

    #[test]
    #[should_panic(expected = "must be finite")]
    fn rejects_nonfinite_charge() {
        pairwise_energy(&[f64::NAN], &[0.; 3]);
    }
}
