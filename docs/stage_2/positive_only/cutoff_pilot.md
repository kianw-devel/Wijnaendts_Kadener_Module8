# S18.4: Positive-only PWM pilot

The user confirmed this is the intended file. It contains both active heating and the longer stopped/cooling record; total recording duration is not the active drive duration.

Raw [record](../../../python/run_data/run_20261111_094050_406001_manual_kp1_ki0p08.csv), [commands](../../../python/run_data/run_20261111_094050_406001_manual_kp1_ki0p08_commands.csv), and [events](../../../python/run_data/run_20261111_094050_406001_manual_kp1_ki0p08_events.jsonl). The trial was located by per-row RAW_HEAT metadata, not its manual filename.

Actual settings: **period 100 s, ua = 100, ub = 50 PWM**. The intended range was **50–150 PWM**. This differs from the earlier suggested ua=30/ub=10 pilot. The applied PWM stayed positive during active output and did not reach ±255. The active interval lasted **50.61 s**, approximately **0.506 cycle**.

**No settled positive-only dataset was obtained.** TEC first reached 56 °C at Arduino time **111.180 s**. PWM was zero in the next record at **112.025 s**. The maximum recorded TEC temperature was **56.28 °C**, including continued warming after zero PWM. The final saved record is STOPPED with signed PWM 0.

The sequence is consistent with the Python A0 ≥56 °C stop rule; the event log records stop_zero_output. Arduino safety remains OK because its independent A0 limit is 60 °C and T1 remained below 56 °C. This is not evidence that the physical thermal cutoff or the Arduino 60 °C interlock was triggered. Do not raise those limits to continue this trial.

![Full pilot temperatures and PWM](../figures/04_positive_only_cutoff_pilot.png)

## Prediction before a revised run

For constant heating susceptibility and strictly positive PWM, polarity-dependent gain switching is absent. The ideal one-lump settled waveform is sinusoidal; residual distortion should be smaller if sign-dependent gain was its main source. Other TEC nonlinearities and the changed operating temperature can still cause distortion.

```math
\overline T=T_{\rm room}+\chi_hu_a,\quad B=\frac{\chi_hu_b}{\sqrt{1+(\omega\tau_{\rm th})^2}},\quad\delta=\tan^{-1}(\omega\tau_{\rm th}).
```

The event log ambient field is **22 °C**. The mean of all six sensors over the last ten pre-output records is **23.74 °C**, an apparatus-based estimate rather than an independent air measurement. Using that estimate, historical χh=0.4872434 °C/PWM and τth=97 s predicts a periodic mean **72.47 °C** and amplitude **3.94 °C** for ua=100, ub=50. This operating mean is incompatible with the cutoff. These historical parameters are not fitted to this attached-rod run.

Keeping ub=50 and requiring ua>50 also makes a mean near 40 °C incompatible with this historical gain at an ambient near 23 °C. The revised instructions permit lowering ub for safety if the change is recorded and accounted for. Any reduced-amplitude trial must state the new ua/ub and cannot be called an equal-amplitude comparison.

## Required side-by-side comparison

![Baseline versus interrupted pilot](../figures/05_zero_vs_positive_pilot.png)

| Quantity | 100 s zero-centered baseline | 100 s positive-only pilot |
|---|---:|---:|
| ua / ub (PWM) | 0 / 50 | 100 / 50 |
| Fitted mean TEC (°C) | 30.088 | Not available: no complete settled cycle |
| Fundamental amplitude (°C) | 4.128 | Not available |
| Phase lag relative to PWM (rad) | 1.304 | Not available |
| RMS sine-plus-drift residual (°C) | 0.310 | Not available |

The baseline values retain the earlier approximate-repeatability qualification. A partial monotonic startup cannot establish mean, amplitude, phase, RMS sinusoidal distortion, or whether heating-only operation improved sinusoidal quality. No positive-only fit is reported. Even a successful later trial changes operating temperature, so any improvement cannot be attributed solely to eliminating polarity reversal.

## Saved and remaining

- The full raw record, command/event logs, exact input snapshot, summary CSV, provenance hashes and both figures are preserved.
- A revised positive-only pilot and subsequent complete repeatable cycles remain necessary to finish S18.4. Record any amplitude reduction and its safety reason; preserve this interrupted pilot as evidence.
