# Final thermal-transport analysis

**Team: Benjamin Nakash-Kadener and Kian Wijnaendts · November 30, 2026**  
[Repository](https://github.com/kianw-devel/Wijnaendts_Kadener_Module8)  
**Frozen analysis checkpoint: pending review, commit and push.** The current uncommitted report is not submission-ready evidence of a frozen checkpoint.

## Result and qualification

The available Angstrom data yield similar diffusivity scales but inconsistent side-loss estimates. The qualified 200 s record is the representative positive-loss case, not a pooled result. With the stated nominal material inputs, it gives **k≈210±9 W/(m K)** and **effective h≈6.82±0.49 W/(m² K)**. These errors are conditional cycle/position/material-scenario SDs; unresolved systematic errors prevent a claim of final absolute accuracy. The inferred conductivity is higher than the published nominal comparisons. At 100 s the negative inferred loss is nonphysical; 300–500 s contain five measured cycles but lack demonstrated five-post-settling-cycle acceptance.

## Apparatus, boundary, data and control

Arduino acquires the TEC thermistor on A0 and five rod thermistors on A1–A5. Python records synchronized measurements and runs P/PI feedback using the embedded TEC temperature. Signed PWM through the H-bridge sets heating/cooling; negative feedback commands receive the measured cooling multiplier before saturation, with PI anti-windup. Raw diagnostic PWM omits feedback and compensation. Existing zero-output stop and temperature interlocks remain part of acquisition; software analysis is not a new safety test.

The first rod sensor T1 defines x=0 and is the measured model boundary. It is distinct from both the requested TEC setpoint and embedded TEC thermistor. The diameter is d=0.0127 m; analysis length L=0.205 m. T1–T5 positions are 0, 0.0275, 0.0500, 0.0800 and 0.1075 m. The [sensor map](../../docs/sensor_map/README.md) records provisional bounds. The baseline six-sensor mean 23.52 °C is an apparatus estimate of ambient, not independent air thermometry or proof of a multi-temperature common-bath calibration.

The [S18 evidence table](../../docs/s18_evidence/README.md) links all acquisition/control steps and departures. Selected PI gains are Kp=20 PWM/°C and Ki=0.5 PWM/(°C s). The actual comparison drive was 40±14 °C after safety-limited attempts at ±16 °C. At 100 s, feedforward/P/PI amplitude ratios were 0.249/0.865/0.993, mean errors −1.435/−1.674/−0.032 °C, and lags 75.19/18.13/19.35°. PI corrected mean/amplitude but did not reduce phase lag relative to P. Retrospective tracking tolerances were 1 °C mean error, 10% amplitude error and 20° lag; they were not predeclared acquisition criteria. [A5](../../docs/assessments/a5_angstrom_derivation_plan.md) retains initial/tuned trials, waveform-shape evidence and the focused control simulation.

## Governing model and inference

For constant cross-section and properties, Fourier conduction Q=−kA∂T/∂x and side cooling hP dx(T−T∞) give

$$\rho cA\frac{\partial T}{\partial t}=kA\frac{\partial^2T}{\partial x^2}-hP(T-T_\infty).$$

Define θ=T−T∞, κ=k/(ρc) and ν=hP/(ρcA). Then

$$\frac{\partial\theta}{\partial t}=\kappa\frac{\partial^2\theta}{\partial x^2}-\nu\theta.$$

Assumptions are transverse uniformity, constant properties, linear uniform side loss and a stationary surrounding temperature. For an oscillatory solution proportional to exp[iωt−(q+iq′)x],

$$i\omega=\kappa(q+iq')^2-\nu,\quad 2\kappa qq'=\omega,\quad\nu=\kappa(q^2-q'^2).$$

Each temperature is first fitted to a constant plus sine/cosine at the recorded frequency. Spatial fits of ln B and unwrapped cosine phase have slopes −q and −q′. The phase convention is T=a+B cos(ωt+φ); from sine/cosine coefficients α,β, φ=atan2(−α,β). Unwrapping avoids artificial 2π slope jumps. The primary regression uses the fixed T1–T4 set; T5 is checked separately because it failed the selected 100 s settling test.

$$\boxed{\kappa=\frac{\omega}{2qq'},\quad\nu=\kappa(q^2-q'^2),\quad k=\rho c\kappa,\quad h=\frac{\nu\rho cA}{P}=\frac{\nu\rho cd}{4}.}$$

q,q′ have units m⁻¹; κ is m²/s; ν is s⁻¹. Since ρc is J/(m³ K), k has units J/(m K s)=W/(m K). Multiplying νρc by A/P (metres) gives W/(m² K) for h. Geometry gives A=πd²/4 and P=πd; their uncertainties are correlated through d.

## Material properties and uncertainty

Use nominal ρ=2700 kg/m³ and c=896 J/(kg K). Kaiser gives density and T6 conductivity 167 W/(m K), and a 100 °C specific-heat value whose English-unit conversion supports the c input. The nominal conductivity is a comparison, never an input adjusted to match our measured slopes. [Kaiser Aluminum technical data](https://online.kaiseraluminum.com/depot/PublicProductInformation/Document/1011/Kaiser_Aluminum_Soft_Alloy_Tube.pdf).

NIST's published 6061-T6 polynomials evaluated at their 300 K upper limit give k≈155.32 W/(m K) and c≈953.86 J/(kg K). They were not extrapolated to hotter measurements. The nominal conductivity span 155.3–167 is a source comparison, not a certified acceptance range for this rod. [NIST correlation](https://www.nist.gov/mml/acmd/aluminum-6061-t6-uns-aa96061).

Four thousand joint Monte Carlo draws resample five cycles across channels and perturb the Part I position bounds, preserving q/q′ covariance. Each draw converts κ,ν to k,h with a shared density, specific heat and diameter. Uniform density ±1% and specific heat ±5% bounds are analyst assumptions, not certified source uncertainty. Diameter ±0.025 mm is provisional; mean-fit L uses ±1 mm. Period is treated exact because clock uncertainty was not measured. Existing independent coordinate perturbations neglect shared-endpoint correlations. These conditional errors omit contact/calibration, nonstationarity and model bias. Using NIST's c instead raises k and h by 6.46%, demonstrating material sensitivity outside the nominal ±5% scenario. Full inputs, units, bounds, percentiles and source hashes are in [Part II](../../../Part%20II/README.md).

## Five-period results

| Period (s) | q (m⁻¹) | q′ (m⁻¹) | κ (10⁻⁵ m²/s) | ν (10⁻³ s⁻¹) | k (W/(m K)) | h (W/(m² K)) |
|---|---:|---:|---:|---:|---:|---:|
| 100 | 19.073 | 19.552 | 8.424 | -1.557 | 203.8 ± 8.4 | -11.96 ± 3.07 |
| 200 | 13.651 | 13.271 | 8.671 | 0.888 | 209.8 ± 8.6 | 6.82 ± 0.49 |
| 300* | 11.384 | 10.817 | 8.504 | 1.070 | 205.7 ± 9.0 | 8.22 ± 3.87 |
| 400* | 10.228 | 8.751 | 8.776 | 2.460 | 212.3 ± 8.8 | 18.90 ± 1.46 |
| 500* | 9.336 | 8.439 | 7.974 | 1.271 | 192.9 ± 9.6 | 9.77 ± 4.96 |

*Long-period selections are provisional. All errors above are conditional SDs under the stated assumptions. [Complete table](../../../Part%20II/results/parameter_table.csv) also gives fitted-quantity errors and [saved joint samples](../../../Part%20II/results/provenance.json) document reproducibility.

![Dimensional transport estimates](../../../Part%20II/results/physical_properties.png)

*Source intervals: 100 s 1047.060–1547.060; 200 s 1918.035–2918.035; 300 s 458.638–1958.638; 400 s 121.307–2121.307; 500 s 26.416–2526.416 s, from the files identified in [provenance](../../../Part%20II/results/provenance.json). All use five measured cycles; only the shorter pilots have the recorded qualification evidence. Shared material assumptions correlate cross-period errors and must not be treated as independent when pooling.*

Conductivities are about 16–27% above 167 W/(m K); the material scenario alone does not remove this discrepancy. Do not tune density, heat capacity, geometry or fit windows merely to obtain the literature value. The 200 s h is of a plausible still-air heat-transfer order, whereas the negative 100 s h cannot describe passive cooling. A broad 2–25 W/(m² K) still-air scale is used only as a heuristic, not a measured acceptance band or an apparatus-specific correlation. Radiation and other losses are absorbed in an effective linear h, so a plausible number is not proof of pure convection.

The 400 s ν is the largest standardized departure from the 200 s reference under Part I's conditional independent-record calculation (~8.33 combined SD); 100 s is qualitatively incompatible with positive loss. A single pooled ν or h is therefore not justified. Similar κ magnitudes do not establish accuracy. [Window sensitivity](../../../Part%20II/results/window_sensitivity.csv) compares last-three-cycle and drift-inclusive fits without replacing the original selection.

## Mean profile, finite tip and radial validity

The finite mean satisfies T(0)=a₀ and ∂T/∂x(L)=0:

$$\overline T(x)-T_\infty=(a_0-T_\infty)\frac{\cosh[m(L-x)]}{\cosh(mL)}.$$

Independently fitted μ=mL is about 1.01–1.09 and m about 4.94–5.30 m⁻¹. At 200 s, m²≈26.81 m⁻² versus periodic ν/κ≈10.24 m⁻². Their mismatch is not erased by using a common fitted value. Multiplying the stationary m² by the periodic k gives another conditional effective h, not an independent direct measurement. The earlier Module 7 fit is also provisional because stationarity was not established. [Mean comparison and residuals](../../docs/stage_6/validity_checks/mean_lengths_README.md).

For s=q+iq′ the exact finite harmonic transfer is Hfinite=cosh[s(L−x)]/cosh(sL); the semi-infinite transfer is Hsemi=e⁻ˢˣ. Their ratio is

$$\frac{H_{\mathrm{finite}}}{H_{\mathrm{semi}}}=\frac{1+e^{-2s(L-x)}}{1+e^{-2sL}}.$$

The updated [sensor-by-sensor check](../../../Part%20II/results/finite_tip_checks.csv) uses fitted parameters and measured geometry. T4 corrections are 6.04%, 7.75%, 9.66% at 300, 400, 500 s, exceeding the stated 5% complex-error tolerance. Near-tip effects increase with x and longer periods; large qL alone is insufficient. These corrections limit the semi-infinite slope estimates, rather than certifying that all retained sensors satisfy the approximation. The analytic history uses the finite harmonic transfer.

For a circular rod, Bi⊥=h(A/P)/k=hd/(4k). At 200 s the periodic estimate is about 0.000103, while the independent mean-profile relation gives about 0.000270; radius-based values are twice these. Both are much smaller than 0.1 and conditionally support transverse uniformity. Negative 100 s Bi from negative h is invalid, not evidence of better uniformity. The check assumes the same effective-loss model; it does not independently validate convection or the finite-length approximation. [Updated mean/periodic/Biot table](../../../Part%20II/results/final_validity_checks.csv).

## Measured/model histories and residuals

Reuse the qualified 200 s record. The [measured-boundary reconstruction](../../docs/stage_6/temperature_histories/README.md) uses measured T1 mean, amplitude and phase, an independent finite-mean fit and finite harmonic transfer. Measured T4 amplitude is 2.524 °C versus 2.411 predicted. Held-out T5 amplitude is 1.785 versus 1.612 °C, with lag from T1 42.30 versus 46.74 s and RMS residual about 0.275 °C. T1 agreement is imposed; T2–T4 contributed to fitting. This is a same-record consistency check, not independent validation of κ,ν. Independently fitted mean and harmonic parameters do not constitute a single consistent PDE parameter pair.

![Analytical reconstruction and coupled simulation](../../docs/stage_6/integrated_comparison/integrated_comparison.png)

*Measurement 1918.035–2918.035 s; numerical export 1400–2400 s; three displayed cycles within five-cycle metric intervals. Sources align by requested-setpoint phase. The analytical boundary is measured T1. Numerical traces are explicitly interpolated between fixed exported coordinates; see [mapping and metrics](../../docs/stage_6/integrated_comparison/interpolated_comparison_README.md). No simulated trace is labeled measured.*

The coupled simulation reproduces attenuation and delay but its base already differs: mean 40.00 versus 37.465 °C measured, amplitude 13.108 versus 7.446 °C, lag 8.79° versus 35.77°. Feedback is simulated rod T0 versus physical TEC, and ambient/default dynamics differ. Downstream discrepancies cannot be assigned to rod diffusivity alone. Alternative interpolation changes downstream fundamentals by up to about 0.39 °C, a method sensitivity rather than a validated uncertainty bound.

## Systematic errors and likely bias

| Source | Effect and direction where justified |
|---|---|
| Position scale and shared endpoints | Overestimating all separations by factor f makes q,q′ smaller by 1/f and κ larger by f²; ν is unchanged under a pure common scale; therefore k rises by f² while h is unchanged if d/material are fixed. Differential errors can change q²−q′² strongly. |
| Finite tip | Reflections can flatten amplitude decay and change phase. Reducing q alone would increase κ; actual joint q/q′ and h bias needs the complex correction, not a universal sign. |
| Incomplete settling | Mean drift leaks into fitted fundamental/phase. Sign depends on phase/window; longer-period ν and h are especially fragile because q²−q′² subtracts similar quantities. |
| Ambient drift/temperature estimate | Overestimating ambient generally makes the normalized stationary profile steeper and increases fitted m. Oscillatory offsets alone cancel, but time-varying ambient does not. |
| Contact and sensor lag | A farther sensor with greater lag can increase fitted q′ and lower κ if q is unchanged; amplitude attenuation at that sensor can increase q. Uniform equal sensor lag cancels in spatial differences. |
| Material properties | Overestimating ρ or c scales both k and h upward proportionally. Temperature dependence/alloy verification are not fully included in nominal conditional errors. |
| Nonuniform side loss and radiation | Fitted h becomes an effective averaged loss, not a universal convection coefficient. Omitted radiative loss can raise effective h above convection alone. |
| Phase wrapping/base distortion | An incorrect 2π branch can create a false slope; harmonic distortion gives structured temporal residuals. No generic bias direction is warranted. |

## Conclusion and reproducibility

The experiment demonstrates amplitude attenuation and spatial phase delay and shows PI correcting actuator mean/amplitude tracking. The inferred diffusivity scale is more consistent than the side-loss rate. The representative 200 s conversion is approximately k=210 W/(m K), effective h=6.8 W/(m² K), with conditional errors given above; it is not proof that the true material conductivity exceeds the literature value. Absolute accuracy and one shared heat-loss coefficient remain unsupported because of incomplete settling, material assumptions, finite-tip bias and mean/oscillation disagreement.

The most useful next measurement is a repeated long-period record with independent ambient monitoring and verified post-settling cycles. That would test whether the loss disagreement persists before adding model complexity. It was not performed.

[Exact reproduction command and analysis](../../../Part%20II/README.md) · [source hashes and joint-sampling configuration](../../../Part%20II/results/provenance.json). A fresh deterministic rerun is checked by the verification script. Codex assisted with code, figures, source lookup and draft prose; the team supplied measurements, geometry and simulator exports. AI assistance does not certify the hardware checks, uncertainty assumptions or individual understanding. Raw files were not overwritten or synthetically extended. Review, frozen pushed checkpoint and the final presentation/export remain submission tasks.
