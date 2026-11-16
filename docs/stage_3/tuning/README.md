# Stage 3: PI tuning at 100 s

Final selected gains: **Kp=20 PWM/°C, Ki=0.5 PWM/(°C s)**. Requested Ta=40 °C, Tb=16 °C, period=100 s. Selected Arduino time **1570.180–1870.180 s**, cycles 2–4. All selected Arduino safety fields are OK.

| Trial | Mean TEC (°C) | Amplitude (°C) | Lag (s) | RMS tracking error (°C) |
|---|---:|---:|---:|---:|
| Feedforward | 40.767 | 3.983 | 21.352 | 11.065 |
| P: Kp=1 | 30.275 | 1.889 | 19.028 | 14.620 |
| PI: Kp=1, Ki=0.08 | 39.995 | 3.552 | 32.531 | 12.670 |
| PI: Kp=2, Ki=0.08 | 40.208 | 4.984 | 25.290 | 11.914 |
| PI: Kp=20, Ki=0.5 | 39.967 | 15.906 | 5.355 | 3.776 |

The final measured/requested amplitude ratio is **0.9942**. Applied PWM ranges from **-251 to 168**; **0.00%** of active samples reach ±255. Fundamental fits use constant + sine + cosine at the recorded frequency without removing drift; positive lag means TEC follows the requested setpoint.

![Final tracking and fit](final_tracking.png)

![Full six-temperature history](final_history.png)

## Repeatability and limits

Cycle means: 39.914 °C, 40.004 °C, 40.015 °C. Their near repetition supports approximate periodic TEC tracking in the chosen interval; no predeclared numerical settling criterion or total uncertainty is retroactively claimed.

The peak recorded active TEC temperature is **55.998871 °C**, essentially at the Python 56 °C stop threshold. Safety OK in the Arduino column does not establish clearance from the host threshold. This setting has negligible overshoot margin; do not treat it as established safe for a fresh startup or a different period. A reduced common amplitude/mean may be needed for the next comparison; preserve the present result and document any change.

## Other tuning trials

The [all-trial table](all_trials.csv) includes Kp=4, 10 and 20 with Ki=0.08, followed by Ki=0.2, 0.8, 0.6 and 0.5 at Kp=20, plus the initial trials. Short fragments created when settings changed are retained as transitions. Fits based on fewer than three complete cycles are pilot diagnostics, not settled comparisons. Rows with no complete cycle have blank fit metrics. Shutdown/startup history remains in each exact input snapshot; a stop alone is not labeled a safety trip.

Increasing Kp improved amplitude and reduced lag compared with the initial low-gain PI trials. Changing Ki further improved the final amplitude/phase balance. These observations do not isolate every change because some intermediate trials were short and started from different thermal states.

Saved: original input snapshots/event logs, hashes, all-trial summary, final cycle checks, final metrics and plots. This completes the initial 100 s tuning analysis; the required 200 s and 300 s tests and focused simulation comparison remain.
