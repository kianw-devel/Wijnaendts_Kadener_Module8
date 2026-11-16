# S18.5–S18.8: Updated tracking comparison

Requested settings for every row below: Ta=40 °C, Tb=16 °C, period=100 s. No 15 °C-amplitude trial is substituted. Phase lag is in degrees; positive means TEC follows the requested setpoint. Mean error is measured mean minus requested mean. Fundamental fits use a constant plus sine and cosine, without a drift term.

## Feedforward prediction and measurement

| 100 s case | ua (PWM) | ub (PWM) | Mean TEC (°C) | Amplitude (°C) | Phase lag (°) |
|---|---:|---:|---:|---:|---:|
| S18.5 static calibration prediction | 33.864 | 32.838 | 40.000 | 16.000 | 0.00 |
| S18.6 measured response | 33.864 | 32.838 | 40.767 | 3.983 | 76.87 |

ua=(Ta−Troom)/χh and ub=Tb/χh, using the recorded Troom=23.5 °C. The predicted command stays positive (about 1.03–66.70 PWM); the recorded applied feedforward PWM is 1–67 after rounding. Static equilibrium calibration predicts amplitude 16 °C, but the thermal response attenuates and delays a 100 s drive.

## Tracking results

| Trial | Mean error (°C) | Fitted/requested amplitude | Phase lag (°) | RMS tracking error (°C) |
|---|---:|---:|---:|---:|
| [Feedforward](../../../python/run_data/run_20261111_104438_513203_manual_kp1_ki0p08.csv) | 0.773 | 0.2489 | 76.87 | 11.065 |
| [P-only Kp=1](../../../python/run_data/run_20261111_110001_198761_manual_kp1_ki0p08.csv) | -9.723 | 0.1181 | 68.50 | 14.620 |
| [Initial PI Kp=1 Ki=0.08](../../../python/run_data/run_20261111_110907_257976_pi_kp1_ki0p08.csv) | 0.001 | 0.2220 | 117.11 | 12.670 |
| [PI Kp=2 Ki=0.08](../../../python/run_data/run_20261111_113411_766330_manual_kp1_ki0p08.csv) | 0.208 | 0.3115 | 91.05 | 11.914 |
| [Selected PI Kp=20 Ki=0.5](../../../python/run_data/run_20261111_115842_877238_pi_kp20_ki0p5.csv) | -0.022 | 0.9942 | 19.28 | 3.776 |

![Three-method comparison](three_method_tracking.png)

Initial P-only and PI use the same Kp=1. Integral action removes most mean droop, but initial PI amplitude/phase tracking remains poor. Increasing Kp and retuning Ki produces nearly the requested amplitude at the selected Kp=20, Ki=0.5. Gain units are PWM/°C and PWM/(°C s). The [trial log](gain_trial_log.csv) preserves unsuccessful and brief attempts. It uses the last complete cycles available in each full trial snapshot, which can be later than the fixed comparison windows above; blank settled metrics mean insufficient complete cycles, not zero error.

## Numerical evaluation criteria

For explicit retrospective comparison, use |mean error| ≤1 °C, amplitude-ratio error ≤10%, and |phase lag| ≤20°. These are chosen analysis tolerances, not instructor-specified thresholds or criteria declared before acquisition. They are separate from settling and all safety limits. Under these tolerances only the selected PI row meets all three tracking conditions. It nevertheless reached 55.999 °C, essentially at the 56 °C stop threshold, so it has inadequate demonstrated overshoot margin.

Feedforward achieves a mean near the target but misses amplitude/phase tolerances. P-only retains mean droop and attenuates the waveform. Initial PI fixes the mean but not amplitude/phase; tuned PI improves all three. The historical static susceptibility does not compensate dynamic lag. Differences between fitted sine and measured traces, and residual mean drift, remain documented in the original reports.

## Remaining work requiring acquisition or the course simulator

- Run the 200 s and 300 s PI tests, beginning with the previous selected gains and recording any retuning or safety stops. No such records were found in the saved data.
- If the proposed amplitude reduction to 15 °C is adopted, obtain feedforward/P/PI comparison runs at that same revised amplitude. Keep the existing 16 °C results as tuning evidence.
- Perform the focused coupled TEC–rod simulator P-only/PI comparison at the same Kp. Save at least three settled cycles, gains, metrics, feedback-sensor identity and output units. Existing preview screenshots are not this controlled comparison.
- The selected experimental intervals show approximate periodic TEC behavior with residual drift, not a previously declared numerical settling pass. Stronger settling evidence may require further recording.

Reproduce the updated tables and one-lump numerical runs with `python3 python/analysis/update_stage23_tables.py`. Exact snapshots and SHA-256 hashes are listed in provenance.json. Raw acquisition files and old metric sign conventions remain unchanged.
