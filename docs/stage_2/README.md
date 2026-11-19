# Stage 2: Uncompensated sinusoidal PWM

## S18.3: Zero-centered experiment

Applied command: u(t) = 50 sin(2πt/period) PWM counts, with ua=0 and no feedback or heating/cooling compensation. All six temperatures and applied signed PWM are preserved in the raw files. Positive PWM heats; negative PWM cools.

| Period (s) | Mean − room (°C) | Fundamental amplitude (°C) | Phase lag relative to applied PWM (°) | Selected evidence |
|---:|---:|---:|---:|---|
| 100 | 6.568 | 4.128 | 74.688 | [November 9, cycles 3–4](figures/period_100s.png) |
| 200 | 6.661 | 6.753 | 59.364 | [November 18, cycles 2–4](200s_repeatability/README.md) |
| 300 | 6.271 | 8.638 | 49.827 | [November 18, cycles 2–4](300s_repeatability/README.md) |

The 100 s reference is the earlier six-sensor ambient estimate of 23.52 °C; the new 200/300 s files log 22 °C. These are not independently verified room measurements. The 100 s historical fit includes linear drift; the 200/300 s fits use a constant plus sine and cosine. The new intervals are approximately repeatable TEC cycles with small remaining mean drift, not a claim that every rod channel has reached a settled periodic state.

![200 s measured temperature, PWM and residual](200s_repeatability/200s_fit.png)

![300 s measured temperature, PWM and residual](300s_repeatability/300s_fit.png)

Temperature amplitude increases from 4.13 to 6.75 to 8.64 °C as period increases. Constant PWM amplitude therefore does **not** produce constant temperature amplitude. Phase lag in degrees decreases at longer periods. Unequal heating/cooling response produces unequal excursions and departures from a sine wave.

## Six-case one-lump simulation

Supplied model settings: room and initial temperature 22 °C, thermal relaxation time 80 s, χh=0.46 °C/PWM, ua=0 and ub=50 PWM. These are offline numerical solutions of the same one-lump equation; they are not course-GUI exports.

| Period (s) | χc (°C/PWM) | Mean − room (°C) | Fundamental amplitude (°C) | Phase lag (°) | Residual amplitude (°C) |
|---:|---:|---:|---:|---:|---:|
| 100 | 0.23 | 3.6606 | 3.3658 | 78.748 | 0.23975 |
| 100 | 0.46 | 0.0000 | 4.4878 | 78.748 | 0.00000 |
| 200 | 0.23 | 3.6606 | 6.3773 | 68.303 | 0.47328 |
| 200 | 0.46 | 0.0000 | 8.5031 | 68.303 | 0.00000 |
| 300 | 0.23 | 3.6606 | 8.8405 | 59.170 | 0.69518 |
| 300 | 0.46 | 0.0000 | 11.7874 | 59.170 | 0.00000 |

![Aligned simulated PWM, temperature and residual](six_case_simulation/300s_aligned_branch_comparison.png)

At fixed period, equalizing χc and χh removes the mean shift and even-harmonic distortion, increases the fundamental amplitude, and leaves fundamental phase lag unchanged. At fixed susceptibilities, longer periods increase amplitude and decrease phase lag; the ideal mean shift is independent of period. Unequal-branch residuals repeat twice per PWM cycle.

## Why the mean is above room temperature

Zero mean PWM does not imply zero mean thermal forcing. The measured heating susceptibility is about 2.49 times the cooling susceptibility, so equal positive and negative commands produce net warming. In the sign-dependent model,

```math
\chi(u)u=\frac{u_b}{2}(\chi_h+\chi_c)\sin(\omega t)
+\frac{u_b}{2}(\chi_h-\chi_c)|\sin(\omega t)|.
```

Averaging the settled energy balance gives

```math
\overline T-T_{\rm room}=\frac{u_b(\chi_h-\chi_c)}{\pi}.
```

Historical measured slopes predict about 4.64 °C warming at ub=50; measured rises are about 6.3–6.7 °C. The model reproduces the warming direction and frequency trends, but historical gains, attached-rod dynamics, ambient uncertainty and remaining drift limit quantitative agreement.

## Equal-susceptibility derivation

Conservation of energy gives

```math
C\frac{dT}{dt}=P_u u-H(T-T_{\rm room}).
```

Divide by H and define τth=C/H, χ=Pu/H and θ=T−Troom. For u=ub sin(ωt),

```math
\tau_{\rm th}\dot\theta+\theta=\chi u_b\sin(\omega t).
```

Take θp=a sin(ωt)+b cos(ωt). Substitution gives

```math
(a-\omega\tau_{\rm th}b)\sin(\omega t)
+(b+\omega\tau_{\rm th}a)\cos(\omega t)
=\chi u_b\sin(\omega t).
```

Matching coefficients and solving,

