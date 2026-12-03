# Diamond vacancy correction from published CoFFEE outputs

Mit H. Naik and Manish Jain give a worked example of the doubly negative carbon vacancy in cubic diamond. This Python reproduction starts with the three rounded model energies in their plotting input and the exterior point from each of five published potential profiles. It fits the finite-size coefficients using rational arithmetic and reconstructs the example’s 4×4×4 correction. [Paper, Section 3.1 and Figure 4](https://arxiv.org/abs/1705.01491v4) · [Original reproducibility example](https://github.com/qtm-iisc/CoFFEE/tree/ba992b45ecda6b7d0d8872085eab8c6902f136d8/Examples/3D/Diamond)

Run the offline example and its unit tests from the repository root.

```sh
python3 python/diamond_postprocess.py
python3 -m unittest discover -s python -p test_diamond_postprocess.py
```

For independent input verification, obtain the five original profile files from the revision above, retain their directory structure under a local Diamond folder, and pass that folder as `--source-dir PATH`. The checker verifies the SHA-256 of each full file, grid length, and first coordinate before extracting the endpoint values. The offline mode reads scalar observations from `python/diamond_postprocess_sources.json`. It records whether the run verified the full profile files. The source manifest gives the five paths, cryptographic digests, and commit-pinned URLs along with the authors’ fitting inputs, sign conventions, and reference descriptions.

| Quantity | Recomputed | Published |
|---|---:|---:|
| Infinite-cell model energy | 2.039415676 eV | 2.04 eV |
| Coefficient of inverse length | −14.19135220 eV Å | −14.19 eV Å |
| Coefficient of inverse volume | 120.85125911 eV Å³ | 120.85 eV Å³ |
| 4×4×4 lattice correction | 0.965035676 eV | 0.97 eV |
| Neutral/pristine exterior alignment | 0.10397972 eV | 0.1 eV |
| Correction using the authors’ negligible charged-alignment convention | 1.069015396 eV | 1.07 eV |

The fit uses three measurements and three coefficients, leaving no independent point to estimate extrapolation uncertainty. The charged DFT difference at the origin minus the model potential is −0.00309614 eV. The authors describe the exterior contribution as negligible and set its reported value to zero. Applying the published rounded correction to the authors’ 13.189 eV uncorrected formation energy gives 14.259 eV. Adding the unrounded correction gives 14.258015396 eV. A fresh density-functional calculation and an independent assessment of spatial sensitivity would be separate experiments.

The checker and unit tests were written for this repository. The source profile files and the upstream plotting implementations remain available from the authors under the terms in their repository. [CoFFEE license](https://github.com/qtm-iisc/CoFFEE/blob/ba992b45ecda6b7d0d8872085eab8c6902f136d8/LICENSE) · [NOTICE](../NOTICE) (copyright, BSD-3-Clause text, and inventory of extracted scalars and hashes).
