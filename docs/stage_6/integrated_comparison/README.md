# Coupled-simulation availability check

Latest result: [integrated comparison with explicitly interpolated simulation](interpolated_comparison_README.md). The comparison is now saved; coordinate interpolation and configuration differences remain limitations.

Update: a 200 s PI export has now been saved and inspected. See [new export results](simulation_export_README.md). The earlier inventory below describes the files available before this addition. The new run resolves the period mismatch but not the sensor-coordinate mismatch.

Checked the Module 8 repository for simulator CSV headers and export metadata. Only two coupled TEC–rod exports were found:

| Saved export | Period | Controller | Suitable for the current 200 s comparison? |
|---|---:|---|---|
| [P-only](../../stage_3/focused_simulation/raw/p_only_100s_kp8.csv) | 100 s | Kp=8 %/°C; I and D off | No: different period and sensor positions |
| [PI](../../stage_3/focused_simulation/raw/pi_100s_kp8_ki0p196.csv) | 100 s | Kp=8 %/°C, Ki=0.196 %/(°C s); D off | No: different period and sensor positions |

Both exports have diameter 0.0127 m, modeled span 0.205 m and ambient 22 °C. Their sensor fractions are 0, 0.12, 0.28, 0.48, 0.72 and 0.95: positions 0, 0.0246, 0.0574, 0.0984, 0.1476 and 0.19475 m. These do not match the experimental positions 0, 0.0275, 0.0500, 0.0800 and 0.1075 m. The simulator controls rod T0; the experiment controls a separate embedded TEC sensor. Metadata describe settings at export, not a guaranteed complete setting history.

The original 100 s exports remain useful for the focused Stage 3 control comparison. They must not be relabeled as 200 s or time-stretched to manufacture matching records. No matched integrated figure has been claimed or generated from them.

## Next simulation required

The analytical/experimental comparison currently uses the qualified **200 s pilot**, Arduino interval 1918.035–2918.035 s. See [temperature-history analysis](../temperature_histories/README.md).

For a matching numerical export, use the coupled TEC–rod model at period 200 s, mean 40 °C, amplitude 14 °C, diameter 12.7 mm and modeled analysis span 205 mm. Experimental gains are Kp=20 PWM/°C and Ki=0.5 PWM/(°C s); if simulator units are percent duty, these convert to Kp=7.84314 %/°C and Ki=0.196078 %/(°C s). Disable derivative action. The difference in feedback sensor remains a model limitation even with converted gains.

Use measured positions if the simulator permits them. Otherwise preserve its actual coordinate metadata; do not pretend a nearby modeled sensor occupies an experimental position. A spatial interpolation can be considered only with documented method and uncertainty, or a numerical implementation can explicitly sample the measured positions. The integrated display requires the rod boundary and at least two matched downstream positions.

Ambient 23.5 °C is the historical estimate used in the current analytical comparison, not an independent contemporaneous air measurement; retain that limitation if using it as a simulation input. Record every actual simulator parameter rather than inferring unexported values. Keep initial transients, establish repeatable behavior, and save the exported CSV with at least three complete settled periods for the comparison; retain five where applying the production criterion. A screenshot alone is insufficient for quantitative fits.

Align the eventual simulation and experiment using requested-setpoint phase, preserving any rod-boundary phase discrepancy. The analytical reconstruction remains tied to measured T1. Report parameters as measured, fitted or assumed and label the simulation distinctly from measurements.

## Status

Available: theoretical-only histories, experiment–theory overlay and residuals. A same-period numerical export is now available; documented matched downstream sensor coordinates remain unresolved. No physical apparatus run is required for this remaining simulation task.