```math
b=-\omega\tau_{\rm th}a,\qquad
 a=\frac{\chi u_b}{1+(\omega\tau_{\rm th})^2},\qquad
 b=-\frac{\chi u_b\omega\tau_{\rm th}}{1+(\omega\tau_{\rm th})^2}.
```

Adding the homogeneous solution and imposing T(0)=Troom gives

```math
T(t)=T_{\rm room}+B\sin(\omega t-\delta)+D e^{-t/\tau_{\rm th}},
```

```math
\boxed{B=\frac{\chi u_b}{\sqrt{1+(\omega\tau_{\rm th})^2}}},\qquad
\delta=\tan^{-1}(\omega\tau_{\rm th}),\qquad
D=\frac{\chi u_b\omega\tau_{\rm th}}{1+(\omega\tau_{\rm th})^2}.
```

At t=0, the sinusoidal term is −D, so the temperature equals room temperature. The homogeneous term satisfies τth d(D exp(−t/τth))/dt+D exp(−t/τth)=0; the matched coefficients verify the forced equation. Startup decays, leaving the settled sinusoid.

This is a first-order low-pass response: at low frequency B approaches χub and phase lag approaches zero; at high frequency B falls approximately as 1/ω and phase lag approaches 90°. The parallel-RC analogy uses voltage θ, current Pu u, resistance 1/H and capacitance C, giving RC=C/H=τth.

![300 s equal-branch analytical/numerical check, startup and settled cycle](six_case_simulation/300s_equal_branch_verification.png)

The 300 s equal-branch numerical and analytical traces agree to 2.2×10⁻¹³ °C. [Saved full trace and verification](six_case_simulation/README.md).

## S18.4: Positive-only comparison

The positive-only trial used ua=30 and ub=10 PWM at 100 s, giving positive, unclipped commands of 20–40 PWM. The earlier ua=100, ub=50 pilot hit the host temperature stop; its raw record remains saved. The amplitude reduction is retained in the comparison.

Common fit: Tfit=a+b sin(ωt)+c cos(ωt), with no drift subtraction. Residual amplitude is half the residual peak-to-peak range, not RMS.

| Measured 100 s drive | ua (PWM) | ub (PWM) | Fundamental amplitude (°C) | Residual amplitude (°C) |
|---|---:|---:|---:|---:|
| Zero-centered | 0 | 50 | 4.1240 | 0.4679 |
| Positive-only | 30 | 10 | 1.1972 | 0.0464 |

![Measured waveform comparison](updated_comparison/experimental_waveforms.png)

Both measured-parameter simulations use room=23.52 °C, χh=0.48724343 °C/PWM, χc=0.19566755 °C/PWM and τth=97 s, with the applied commands above.

| Simulated 100 s drive | ua (PWM) | ub (PWM) | Fundamental amplitude (°C) | Residual amplitude (°C) |
|---|---:|---:|---:|---:|
| Zero-centered | 0 | 50 | 2.7643 | 0.2510 |
| Positive-only | 30 | 10 | 0.7889 | 0.0000 |

![Measured-parameter simulated waveforms](updated_comparison/one_lump_simulation.png)

Positive-only PWM reduces measured residual amplitude relative to the fundamental from about 11.3% to 3.9%. The constant heating-branch model predicts a pure settled sinusoid. Remaining measured distortion can reflect drift, noise, imperfect contact, temperature-dependent gains and additional thermal dynamics. Different PWM amplitude and mean temperature prevent attributing the entire improvement to avoiding polarity reversal.

For the matched 100 s zero-centered case, the measured-parameter model predicts mean 28.161 °C, amplitude 2.764 °C and phase lag about 80.68°; measured values from the no-drift comparison are mean about 30.09 °C and amplitude 4.124 °C, with historical drift-fit lag 74.69°. The model underpredicts the mean rise and amplitude. [Detailed comparison, raw links and numerical outputs](updated_comparison/README.md); [historical measured/model period overlay](figures/03_period_comparison.png).

## Saved evidence

- [100 s raw record](../../python/run_data/run_20261109_111119_352877_manual_kp1_ki0p08.csv), [200 s results and provenance](200s_repeatability/README.md), [300 s results and provenance](300s_repeatability/README.md).
- [Positive-only raw links and selected interval](positive_only/README.md); [failed safety-stop pilot](positive_only/cutoff_pilot.md).
- [Six-case simulation tables, traces and checks](six_case_simulation/README.md); [both S18.4 tables and plots](updated_comparison/README.md).
- Earlier 500 s and drifting 200 s results remain in the [historical summary](historical_summary.md). They are not substituted for the new selected 200/300 s intervals.

All required experimental cases are represented. Ambient estimates and approximate repeatability limits remain explicit. Numerical model outputs are labeled simulations; course-GUI readouts have not been claimed.
