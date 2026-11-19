# Stage 3: Feedforward, P and PI comparison

## S18.5–S18.6: Feedforward prediction and measurement

Measured historical slopes: χh=0.48724343 °C/PWM and χc=0.19566755 °C/PWM, giving r=χh/χc=2.49016. The common safe comparison uses Ta=40 °C, Tb=14 °C, period 100 s and the recorded ambient estimate 23.5 °C. The initial 16 °C trials are retained as tuning evidence; repeated temperature stops motivated the reduction to 14 °C.

```math
u_a=\frac{T_a-T_{\rm room}}{\chi_h}=33.864\ \mathrm{PWM},\qquad
u_b=\frac{T_b}{\chi_h}=28.733\ \mathrm{PWM}.
```

Thus the feedforward request spans about 5.13–62.60 PWM and remains positive and within ±255. The static calibration predicts mean 40 °C, amplitude 14 °C and zero phase lag. The measured 100 s response instead has mean 38.565 °C, amplitude 3.482 °C and lag 75.19°. A static map does not compensate the apparatus’s dynamic attenuation and delay. [Feedforward trace, metrics and raw source](feedforward_tb14/README.md).

## S18.7: Feedback and tuning

Kp units are PWM counts/°C; Ki units are PWM counts/(°C s). Both modes use error e=Tset−TTEC, so the experimental feedback sensor is the embedded TEC thermistor. Negative controller commands receive the measured cooling multiplier before saturation; PI uses conditional-integration anti-windup. Existing temperature limits remain active.

```math
u_P=K_p e,\qquad u_{PI}=K_p e+K_i\int e\,dt,
\qquad
u_{\rm applied}=\operatorname{clip}\left(
\begin{cases}u,&u\ge0,\\ru,&u<0,\end{cases}
-255,255\right).
```

The initial P-only and PI trials used the same Kp=1, changing Ki from zero to 0.08. PI removed most mean droop but still had poor amplitude tracking. Subsequent trials increased Kp and adjusted Ki; the selected gains were Kp=20 and Ki=0.5. Short and unsuccessful attempts remain in the [full trial log](updated_comparison/gain_trial_log.csv) and [tuning evidence](tuning/README.md). Sample intervals and saturation are recorded in those linked per-trial metrics; typical acquisition intervals are approximately 0.84–0.86 s.

The 200 and 300 s tests retained Kp=20 and Ki=0.5, with no further gain retuning in the retained 14 °C trials. Earlier 16 °C safety-stop attempts remain documented in the [200 s attempt log](period_200s/results/attempt_log.csv). Startup and brief saturation are preserved in full histories, outside the selected repeatable intervals where appropriate.

## S18.8: Common-setting measured comparison

All three methods below use Ta=40 °C, Tb=14 °C and period=100 s. Mean error is fitted measured mean minus requested mean; amplitude ratio is fitted amplitude divided by 14 °C. Phase lag is relative to the requested setpoint. RMS tracking error uses measured TEC minus requested temperature at each sample.

| Method | Kp | Ki | Mean error (°C) | Amplitude ratio | Phase lag (°) | RMS tracking error (°C) | Selected-interval saturation |
|---|---:|---:|---:|---:|---:|---:|---|
| Feedforward | — | — | −1.435 | 0.249 | 75.19 | 9.681 | None |
| P only | 20 | 0 | −1.674 | 0.865 | 18.13 | 3.617 | None |
| Selected PI | 20 | 0.5 | −0.032 | 0.993 | 19.35 | 3.314 | None |

![Common-setting measured comparison](comparison_tb14/comparison.png)

[Source files, selections and table](comparison_tb14/README.md). Each comparison interval contains three complete cycles. Feedforward cycles 3–5 retain a small mean drift; P-only cycles 1–3 retain a brief initial adjustment; PI uses cycles 2–4. These are approximately periodic intervals, not a claim of a predeclared numerical settling pass for all six channels.

