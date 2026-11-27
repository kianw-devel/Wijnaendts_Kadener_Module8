# Stage 6 audit and analysis index

Audited against the full Stage 6 instructions supplied by the user. The analysis is saved and reproducible with the limitations below; this is not a claim that every production record or approximation meets the ideal protocol.

## Requirements and saved evidence

| Requirement | Saved evidence | Status |
|---|---|---|
| Raw sources, selected windows and per-sensor temporal fits | [100 s pilot](../stage_4/pilot_100s/README.md), [200 s pilot](../stage_4/pilot_200s/README.md), [300–500 s selections](../stage_5/available_intervals/README.md) | Saved; 300–500 s remain provisional |
| Amplitude decay and unwrapped phase versus position at all five periods | [Spatial fits](spatial_fits/README.md) | Saved, fixed T1–T4 sensor set; T5 excluded from parameter fits |
| q, q′, κ and ν with units and uncertainties | [Transport results](spatial_fits/transport_results.csv) | Saved; conditional uncertainties omit important systematics |
| Finite insulated-tip mean fit, μ=mL, m, length uncertainty and residuals | [Mean lengths](validity_checks/mean_lengths_README.md), [mean residuals](validity_checks/mean_profile_residuals.csv) | Saved; ambient assumed, short-array constraint and incomplete stationarity limit inference |
| Compare m with Module 7 and √(q²−q′²) | [Mean comparison](validity_checks/mean_lengths_README.md) | Saved; Module 7 source itself is provisional; no real positive-loss m at 100 s |
| Choose one reference pair and compare frequencies | [Reference justification](validity_checks/mean_lengths_README.md), [frequency comparison](frequency_consistency.csv) | 200 s pair retained illustratively; no claim of a compatible pooled estimate |
| Three theoretical length curves over 100–500 s, fitted points/errors, period ticks and L | [Length figure](validity_checks/characteristic_lengths.png) | Saved; independently fitted mean points included, conditional bands explained |
| Theoretical histories at five measured rod positions | [Histories](temperature_histories/README.md) | Saved at qualified 200 s; default 300 s rejected for insufficient settling evidence |
| Overlay measurements from the same interval and identify agreement/discrepancy | [Overlay and metrics](temperature_histories/README.md) | Saved, measured T1 supplies boundary; same-data consistency check |
| Integrated measured/analytical/numerical comparison, base plus two downstream positions | [Integrated comparison](integrated_comparison/interpolated_comparison_README.md) | Saved with explicitly interpolated simulation coordinates; approximate matching only |
| Align numerical simulation and experiment by requested-setpoint phase | [Alignment provenance](integrated_comparison/integrated_provenance.json) | Saved; boundary lag differences remain visible |
| Finite-length and transverse Biot checks | [Validity checks](validity_checks/README.md) | Conditional checks saved; no independent measured h or k validation claimed |
| Runnable analysis, source hashes and linked outputs | Commands below, [artifact checks](artifact_checks.csv) | 58 local-link/source-hash checks passed at audit time; Git checkpoint still needed |

Temporal scripts use a*sin(ωt)+b*cos(ωt). For the required cosine convention, φ=atan2(−a,b); the stored sine-phase differs by the constant π/2. Spatial phase slopes and phase differences are unchanged by this conversion. The integrated script uses the cosine/complex convention explicitly.

## Conclusions that must remain visible

- The oscillatory fits give similar diffusivity magnitudes but inconsistent inferred heat loss. Against the 200 s reference, the 400 s ν differs by 8.33 combined conditional SDs; 100 s differs by −5.99 and gives negative loss. These are comparisons using incomplete conditional errors and independent-record assumptions, not total-error significance claims. The 400 s point has the largest standardized ν discrepancy under that convention; the 100 s result is qualitatively incompatible with positive-loss theory. Window sensitivity, finite-tip bias, coordinate errors and model inadequacy prevent a definitive total-uncertainty ranking.
- For retained T4, the exact complex insulated-tip correction relative to the semi-infinite expression is 6.04%, 7.75% and 9.66% at 300, 400 and 500 s. These exceed the stated 5% analysis tolerance; those inferred parameters must be described as limited semi-infinite estimates. T5 is checked separately and is not silently added to the regression. A finite nonlinear oscillatory refit is optional in the instructions, not a mandatory additional task.
- The mean profile and oscillations imply different mean-decay lengths. The theoretical histories use an independently fitted finite mean and oscillatory q,q′, so they are an empirical two-part reconstruction, not validation of one perfectly consistent physical pair.
- The simulation’s rod-base mean, amplitude and phase differ from experiment before any downstream comparison. Feedback sensor, ambient and model-default parameters differ. Those effects cannot be called a rod-diffusion error alone.
- Numerical downstream traces are interpolated between exported model sensors. The alternate interpolation quantifies method sensitivity only; it is not a validated error bound. This approximately addresses the requested position match and must not be described as exact matched-node simulation.
- The raw files were not replaced with cleaned data or simulated extensions. The 300–500 s selections remain measured but provisional; no missing cycles or acceptance results were fabricated.

## What is still unresolved

1. **Data limitations, to disclose rather than erase:** insufficient five-post-settling-cycle evidence at 300–500 s; historical/assumed ambient; provisional geometry bounds; incomplete systematic uncertainty; Module 7 stationarity shortcoming.
2. **Simulation approximation:** fixed exported coordinates require interpolation. Exact matched-node output would remove this ambiguity, but the present approximation is explicitly documented. Acceptance by the instructor is not assumed.
3. **Submission review:** the [S18 evidence table](../s18_evidence/README.md), [four figure groups](../figures/module_08/README.md), [modeling note](../module_notes/module_08_modeling_app.md), and [A5 review draft](../assessments/a5_angstrom_derivation_plan.md) are assembled. Review the individual interpretation and captions, then commit/push and cite that exact checkpoint. The current uncommitted analysis must not be described as already present in the repository HEAD.

No additional physical experiment is required to finish documenting the available results. A5 should report these limitations and the best next measurement/model change, rather than claim the original production criteria were all met.

## Reproduce Stage 6

From the Module 8 repository root, with Python, NumPy and Matplotlib installed:

```bash
python3 python/analysis/fit_production_spatial.py
python3 python/analysis/check_characteristic_lengths.py
python3 python/analysis/complete_mean_lengths.py
python3 python/analysis/compare_theoretical_histories.py
python3 python/analysis/inspect_stage6_simulation.py
python3 python/analysis/integrate_interpolated_simulation.py
python3 python/analysis/audit_stage6.py
```

Order matters: the mean-length script adds independent fitted points to the initial characteristic-length figure. The mean comparison also reads the adjacent Module 7 repository; a hashed source table is preserved under validity_checks. Graphical previews and CSV derivatives remain analysis products, not replacement raw measurements.
