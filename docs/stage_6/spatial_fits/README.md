# Provisional five-period spatial fits

Use fixed pilot-selected T1–T4 at x=0, 0.0275, 0.0500, 0.0800 m. Fit each measured channel to a constant plus sine and cosine. Fit ln(amplitude) and unwrapped phase versus position with free intercepts; their negative slopes give q and q′. T1 supplies the measured boundary. No fabricated or simulated samples enter these fits.

κ=ω/(2qq′); ν=κ(q²−q′²). Positive-loss semi-infinite theory requires q>q′. Negative inferred ν is retained as evidence of disagreement, not clipped to zero.

| Period (s) | q (m⁻¹) | q′ (m⁻¹) | κ (m²/s) | ν (s⁻¹) |
|---|---:|---:|---:|---:|
| 100 | 19.073 ± 0.274 | 19.552 ± 0.285 | 8.42e-05 ± 2e-06 | -0.00156 ± 0.0004 |
| 200 | 13.651 ± 0.197 | 13.271 ± 0.186 | 8.67e-05 ± 2e-06 | 0.000888 ± 6e-05 |
| 300 | 11.384 ± 0.169 | 10.817 ± 0.262 | 8.5e-05 ± 3e-06 | 0.00107 ± 0.0005 |
| 400 | 10.228 ± 0.150 | 8.751 ± 0.147 | 8.78e-05 ± 3e-06 | 0.00246 ± 0.0002 |
| 500 | 9.336 ± 0.172 | 8.439 ± 0.368 | 7.97e-05 ± 3e-06 | 0.00127 ± 0.0007 |

![Spatial fits](spatial_fits.png)

## Uncertainty and sensitivity

Quoted ± values are conditional Monte Carlo SDs: resample five complete cycles jointly across sensors, and perturb position coordinates uniformly within provisional map bounds (0, ±1, ±1, ±2 mm). This simplified coordinate model ignores shared-endpoint correlations and is not a complete physical uncertainty budget. Five cycles provide weak resampling statistics; nonstationary drift is not random noise. Calibration, contact, ambient drift, finite-tip bias and model inadequacy are not included in those SDs. CSV also reports conditional percentile ranges.

`transport_results.csv` compares the full five-cycle fit with the last three cycles and a five-cycle fit including a linear temporal drift term. Last-three fits are sensitivity checks, not replacements meeting the five-cycle requirement. Material shifts larger than quoted SD demonstrate uncertainty not captured by repeatability alone.

| Period (s) | κ shift using last 3 (%) | κ shift with drift (%) | ν: full / last 3 / drift (s⁻¹) |
|---|---:|---:|---|
| 100 | 0.46 | -0.37 | -0.001557 / -0.001226 / -0.000626 |
| 200 | 0.42 | 0.10 | 0.0008876 / 0.0008147 / 0.0009369 |
| 300 | 2.01 | 3.32 | 0.00107 / 0.001721 / 0.001684 |
| 400 | -0.93 | 0.13 | 0.00246 / 0.002207 / 0.002497 |
| 500 | 4.85 | 4.39 | 0.001271 / 0.002042 / 0.001594 |

## Interpretation limits

The 300/400/500 s selections remain provisional because they lack the required five cycles after demonstrated settling. Keep this limitation in A5. All results also assume a semi-infinite, one-dimensional rod with uniform properties and linear side loss. A finite-length check, transverse Biot check, mean-profile comparison and matched Stage 6 model comparison remain necessary before selecting a final transport estimate or identifying a definitive worst period. Saved spatial residuals support that later validity assessment. This analysis does not claim final A5 completion.

Sources and exact windows are linked in the [Stage 4 pilots](../../stage_4/README.md) and [Stage 5 selections](../../stage_5/available_intervals/README.md).
