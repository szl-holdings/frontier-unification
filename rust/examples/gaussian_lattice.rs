use frontier_kernels::cubic::cubic_gaussian_lattice;
use std::{env, process};

fn main() {
    let args: Vec<_> = env::args().skip(1).collect();
    let result = (|| -> Result<f64, &'static str> {
        let [q, eps, length, sigma] = args.as_slice() else {
            return Err("usage: gaussian_lattice CHARGE EPSILON LENGTH_BOHR SIGMA_BOHR");
        };
        let number = |s: &str| s.parse::<f64>().map_err(|_| "arguments must be numbers");
        cubic_gaussian_lattice(number(q)?, number(eps)?, number(length)?, number(sigma)?)
    })();
    match result {
        Ok(value) => println!("{value:.17e}"),
        Err(message) => {
            eprintln!("{message}");
            process::exit(2)
        }
    }
}
