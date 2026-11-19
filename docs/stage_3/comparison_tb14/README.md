# Matching 100 s comparison

**All methods: Ta=40 °C, Tb=14 °C, period=100 s.** P and PI use the same Kp=20 PWM/°C; PI adds Ki=0.5 PWM/(°C s). Cooling scaling and safety limits are unchanged.

| Method | Mean error (°C) | Fitted/requested amplitude | Phase lag (°) | RMS tracking error (°C) |
|---|---:|---:|---:|---:|
| Feedforward | -1.435 | 0.2487 | 75.19 | 9.681 |
| P-only, Kp=20 | -1.674 | 0.8645 | 18.13 | 3.617 |
| PI, Kp=20, Ki=0.5 | -0.032 | 0.9926 | 19.35 | 3.314 |

Mean error uses the fitted mean minus 40 °C. All fits use constant + sine + cosine at the recorded frequency without drift removal. RMS tracking error is calculated directly from measured TEC minus recorded requested setpoint. None of these selected intervals saturates.

![Matching comparison](comparison.png)

Feedforward has substantial dynamic attenuation and phase lag. P-only improves amplitude and lag but retains mean droop. Adding integral action corrects most mean error and restores amplitude close to the target; in this dataset PI does not improve the approximately five-second lag compared with P-only.

Using the previously documented retrospective analysis tolerances—mean error ≤1 °C in magnitude, amplitude-ratio error ≤10%, phase lag ≤20°—PI meets all three; P-only misses mean and amplitude, and feedforward misses all three. These tolerances were not declared before acquisition, and do not replace safety or settling checks.

Selected intervals: feedforward cycles 3–5 (small remaining downward mean drift); P-only cycles 1–3 (brief initial adjustment retained); PI cycles 2–4. They are approximate periodic comparison intervals, not a previously declared numerical settling pass. Full startup histories remain saved.

## Period comparison

| Period (s) | Requested amplitude (°C) | Mean TEC (°C) | Measured amplitude (°C) | Lag (°) |
|---|---:|---:|---:|---:|
| 100 | 14 | 39.968 | 13.897 | 19.35 |
| 200 | 14 | 39.954 | 14.014 | 8.92 |
| 300 | 14 | 39.816 | 14.176 | 7.37 |

All three periods use Kp=20 and Ki=0.5. The 200 s and 300 s results retain the first three complete cycles at the user’s request, including startup and brief saturation in cycle 1. Their combined RMS/residual metrics therefore include startup; do not interpret them as a clean settled-only frequency comparison. No additional gain tuning was needed to obtain the recorded reduced-amplitude responses; repeatability and startup limitations remain explicit.

The physical 100 s common-setting comparison is saved. The focused course-simulator P/PI comparison remains to be completed. Raw snapshots, per-run plots, metrics and earlier failed trials remain linked in the Stage 3 folders.

## Updated evidence

The [main Stage 3 summary](../README.md) now contains post-startup three-cycle 200/300 s PI results and the completed focused simulator comparison. Earlier startup-inclusive frequency rows above are historical and are superseded there.
