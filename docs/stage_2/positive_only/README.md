# S18.4: Positive-only PWM comparison

Settings: **ua=30 PWM, ub=10 PWM, period=100 s**. Applied PWM remains positive at 20–40, without clipping; safety is OK throughout the selected interval. Raw recording: [run_20261111_100557_752321_heating_only pwm sine_kp1_ki0p08.csv](../../../python/run_data/run_20261111_100557_752321_heating_only pwm sine_kp1_ki0p08.csv).

Use Arduino time **1163.004–1363.004 s**, the last two complete cycles in the saved snapshot. Their TEC means are 38.653 and 38.654 °C; half-ranges are 1.210 and 1.202 °C. This supports approximate TEC periodic repeatability. It does not establish that every downstream rod sensor is settled.

![Complete history](../figures/06_positive_only_history.png)

![Comparison and residuals](../figures/07_zero_vs_positive_settled.png)

| Quantity | Zero-centered | Positive-only |
|---|---:|---:|
| Mean TEC (°C) | 30.0878 | 38.6502 |
| Fundamental amplitude (°C) | 4.1280 | 1.1973 |
| Phase lag relative to applied PWM (rad) | 1.3035 | 1.3310 |
| RMS sine + drift residual (°C) | 0.3097 | 0.0228 |
| Fitted drift (°C/min) | 0.0401 | 0.0013 |
| Amplitude / ub (°C/PWM) | 0.0826 | 0.1197 |
| RMS / fundamental amplitude | 0.0750 | 0.0190 |

Both fits use temperature = constant + linear drift + sine + cosine at the recorded 100 s period; the reported mean is at the interval midpoint. Phase is measured relative to the fitted applied PWM, not the unused temperature setpoint. Residuals therefore describe deviations after removing linear drift.

Prediction: staying on the heating branch removes heating/cooling gain switching, so an ideal constant-susceptibility one-lump response is sinusoidal. The operating mean is approximately Troom + χh ua. Actual response can still contain thermal lag and temperature-dependent effects.

The positive-only run uses ub=10 instead of the baseline ub=50 after the earlier ua=100/ub=50 pilot reached the stop threshold. The amplitude reduction is permitted for safety and is retained explicitly here. Absolute residuals alone cannot establish improvement: compare RMS/amplitude as well. Different mean temperatures and PWM amplitudes prevent attribution to polarity reversal alone.

The normalized RMS changes from 0.075 to 0.019. The positive-only trace is more nearly sinusoidal by this descriptive measure.

The GUI ambient field was 22 °C; it is preserved as recorded, not presented as a verified air-temperature measurement. The earlier interrupted pilot and its shutdown evidence remain in [the pilot record](cutoff_pilot.md).

T3 contains abrupt drops during the selected interval, inconsistent with the other thermal traces. These raw values are retained visibly; T3 is not used in the TEC fit and this run does not validate settled rod-wide behavior. Check the T3 connection before later rod measurements.

Saved: exact input snapshot and event log, cycle table, comparison metrics, provenance, full six-temperature/PWM history, and both fitted TEC traces with residuals. No raw columns or acquisition files were changed.
