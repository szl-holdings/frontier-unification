# Diamond vacancy model reproduction

The modeled object is the cubically repeated Gaussian charge used for a doubly negative carbon vacancy, screened by a uniform relative dielectric of 5.76. A uniform compensating background removes the reciprocal zero mode. Sigma is the standard deviation along one Cartesian axis, 2.614 bohr. The companion input files use a 20 Hartree plane-wave cutoff. The article's main text rounds the width to 2.6 bohr and describes a 16 Ry cutoff. These calculations use the precise values in the authors' tabulated example.

## Numerical model

In Hartree atomic units the isolated Gaussian energy is $q^2/(2\sqrt{\pi}\epsilon\sigma)$. In a cubic cell of side $L$, the reciprocal energy is

$$E_{\rm per}=\frac{2\pi q^2}{\epsilon L^3}
\sum_{\mathbf G\ne0,\ G^2/2\le E_{cut}} e^{-\sigma^2G^2}/G^2,
\qquad \mathbf G=2\pi\mathbf n/L.$$

The Python calculation enumerates octants with multiplicities and applies the spherical kinetic-energy cutoff. Its reference limit is 128 reciprocal steps per axis. The Rust calculation independently evaluates $E_{\rm iso}-E_{\rm per}$ using a point-charge Ewald split and the finite Gaussian overlap. With $s=\sigma/L$, the dimensionless coefficient multiplying $q^2/(2\epsilon L)$ is

$$M + \sum_{\mathbf n\ne0}\mathrm{erfc}(|\mathbf n|/(2s))/|\mathbf n|-4\pi s^2.$$

Here $M$ is the positive simple-cubic Madelung constant for one charge in a neutralizing background. Rust obtains $M$ by summing the direct and reciprocal Ewald series in a cube of eight shells. The fixed split is 2 in units of inverse cell length. Tests compare $M$ with its reference value at three splits. A separate broad-Gaussian test varies the split from 1 to 3 at fixed charge, cell and width. The Gaussian term accepts $0<s\le 1/2$. The complementary error function is integrated on $[x,9]$ with three-point Gauss-Legendre quadrature and a maximum panel width of 1/32. Every omitted image has argument at least 9 on the declared width domain. A broad Gaussian at $s=1/2$ exercises appreciable image overlap.

## Reference comparisons

| Cubic cells | Computed periodic (eV) | Authors' periodic (eV) | Computed lattice (eV) | Authors' lattice (eV) |
| --- | ---: | ---: | ---: | ---: |
| 4 x 4 x 4 | 1.07438580 | 1.0744 | 0.96489796 | 0.97 |
| 5 x 5 x 5 | 1.25494302 | 1.2549 | 0.78434074 | 0.785 |
| 6 x 6 x 6 | 1.38004306 | 1.3800 | 0.65924070 | 0.66 |

The independent isolated result is 2.03928375 eV. The authors report the extrapolated limit to two decimals as 2.04 eV. Subtracting the computed periodic energies from their published rounded limit reproduces all three published lattice corrections at their respective displayed precision. Using the independent unrounded isolated energy changes those comparisons by up to 0.005103 eV. The report prints both conventions. This reproduces the electrostatic **model lattice contribution**. Completing the defect formation energy requires the DFT potential-alignment data and electronic-structure calculation. A passing numerical test supplies empirical agreement within its tested scope. Formal proofs remain a separate milestone.

The equations and published numbers informed original implementations. No CoFFEE source files or full potential-profile arrays were incorporated. Extracted scalar observations, fitting inputs, and SHA-256 digests from the pinned diamond example are recorded in `python/diamond_postprocess_sources.json`; see [NOTICE](../NOTICE). References are [Naik and Jain, sections 2, 3.1 and 5.2](https://arxiv.org/abs/1705.01491v4), their [fixed diamond model input and output directory](https://github.com/qtm-iisc/CoFFEE/tree/ba992b45ecda6b7d0d8872085eab8c6902f136d8/Examples/3D/Diamond/Model_Scaling), and [Dabo et al., cubic Madelung reference](https://doi.org/10.1103/PhysRevB.77.115139).
