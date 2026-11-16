# S18.4: Updated waveform-shape comparison

Common fit: Tfit = a + b sin(ωt) + c cos(ωt), including its fitted mean. Residual amplitude is (max residual − min residual)/2. No linear drift is subtracted. These updated values therefore differ slightly from the earlier sine-plus-drift RMS analysis. RMS residual is not residual amplitude.

## Experiment

| 100 s drive | ua (PWM) | ub (PWM) | Fundamental amplitude (°C) | Residual amplitude (°C) |
|---|---:|---:|---:|---:|
| Zero-centered | 0 | 50 | 4.1240 | 0.4679 |
| Positive-only | 30 | 10 | 1.1972 | 0.0464 |

![Experiment](experimental_waveforms.png)

The two documented experimental intervals contain two approximately repeatable TEC cycles each; no new claim of all-sensor stationarity is made. The zero-centered record uses ub=50; the positive-only record uses ub=10 after the higher-power pilot reached the stop threshold. Reduced ub and the changed mean temperature limit attribution solely to polarity reversal.

## One-lump numerical simulation

Both cases use Troom=23.52 °C, χh=0.48724343 °C/PWM, χc=0.19566755 °C/PWM and τth=97 s. Integrate τth dT/dt = Troom + χ(u)u − T, switching susceptibility with the sign of u. Fit the last three cycles of a 3000 s simulation. These are offline numerical model results, not readings exported from the course GUI.

| 100 s drive | ua (PWM) | ub (PWM) | Fundamental amplitude (°C) | Residual amplitude (°C) |
|---|---:|---:|---:|---:|
| Zero-centered | 0 | 50 | 2.7643 | 0.2510 |
| Positive-only | 30 | 10 | 0.7889 | 0.0000 |

![Simulation](one_lump_simulation.png)

Positive-only PWM gives a smaller measured residual relative to its fundamental amplitude. The one-lump model also predicts less distortion when the drive stays on one constant-gain heating branch. Remaining experimental residuals can include drift, sensor noise, thermal dynamics absent from the one-lump model and temperature-dependent actuator response. The amplitude/temperature changes prevent claiming polarity reversal as the only cause.

Parameters are historical apparatus measurements, not a fresh calibration of the attached rod. If the instructor requires operating the specific course GUI, its Apply/Reset/Run and displayed outputs remain to be checked there; no GUI execution is claimed.
