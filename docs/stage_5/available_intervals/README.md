# Available measured production intervals

Use the last five complete cycles from each selected raw record, as requested. These are **provisional measured fit intervals**, not five certified post-settling cycles. No measurements were generated, simulated, removed from the source, or relabeled as settled. Partial end cycles are excluded from fitting and remain in the raw record.

| Period (s) | Cycles | Arduino interval (s) |
|---|---|---|
| 300 | 2–6 | 458.638–1958.638 |
| 400 | 1–5 | 121.307–2121.307 |
| 500 | 1–5 | 26.416–2526.416 |

## Shortcoming and effect on interpretation

The 300 s record did not demonstrate two consecutive settling passes for a qualifying sensor set before ending. The 400 s interval includes cycles used to establish settling, leaving only two full cycles after confirmation. The selected 500 s record includes startup and did not establish the required settling pass. Thus these selections depart from the requirement for five cycles after settling. Residual drift/startup may bias mean, amplitude, phase, and later spatial/transport estimates. Fit residuals and sensitivity to shorter later windows must be used to assess that bias; numerical fit precision alone does not remove it. No additional experimental acquisition is available from the user. Report this limitation explicitly in A5.

Fits use a constant plus sine and cosine at the recorded forcing period, without subtracting drift or cleaning raw data. Phase is saved in the common waveform convention; downstream spatial lag must be unwrapped relative to T1 in subsequent analysis. These are descriptive fits, not final uncertainty-qualified material parameters.

[Selection manifest and source hashes](selection_manifest.csv); [all-sensor fits](sensor_fits.csv); [original settling audit](../README.md).

## 300 s
![Measured fits and residuals](300/fits_and_residuals.png)

## 400 s
![Measured fits and residuals](400/fits_and_residuals.png)

## 500 s
![Measured fits and residuals](500/fits_and_residuals.png)