For retrospective evaluation, use absolute mean error ≤1 °C, amplitude error ≤10%, and absolute phase lag ≤20°. These are analysis tolerances, not instructor-specified or pre-acquisition criteria. Selected PI meets all three; feedforward misses all three, and P-only misses mean and amplitude. PI improves mean/amplitude and RMS error but slightly increases lag relative to P-only. The requested 16 °C amplitude reached the safety threshold in earlier attempts; the final safe comparison therefore reports its actual reduced amplitude of 14 °C.

### Selected PI at all three periods

Same Ta=40 °C, Tb=14 °C, Kp=20 and Ki=0.5 throughout this table.

| Period (s) | Mean TEC (°C) | Amplitude (°C) | Amplitude ratio | Phase lag (°) | RMS tracking error (°C) | Evidence |
|---:|---:|---:|---:|---:|---:|---|
| 100 | 39.968 | 13.897 | 0.993 | 19.35 | 3.314 | [Cycles 2–4](pi_tb14/README.md) |
| 200 | 39.998 | 14.214 | 1.015 | 9.68 | 1.691 | [Recovered cycles 2–4](later_cycle_check/README.md) |
| 300 | 40.003 | 14.225 | 1.016 | 6.43 | 1.131 | [November 18 cycles 2–4](period_300s/settled_results/README.md) |

Longer periods reduce phase lag and RMS tracking error. All selected intervals are unsaturated. Earlier startup-inclusive 200/300 s fits remain historical evidence and are superseded by these three-cycle post-startup selections.

### Waveform shape: raw PWM

| Measured 100 s drive | Fundamental amplitude (°C) | Residual amplitude (°C) | Evidence |
|---|---:|---:|---|
| Zero-centered, ua=0, ub=50 | 4.1240 | 0.4679 | [Stage 2 comparison](../stage_2/updated_comparison/README.md) |
| Positive-only, ua=30, ub=10 | 1.1972 | 0.0464 | [Stage 2 comparison](../stage_2/updated_comparison/README.md) |

Residual amplitude is half the peak-to-peak range after subtracting the fitted mean and fundamental sinusoid. The positive-only residual is smaller relative to its fundamental (3.9% versus 11.3%). Reduced PWM amplitude and increased mean temperature also differ, so avoidance of polarity reversal alone cannot explain the entire improvement. Raw-PWM trials have no temperature setpoint and are compared against applied PWM, not a fictional requested temperature waveform.

## Focused same-Kp simulator comparison

Coupled model: aluminum, diameter 12.7 mm, modeled span 205 mm, ambient 22 °C, Ta=40 °C, Tb=14 °C, period=100 s. P gain remains 8 %/°C; PI adds Ki=0.196 %/(°C s), D off. These convert to 20.4 PWM/°C and 0.4998 PWM/(°C s), close to experimental gains. The simulator controls rod sensor T0; the experiment controls the separate TEC sensor. Default simulated sensor fractions differ from the experimental map, so this is a model comparison, not an exact apparatus replica.

| Simulated T0 tracking | Mean error (°C) | Amplitude ratio | Phase lag (°) | RMS tracking error (°C) |
|---|---:|---:|---:|---:|
| P only | −2.350 | 0.834 | 10.16 | 3.286 |
| PI, same Kp | +0.020 | 0.903 | 12.49 | 2.263 |

![Focused simulator comparison](focused_simulation/comparison.png)

Integral action improves mean, amplitude and RMS tracking but slightly increases phase lag, consistent with the qualitative experimental comparison. Neither selected simulated interval saturates. Under the retrospective tolerances above, PI meets all three tracking conditions; no additional targeted gain adjustment is required by that criterion. [Renamed original CSV exports, metadata, windows and metrics](focused_simulation/README.md).

## Saved evidence and status

The Stage 3 experimental cases, tuning log, three-period PI results and focused simulator comparison are saved and linked above. No further acquisition is currently identified for this comparison. Preserve all raw files and failed attempts. Ambient uncertainty, residual drift, differing feedback sensors and approximate simulator geometry remain explicit limitations. Measured T1 at the first rod hole—not the TEC command or TEC sensor—remains the boundary for subsequent Angstrom fits.
