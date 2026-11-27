# Independent finite-mean lengths and uncertainty

Run `python3 python/analysis/check_characteristic_lengths.py` then `python3 python/analysis/complete_mean_lengths.py` from the repository root. The second command updates the length figure.

Fit μ=mL with the measured T1 temporal mean fixed as the base; use T1–T4 and L=0.205 m. Ambient 23.5 °C is a historical estimate, not a verified independent ambient for every run. The 22 and 26 °C fits are sensitivity scenarios, not an ambient confidence interval. Raw records and exact windows/hashes are listed in [sources](mean_length_sources.csv).

| Period (s) | μ=mL | m (m⁻¹) | Conditional error used (m⁻¹) | 1/m (m) | Angstrom m (m⁻¹) |
|---|---:|---:|---:|---:|---|
| 100 | 1.0853 | 5.2941 | ±0.0557 | 0.1889 | No real positive-loss value |
| 200 | 1.0615 | 5.1782 | ±0.1078 | 0.1931 | 3.200 ± 1.141 |
| 300 | 1.0864 | 5.2995 | ±0.1457 | 0.1887 | 3.547 ± 0.967 |
| 400 | 1.0151 | 4.9518 | ±0.1471 | 0.2019 | 5.295 ± 0.378 |
| 500 | 1.0118 | 4.9355 | ±0.1656 | 0.2026 | 3.993 ± 0.876 |

![Updated length plot](characteristic_lengths.png)

## Uncertainty meaning

1600 joint cycle-bootstrap draws resample the five complete cycles and perturb x within the saved provisional bounds (0, ±1, ±1, ±2 mm) and L within ±1 mm (conservative ruler distance bound). These are uniform bounds, not Gaussian errors. Fit μ anew for each draw and calculate m=μ/L and 1/m draw by draw. This propagates μ and L together, including their induced covariance. The linear check uses Var(m)=Var(μ)/L² + μ²Var(L)/L⁴ − 2μ Cov(μ,L)/L³. Shared ruler-endpoint correlations beyond that induced fit covariance remain omitted.

Also save a separate conditional Jacobian regression SE from nonbase residual variance (three residuals, one fitted parameter, two degrees of freedom). It treats model discrepancy as residual scatter and fixes ambient, base and geometry. Figure bars use the larger of this SE and the joint Monte Carlo SD, not their sum; this is an explicit conservative display convention, not a validated total uncertainty or a 95% confidence interval. Length bars use σ(1/m)≈σm/m². Calibration, ambient drift, contact, sensor lag and incomplete settling are not resolved by these bars. Squares identify provisional 300–500 s runs.

Angstrom m=√(q²−q′²) is calculated independently of the mean-profile fit. Its displayed approximate SE propagates the saved q and q′ marginal errors assuming independence; their covariance is unavailable. This approximation becomes poor near zero. At 100 s q²−q′²<0, so no real positive-loss mean length is reported.

## Module 7 comparison

The saved full-length finite-rod fit in Module 7 gives m=5.8085 ± 0.1813 m⁻¹ (conditional regression SE), 1/m=0.1722 m. Its source table and hash are copied into [module7_reference.csv](module7_reference.csv). Module 7 itself labels its final 299.34 s interval provisional: the required stationarity test was not met. It therefore cannot serve as an accepted reference measurement.

Compare the independent mean-fit m values above with that Module 7 result and the Angstrom column. Agreement of mean fits alone does not validate stationarity or the semi-infinite oscillatory model. The positive-loss 200 s reference used for the theoretical curves implies a substantially longer mean length than the independently fitted mean profiles; retaining both exposes disagreement rather than forcing it away.

## Reference-pair choice and remaining limits

The 200 s pair is retained as an illustrative reference because that pilot qualified on the retained sensor set, has positive inferred loss, and smaller conditional finite-tip corrections than the longer periods. It is not selected because all five periods agree: the 100 s negative loss and spread in ν prevent a defensible shared positive-loss pooled estimate at present. Conditional SDs omit important systematic errors, so a definitive ranking by total uncertainty is not justified. The plotted 200 s mean-length curve is predicted from oscillations; black points are separately fitted from mean temperatures.

The finite-tip checks still limit semi-infinite interpretation at T4 for 300–500 s. No data were discarded to conceal this. The [integrated comparison](../integrated_comparison/interpolated_comparison_README.md) is now saved with explicitly interpolated simulation positions. It remains an approximate matched-position comparison.
