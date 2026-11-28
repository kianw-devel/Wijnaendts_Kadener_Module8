# A5 — Boundary control, Angström theory, and model comparison

**Wijnaendts · November 28, 2026**  
**Repository:** [Wijnaendts_Kadener_Module8](https://github.com/kianw-devel/Wijnaendts_Kadener_Module8)  
**Purpose:** individual written synthesis for A5. This README is the source document for the submitted PDF.

## Evidence and scope

The [S18.1–S18.10 evidence table](../s18_evidence/README.md) links the completed procedure evidence, raw files, stage results, and known departures. The [source manifest](../../data/module_08/a5_source_manifest.json) hashes the principal figures, tables, and raw records. The [Stage 6 audit](../stage_6/README.md) records the analysis status and the limitations that must remain visible.

The rod is 12.7 mm in diameter and the modeled length is 205 mm. T1 is the boundary sensor at x=0; T2–T5 are at 27.5, 50, 80, and 107.5 mm. T1 is not the TEC feedback sensor: the controller uses the separate TEC thermistor. The six-channel baseline averages 23.52 °C with a 0.67 °C spread, so it is an ambient estimate rather than independent room-air thermometry. Geometry bounds are still provisional.

The 100 s and 200 s pilots have the strongest settling evidence. The 300–500 s selections contain measured cycles, but the production audit does not demonstrate five cycles after a successful settling pass. Those intervals are therefore reported as provisional rather than silently promoted to qualified data.

## Part 1 — Evidence that the S18 procedure was followed

The evidence list for the PDF is:

1. [S18 evidence table](../s18_evidence/README.md), including one row for each step, its main result, source link, and departure.
2. [Stage 1 acquisition and sensor documentation](../stage_1/README.md), including the [sensor map](../sensor_map/README.md), controller source, and acquisition source.
3. [Stage 2 raw-PWM and repeatability evidence](../stage_2/README.md), including the [200 s](../stage_2/200s_repeatability/README.md) and [300 s](../stage_2/300s_repeatability/README.md) records.
4. [Stage 3 control comparison](../stage_3/README.md), its [common-setting table](../stage_3/comparison_tb14/tracking_comparison.csv), and the [preserved gain-trial log](../stage_3/updated_comparison/gain_trial_log.csv).
5. [Stage 4 pilot evidence](../stage_4/README.md): the retained 100 s interval is 1047.060–1547.060 s, cycles 11–15, and the retained 200 s interval is 1918.035–2918.035 s, cycles 10–14.
6. [Stage 5 production audit](../stage_5/README.md) and its [available-interval selection manifest](../stage_5/available_intervals/selection_manifest.csv), which document why the 300–500 s records remain provisional.
7. [Stage 6 analysis index and audit](../stage_6/README.md), including source hashes, spatial fits, validity checks, theoretical histories, and the integrated comparison.

Analysis outputs were generated from preserved raw CSVs and event files. The exact analysis checkpoint still needs review and commit; this report therefore identifies the current repository evidence without claiming that an already-pushed Git checkpoint contains every local analysis product.

## Part 2 — Measured boundary-control comparison

### Question 1. What made the measured TEC temperature track the setpoint, and why?

The raw-PWM tests show why an uncorrected sinusoidal command does not automatically produce the requested temperature. The measured heating susceptibility was

$$\chi_h=0.48724343\ {^\circ\mathrm C/PWM},$$

while the cooling susceptibility was

$$\chi_c=0.19566755\ {^\circ\mathrm C/PWM},\qquad r=\chi_h/\chi_c=2.49016.$$

Because heating and cooling have different gains, a zero-centered PWM command has a positive mean component in addition to its fundamental. The thermal system also attenuates higher harmonics. In the 100 s raw comparison, zero-centered PWM (ua=0, ub=50) produced a 4.124 °C fundamental and 0.468 °C residual amplitude. Positive-only PWM (ua=30, ub=10) produced a 1.197 °C fundamental and 0.046 °C residual amplitude. The residual fraction fell from about 11.3% to 3.9%. This supports reduced polarity-switching distortion, but the two trials also differ in amplitude and mean temperature, so polarity alone is not isolated.

![Boundary-control and raw-PWM evidence](../figures/module_08/01_boundary_control.png)

*Figure 1. Boundary control and raw-PWM evidence. The figure group is reproduced from the [Stage 2 comparison](../stage_2/updated_comparison/README.md) and [Stage 3 comparison](../stage_3/README.md). The raw-PWM results are diagnostic responses to applied PWM, not setpoint-tracking results.*

For the safe common-setting comparison, the requested signal was 40 ± 14 °C at periods of 100, 200, and 300 s. Static feedforward used

$$u_a=\frac{T_a-T_{room}}{\chi_h}=33.864\ \mathrm{PWM},\qquad
u_b=\frac{T_b}{\chi_h}=28.733\ \mathrm{PWM}.$$

The resulting command remained positive, spanning approximately 5.13–62.60 PWM. Feedforward correctly maps the calibration to a predicted mean and amplitude, but it cannot compensate for dynamic thermal attenuation and phase lag. The measured 100 s feedforward response had mean 38.565 °C, amplitude 3.482 °C, and lag 75.19°, rather than 40 °C, 14 °C, and zero lag.

Feedback used $e=T_{set}-T_{TEC}$:

$$u_P=K_p e,\qquad u_{PI}=K_p e+K_i\int e\,dt.$$

Negative commands received the measured cooling multiplier before saturation, and PI used conditional-integration anti-windup. The selected gains were $K_p=20$ PWM/°C and $K_i=0.5$ PWM/(°C s). The earlier gain trials and safety-limited attempts remain in the [trial log](../stage_3/updated_comparison/gain_trial_log.csv); the original ±16 °C target was reduced to the demonstrated safe 14 °C amplitude.

| 100 s method, 40 ± 14 °C | Kp | Ki | Mean error (°C) | Amplitude ratio | Phase lag (°) | RMS error (°C) |
|---|---:|---:|---:|---:|---:|---:|
| Feedforward | — | — | −1.435 | 0.249 | 75.19 | 9.681 |
| P only | 20 | 0 | −1.674 | 0.865 | 18.13 | 3.617 |
| Selected PI | 20 | 0.5 | −0.032 | 0.993 | 19.35 | 3.314 |

Mean error is measured mean minus requested mean. Amplitude ratio is measured fundamental amplitude divided by 14 °C. RMS error uses the measured TEC temperature and the recorded setpoint over the selected interval. The selected PI interval meets the retrospective screening values $|\mathrm{mean\ error}|\le1$ °C, amplitude ratio within 10% of one, and $|\mathrm{lag}|\le20°$; these were analysis criteria, not declared instructor requirements.

| Period (s) | Mean TEC (°C) | Amplitude (°C) | Amplitude ratio | Phase lag (°) | RMS error (°C) |
|---:|---:|---:|---:|---:|---:|
| 100 | 39.968 | 13.897 | 0.993 | 19.35 | 3.314 |
| 200 | 39.998 | 14.214 | 1.015 | 9.68 | 1.691 |
| 300 | 40.003 | 14.225 | 1.016 | 6.43 | 1.131 |

The same gains were carried from 100 to 300 s without retuning. Longer periods reduce phase lag and RMS error because the thermal plant has more time to follow the command. Integral action fixes the mean and improves amplitude, but it does not remove the plant’s dynamic delay: PI lag is slightly larger than P-only lag in the 100 s common comparison. The measured TEC track is therefore the result of feedforward scaling plus feedback correction, not proof that the TEC setpoint is the Angström boundary.

## Part 3 — Experiment, simulation, and theory

### Question 2. What do the characteristic lengths mean in T(x,t)?

Let $\theta=T-T_\infty$. For a uniform rod with axial conduction and linear lateral heat loss,

$$\frac{\partial\theta}{\partial t}=\kappa\frac{\partial^2\theta}{\partial x^2}-\nu\theta,$$

where $\kappa=k/(\rho c)$ has units m²/s and $\nu=hP/(\rho cA)$ has units s⁻¹. The measured T1 temperature supplies the boundary at x=0. The insulated-tip condition is $\partial T/\partial x(L,t)=0$.

For the stationary mean, $m^2=\nu/\kappa$ and

$$\overline T(x)=T_\infty+(a_0-T_\infty)
\frac{\cosh[m(L-x)]}{\cosh(mL)}.$$

For a harmonic boundary, write $s=q+iq'$ with

$$s^2=\frac{\nu+i\omega}{\kappa}.$$

The finite insulated-tip transfer is

$$\frac{H(x)}{H(0)}=\frac{\cosh[s(L-x)]}{\cosh(sL)}.$$

Far enough from the tip correction, this approaches $e^{-sx}$. Thus the oscillation amplitude decays as $e^{-qx}$ and its cosine phase shifts as $-q'x$. The characteristic lengths are therefore

$$\ell_{mean}=1/m,\qquad \ell_{amp}=1/q,\qquad \ell_{phase}=1/q'.$$

The mean length describes steady excess-temperature decay. The amplitude length is the distance for the oscillation amplitude to fall by a factor of $e$. The phase length is the distance for one radian of phase lag. For a fixed material, increasing the period lowers $\omega$, so the oscillation penetrates farther and accumulates less phase per unit distance. Sensor placement must balance measurable amplitude against enough spatial phase separation to fit a slope.

![Characteristic lengths](../figures/module_08/02_characteristic_lengths.png)

*Figure 2. Characteristic-length curves and measured points from the [Stage 6 validity analysis](../stage_6/validity_checks/mean_lengths_README.md). The independently fitted mean lengths are about 0.189–0.203 m, while the illustrative 200 s oscillation-derived reference mean length is about 0.313 m. This mismatch is important: the mean and oscillatory fits are an empirical reconstruction, not a fully validated single parameter pair.*

### Question 3. How do the measurements determine diffusivity and heat loss?

Each retained sensor temperature was fit at its recorded frequency with a constant plus sine and cosine. The spatial amplitude and phase regressions were then

$$\ln B=\ln B_0-qx,\qquad \phi=\phi_0-q'x.$$

Equating the real and imaginary parts of $s^2=(\nu+i\omega)/\kappa$ gives

$$q^2-q'^2=\frac{\nu}{\kappa},\qquad 2qq'=\frac{\omega}{\kappa},$$

so

$$\boxed{\kappa=\frac{\omega}{2qq'},\qquad \nu=\kappa(q^2-q'^2).}$$

The [spatial-fit report](../stage_6/spatial_fits/README.md) uses T1–T4 for the primary regression. T5 is retained as a diagnostic because its 100 s settling criterion was not met.

| Period (s) | q (m⁻¹) | q′ (m⁻¹) | κ (10⁻⁵ m²/s) | ν (10⁻³ s⁻¹) |
|---:|---:|---:|---:|---:|
| 100 | 19.073 ± 0.274 | 19.552 ± 0.285 | 8.424 ± 0.238 | −1.557 ± 0.404 |
| 200 | 13.651 ± 0.197 | 13.271 ± 0.186 | 8.671 ± 0.246 | 0.888 ± 0.061 |
| 300* | 11.384 ± 0.169 | 10.817 ± 0.262 | 8.504 ± 0.272 | 1.070 ± 0.510 |
| 400* | 10.228 ± 0.150 | 8.751 ± 0.147 | 8.776 ± 0.259 | 2.460 ± 0.179 |
| 500* | 9.336 ± 0.172 | 8.439 ± 0.368 | 7.974 ± 0.329 | 1.271 ± 0.662 |

\*Provisional intervals. The conditional uncertainties are one-standard-deviation fit estimates; they do not include all systematic effects such as ambient drift, sensor placement, contact resistance, finite-tip corrections, or model inadequacy.

![Spatial amplitude and phase fits](../figures/module_08/03_spatial_fits.png)

*Figure 3. Spatial amplitude and phase fits, finite-mean checks, and residuals from the [Stage 6 spatial-fit outputs](../stage_6/spatial_fits/README.md). The 200 s diffusivity is a useful reference, but the negative 100 s heat-loss estimate is qualitatively incompatible with passive positive-loss theory and is not silently repaired.*

The diffusivity estimates cluster near $8\times10^{-5}$ m²/s, while inferred heat loss is inconsistent across frequency. Relative to the 200 s reference, the 400 s $\nu$ differs by 8.33 combined conditional standard deviations under the saved calculation, and the 100 s result is negative. These are not total-error significance claims because the records and systematic uncertainties are not fully independent or represented.

The finite insulated-tip correction at T4 is 6.04%, 7.75%, and 9.66% at 300, 400, and 500 s. Each exceeds the chosen 5% approximation tolerance, so those simple semi-infinite slopes have finite-length limitations. The transverse Biot calculations are model-conditional estimates (about 0.00021–0.00038 using d/4); they do not independently validate h or k. These checks support retaining the measured sensors for the current analysis while treating the heat-loss estimates cautiously.

### Question 4. How well do theory, experiment, and simulation agree?

The integrated comparison uses the qualified 200 s measured interval, 1918.035–2918.035 s. It compares measured histories with an analytical reconstruction and a coupled numerical model at the base and downstream positions. The analytical boundary is anchored to measured T1, so agreement at T1 is partly imposed. T5 is used as a spatial holdout within the same record; this is a consistency check, not an independent experiment.

![Integrated history comparison](../figures/module_08/04_integrated_comparison.png)

*Figure 4. Measured, analytical, and numerical histories from the [Stage 6 integrated comparison](../stage_6/integrated_comparison/interpolated_comparison_README.md). The simulation samples are interpolated to approximate measured positions; they are not exact matched-node outputs.*

The analytical trace reproduces downstream attenuation reasonably: at T4 the measured amplitude is 2.524 °C versus 2.411 °C predicted. At T5, measured amplitude is 1.785 °C versus 1.612 °C predicted, and measured T1-to-T5 lag is 42.30 s versus 46.74 s predicted. This supports the qualitative Angström picture of attenuation and increasing delay with distance.

The numerical model disagrees at the boundary before downstream propagation. Its mean is 40.00 °C versus 37.465 °C measured, its amplitude is 13.108 °C versus 7.446 °C measured, and its setpoint-relative lag is 8.79° versus 35.77°. The simulation controls rod T0, while the experiment controls the separate TEC thermistor; the simulated ambient is 22 °C while the analysis uses about 23.5 °C. Approximate geometry, feedback-sensor choice, sensor lag, and model-default parameters therefore affect the comparison. The downstream mismatch cannot be assigned to diffusivity alone.

The numerical comparison is also position-approximate because exported simulation coordinates are interpolated to the measured sensor locations. Alternate interpolation changes downstream fundamentals by up to about 0.39 °C, which is a sensitivity result rather than a validated error bar.

Overall, experiment and theory agree on the main transport pattern: temperature oscillations decay with distance, phase delay grows downstream, and longer periods are easier to track. The data support a diffusivity scale more consistently than one frequency-independent heat-loss coefficient. The strongest conclusion is limited by incomplete 300–500 s settling evidence, ambient assumptions, finite-tip effects, conditional uncertainties, and the boundary mismatch between experiment and simulation.

## Conclusion and best next step

The control evidence shows that PI feedback substantially improves the measured TEC mean and amplitude, while period still controls the remaining phase lag. The Angström fits provide a clear interpretation of mean, amplitude, and phase lengths and produce a stable diffusivity scale, but the inferred heat loss is not consistent enough to claim a single fully validated parameter pair. The integrated theory comparison is useful as a consistency check, with T1 as the measured boundary, rather than independent validation.

The single most useful next measurement would be a repeated long-period record with independent room-temperature monitoring and a verified post-settling sequence at every retained sensor. That experiment would test whether the heat-loss discrepancy persists after reducing ambient and protocol uncertainty. No new measurement is required for this written synthesis, and no extension is claimed as completed here.

## Reproducibility links

- [Module 8 Angström derivation notes](../module_notes/module_08_angstrom.md)
- [Modeling and analysis instructions](../module_notes/module_08_modeling_app.md)
- [Figure index](../figures/module_08/README.md)
- [Stage 6 integrated comparison CSV](../stage_6/integrated_comparison/raw/pi_200s_kp7p843_ki0p19608.csv)
- [Stage 6 transport results](../stage_6/spatial_fits/transport_results.csv)
- [Stage 6 source and figure manifest](../../data/module_08/a5_source_manifest.json)

