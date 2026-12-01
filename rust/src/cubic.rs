//! Cubic Gaussian image correction in Hartree atomic units, with a uniform background.
use std::f64::consts::PI;

// Three-point Gauss-Legendre integration of exp(-t*t) from x to 9.
// Only x >= 1 is used. The discarded erfc(9) tail is below 5e-37.
fn erfc_tail(x: f64) -> f64 {
    if x >= 9.0 {
        return 0.0;
    }
    let panels = ((9.0 - x) * 32.0).ceil() as u32;
    let half_step = (9.0 - x) / (2.0 * f64::from(panels));
    let node = (3.0_f64 / 5.0).sqrt() * half_step;
    let mut integral = 0.0;
    for i in 0..panels {
        let mid = x + (2.0 * f64::from(i) + 1.0) * half_step;
        let gaussian = |t: f64| (-t * t).exp();
        integral += 5.0 * (gaussian(mid - node) + gaussian(mid + node)) + 8.0 * gaussian(mid);
    }
    2.0 * half_step * integral / (9.0 * PI.sqrt())
}

// The three flags describe whether each index is nonzero in the positive octant.
fn octant_weight(h: bool, k: bool, m: bool) -> i32 {
    let axes = i32::from(h) + i32::from(k) + i32::from(m);
    1 << axes
}

// Octant symmetry accounts for both signs of every nonzero coordinate.
fn shell_sum(shells: i32, term: impl Fn(f64) -> f64) -> f64 {
    let mut sum = 0.0;
    for h in 0..=shells {
        for k in 0..=shells {
            for m in 0..=shells {
                let norm_squared = h * h + k * k + m * m;
                if norm_squared > 0 {
                    let copies = octant_weight(h != 0, k != 0, m != 0);
                    sum += f64::from(copies) * term(f64::from(norm_squared));
                }
            }
        }
    }
    sum
}

// Dimensionless positive constant for the cubic point-charge lattice.
fn madelung(split: f64) -> f64 {
    let images = shell_sum(8, |n2| erfc_tail(split * n2.sqrt()) / n2.sqrt());
    let reciprocal = shell_sum(8, |n2| (-(PI / split).powi(2) * n2).exp() / (PI * n2));
    2.0 * split / PI.sqrt() + PI / split.powi(2) - images - reciprocal
}

/// Isolated minus periodic Gaussian electrostatic energy in Hartree.
/// The input charge is in elementary charges, lengths in bohr. Sigma is one standard
/// deviation. The real-space image sum is bounded here to 0 < sigma/length <= 1/2.
pub fn cubic_gaussian_lattice(
    charge: f64,
    dielectric: f64,
    length: f64,
    sigma: f64,
) -> Result<f64, &'static str> {
    lattice_with_split(charge, dielectric, length, sigma, 2.0)
}

fn lattice_with_split(
    charge: f64,
    dielectric: f64,
    length: f64,
    sigma: f64,
    split: f64,
) -> Result<f64, &'static str> {
    if !charge.is_finite()
        || [dielectric, length, sigma]
            .iter()
            .any(|x| !x.is_finite() || *x <= 0.0)
    {
        return Err("expected finite charge and finite positive dielectric and lengths");
    }
    let ratio = sigma / length;
    if ratio > 0.5 {
        return Err("Gaussian width must be at most half the cubic cell length");
    }
    let images = shell_sum(8, |n2| erfc_tail(n2.sqrt() / (2.0 * ratio)) / n2.sqrt());
    let geometry = madelung(split) + images - 4.0 * PI * ratio.powi(2);
    let energy = 0.5 * (charge / dielectric) * (charge / length) * geometry;
    if energy.is_finite() {
        Ok(energy)
    } else {
        Err("energy exceeds floating-point range")
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn ewald_is_independent_of_split_and_matches_published_constant() {
        for split in [1.5, 2.0, 2.5] {
            assert!((madelung(split) - 2.837297479).abs() < 5e-10);
            assert!((madelung(split) - madelung(2.0)).abs() < 2e-12);
        }
    }

    #[test]
    fn integral_matches_known_erfc_values_at_endpoints() {
        assert!((erfc_tail(1.) - 0.15729920705028513).abs() < 2e-12);
        assert!((erfc_tail(2.) - 0.004677734981047266).abs() < 2e-12);
        assert_eq!(erfc_tail(9.), 0.);
    }

    #[test]
    fn broad_gaussian_correction_preserves_ewald_split() {
        let reference = lattice_with_split(1., 1., 12., 6., 2.).unwrap();
        for split in [1., 1.5, 2.5, 3.] {
            let varied = lattice_with_split(1., 1., 12., 6., split).unwrap();
            assert!((varied - reference).abs() < 2e-12);
        }
    }

    #[test]
    fn trace_octant_weights() {
        for h in [false, true] {
            for k in [false, true] {
                for m in [false, true] {
                    let weight = octant_weight(h, k, m);
                    let product: i32 = [h, k, m]
                        .map(|nonzero| if nonzero { 2 } else { 1 })
                        .iter()
                        .product();
                    assert_eq!(weight, product);
                    println!("SZL-OCTANT {h} {k} {m} {weight}");
                }
            }
        }
    }

    #[test]
    fn scaling_and_zero_charge() {
        let e = cubic_gaussian_lattice(1., 2., 12., 1.).unwrap();
        let scaled = cubic_gaussian_lattice(-2., 1., 24., 2.).unwrap();
        assert!((scaled - e * 4.).abs() < 2e-12);
        assert_eq!(cubic_gaussian_lattice(0., 1., 12., 1.), Ok(0.0));
    }

    #[test]
    fn rejects_unsupported_geometry_and_nonfinite_energy() {
        for (q, eps, length, sigma) in [
            (1., 0., 4., 1.),
            (1., 1., 4., 2.1),
            (f64::NAN, 1., 4., 1.),
            (f64::MAX, 1., 4., 1.),
        ] {
            assert!(cubic_gaussian_lattice(q, eps, length, sigma).is_err());
        }
    }
}
