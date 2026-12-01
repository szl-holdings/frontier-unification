//! frontier-kernels: verified numerical kernels for materials science.
//! Method: the Rust std verification campaign applied to scientific compute.

/// Reference kernel: naive pairwise electrostatic energy (to be superseded by Ewald).
pub fn pairwise_energy(charges: &[f64], coords: &[f64]) -> f64 {
    let mut e = 0.0;
    for i in 0..charges.len() {
        for j in (i + 1)..charges.len() {
            let dx = coords[3 * i] - coords[3 * j];
            let dy = coords[3 * i + 1] - coords[3 * j + 1];
            let dz = coords[3 * i + 2] - coords[3 * j + 2];
            let r2 = dx * dx + dy * dy + dz * dz;
            if r2 > 0.0 {
                e += charges[i] * charges[j] / r2.sqrt();
            }
        }
    }
    e
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn two_charges_finite() {
        let e = pairwise_energy(&[1.0, -1.0], &[0.0, 0.0, 0.0, 1.0, 0.0, 0.0]);
        assert!(e.is_finite());
    }
}
