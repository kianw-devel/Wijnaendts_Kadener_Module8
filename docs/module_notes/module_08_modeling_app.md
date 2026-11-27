# Module 8 reproducible modeling analysis

## Inputs and method

Run commands from the repository root with Python 3, NumPy and Matplotlib. Acquisition raw CSV contains time_ms, run_state, control_mode, step, requested sinusoid parameters, setpoint, feedforward PWM, six temperatures, raw controller PWM, compensation ratio and signed applied PWM. Event JSONL and command CSV preserve setting transitions. Historical formats are handled by their stage-specific scripts. Simulator exports are separate numerical data, never measurements.

The primary method fits each retained temperature to constant+sine+cosine at its recorded period, then fits log amplitude and unwrapped phase across measured positions. Spatial regressions use T1–T4 consistently; T5 is checked separately. The finite mean fit estimates μ=mL and m=μ/L. The cosine phase is atan2(−sine coefficient, cosine coefficient). Intervals, exclusions, hashes and numerical outputs are linked in the [Stage 6 index](../stage_6/README.md).

## Commands

```bash
python3 python/analysis/fit_production_spatial.py
python3 python/analysis/check_characteristic_lengths.py
python3 python/analysis/complete_mean_lengths.py
python3 python/analysis/compare_theoretical_histories.py
python3 python/analysis/inspect_stage6_simulation.py
python3 python/analysis/integrate_interpolated_simulation.py
python3 python/analysis/audit_stage6.py
python3 python/analysis/assemble_a5_review.py
```

Order matters: complete_mean_lengths adds the independent mean-length points to the characteristic-length figure. That comparison reads the adjacent Module 7 repository; preserved source tables/hashes document the reference if that repository is unavailable. The last command assembles figures and the supporting review package; the individual A5 prose should be reviewed before submission.

## Interpretation and limits

κ is about 8×10⁻⁵ m²/s across the five records. ν is inconsistent, including a negative 100 s result. Uncertainties are conditional cycle/position estimates, not total systematic uncertainties. Long-period selections are provisional. Ambient is historical/assumed, geometry bounds are provisional, and finite-tip corrections exceed 5% at T4 for 300–500 s. Biot estimates are model-conditional. Full results, residuals, window sensitivity and exclusions remain visible in the Stage 6 reports.

The integrated 200 s comparison uses measured T1 as analytical boundary and a separately exported numerical TEC–rod simulation. Numerical coordinates are interpolated explicitly; the simulator feeds back rod T0 instead of the experimental TEC sensor. Requested-setpoint phase aligns sources. This is an approximate, same-data consistency comparison, not independent validation.

## AI assistance and review

Codex helped write acquisition extensions, analysis scripts, figures and draft documentation. The team supplied experimental runs, geometry, observations and simulator exports. AI assistance does not establish hardware verification or data acceptance. The author must review the scientific interpretation, source intervals, uncertainty assumptions and individual wording. Raw records were not replaced or extended with simulated measurements. The reviewed Git checkpoint must be committed, pushed and cited before submission.
