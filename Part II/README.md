# Module 8, Part II — Results and reproducibility

Completed analysis of the available data; limitations remain. No raw measurements were changed.

## Stage 1: physical properties

| Period (s) | k (W/(m K)) | Effective h (W/(m² K)) | Status |
|---|---:|---:|---|
| 100 | 203.8 ± 8.4 | -11.96 ± 3.07 | pilot-qualified, model limits |
| 200 | 209.8 ± 8.6 | 6.82 ± 0.49 | pilot-qualified, model limits |
| 300 | 205.7 ± 9.0 | 8.22 ± 3.87 | provisional settling |
| 400 | 212.3 ± 8.8 | 18.90 ± 1.46 | provisional settling |
| 500 | 192.9 ± 9.6 | 9.77 ± 4.96 | provisional settling |

Errors are conditional Monte Carlo SDs under stated cycle/position/material assumptions, not total uncertainty. Negative h is retained as an invalid positive-loss inference, not a physical convection coefficient.

![Dimensional properties](results/physical_properties.png)

[Complete parameter table](results/parameter_table.csv) · [material sources and uncertainty assumptions](material_sources.md) · [dimensional results/intervals](results/physical_properties.csv) · [window sensitivity](results/window_sensitivity.csv) · [source hashes](results/provenance.json)

## Stage 2: checks

[Mean versus periodic loss and Biot checks](results/final_validity_checks.csv); [all sensor finite-tip corrections](results/finite_tip_checks.csv). The 200 s positive-loss result is used as a representative qualified record, not a pooled final value. Conductivity exceeds the published nominal references. Finite-tip bias and incomplete settling limit the longer periods. The 100 s negative h invalidates a positive-loss interpretation there. Existing [measured-boundary reconstruction](../Part%20I/docs/stage_6/temperature_histories/README.md) and [integrated simulation](../Part%20I/docs/stage_6/integrated_comparison/interpolated_comparison_README.md) are reused.

## Stage 3 and final report

[Systematic-error discussion and final thermal-transport report](../docs/assessments/final_thermal_transport_analysis.md). The report includes the results, derivation, uncertainty, accepted-value comparison, boundary/control distinction, residuals, validity checks, AI assistance and limitations.

## Reproduce

From the repository root:

```bash
MPLCONFIGDIR=/tmp/module8-matplotlib python3 "Part II/analysis/analyze_part_ii.py"
python3 "Part II/analysis/verify_part_ii.py"
```

Requires NumPy and Matplotlib. The analysis reads unchanged Part I raw sources, refits per-cycle amplitudes/phases, resamples cycles jointly across sensors, perturbs positions, and converts each joint draw to k/h. The shared draw preserves q/q′ and k/h covariance. Four thousand draws use a fixed seed. Diameter is shared between A and P; h uses d/4 rather than treating A and P as independent. Saved joint samples allow inspection; percentile ranges are conditional scenario ranges, not calibrated coverage.

## Remaining user review/submission

- Review material assumptions, geometry bounds, data limitations and scientific interpretation.
- Commit and push the reviewed files, then cite that exact checkpoint in both final PDFs. No commit or push was performed.
- Prepare/export the final slides and write-up and rehearse the oral defense. No PDF or slides were generated in this analysis step.
