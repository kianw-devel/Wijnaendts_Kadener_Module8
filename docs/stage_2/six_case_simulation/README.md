# S18.3: Required six-case one-lump simulation

Numerical solution of τth dT/dt = Troom + χ(u)u − T, with u=50 sin(2πt/period). Supplied teaching parameters: Troom=Tinitial=22 °C, τth=80 s, χh=0.46 °C/PWM. These are separate from the measured-parameter simulations in S18.4. Integrate from startup for at least 3000 s; fit the final three cycles with a constant plus sine and cosine. Residual amplitude is half its peak-to-peak range.

| Period (s) | χc (°C/PWM) | Mean − room (°C) | Fundamental amplitude (°C) | Phase lag (°) | Residual amplitude (°C) |
|---|---:|---:|---:|---:|---:|
| 100 | 0.23 | 3.6606 | 3.3658 | 78.748 | 0.23975 |
| 100 | 0.46 | 0.0000 | 4.4878 | 78.748 | 0.00000 |
| 200 | 0.23 | 3.6606 | 6.3773 | 68.303 | 0.47328 |
| 200 | 0.46 | 0.0000 | 8.5031 | 68.303 | 0.00000 |
| 300 | 0.23 | 3.6606 | 8.8405 | 59.170 | 0.69518 |
| 300 | 0.46 | 0.0000 | 11.7874 | 59.170 | 0.00000 |

![Aligned plots](300s_aligned_branch_comparison.png)

At fixed period, increasing χc from 0.23 to 0.46 removes the positive mean shift and even-harmonic residual, increases fundamental amplitude, and leaves fundamental phase lag unchanged. At fixed χc, longer periods increase temperature amplitude and decrease phase lag in degrees. The ideal mean shift does not depend on period. The unequal-branch residual repeats twice per PWM cycle, while the equal-branch residual is zero within numerical precision.

```math
\chi(u)u=\frac{u_b}{2}(\chi_h+\chi_c)\sin\omega t+\frac{u_b}{2}(\chi_h-\chi_c)|\sin\omega t|,
\overline T-T_{\rm room}=\frac{u_b(\chi_h-\chi_c)}{\pi},\quad B_1=\frac{u_b(\chi_h+\chi_c)}{2\sqrt{1+(\omega\tau_{\rm th})^2}},\quad\delta=\tan^{-1}(\omega\tau_{\rm th}).
```

## Equal-branch 300 s check

![Startup and settled analytical overlay](300s_equal_branch_verification.png)

Maximum numerical/analytical discrepancy: **2.2e-13 °C**. Halving the RK4 time step from 0.05 to 0.025 s in the unequal-branch 300 s case changes the trace by at most **2.34e-13 °C**. Each six-case fundamental and mean was also checked against the Fourier predictions above.

The analytical transient C exp(−t/τth) cancels the negative sinusoidal contribution at t=0, making T(0)=Troom. The transient decays, leaving the mean plus periodic response. Substitution and coefficient matching are derived in the [main Stage 2 note](../README.md).

## Experimental table

Ambient reference is the earlier six-sensor estimate, 23.52 °C, not a new independent air reading. The November 18 300 s row instead uses logged room temperature 22 °C and a constant-plus-sinusoid fit. Earlier values below use the previously documented sine-plus-linear-drift experimental fit; this differs from the no-drift fit used for the simulation readout. Settling limitations remain.

| Period (s) | Mean − room (°C) | Amplitude (°C) | Phase lag (°) | Evidence |
|---|---:|---:|---:|---|
| 100 | 6.568 | 4.128 | 74.688 | approximately repeatable TEC; not certified for all six sensors |
| 200 | 6.661 | 6.753 | 59.364 | November 18 cycles 2–4; approximately repeatable; logged room 22 °C |
| 300 | 6.271 | 8.638 | 49.827 | November 18 cycles 2–4; small mean drift; logged room reference 22 °C |

The earlier 500 s run remains valid historical evidence but cannot fill the new 300 s row. The previous 200 s raw-PWM record contains only two complete cycles and substantial drift. The 100 s raw-PWM record is approximately repeatable for TEC. The [November 18 300 s measurement](../300s_repeatability/README.md) now fills that row. The [November 18 200 s result](../200s_repeatability/README.md) now supplies three approximately repeatable cycles and supersedes the historical drifting 200 s fit.

These are offline numerical solutions of the supplied model, not exported course-GUI readouts. If the instructor requires that interface, verify its displayed values and save its aligned plots too. No physical acquisition or GUI operation is claimed here.

Reproduce: `python3 python/analysis/complete_stage2_simulations.py`. The table, settled traces, full 300 s equal-branch trace and verification errors are saved beside this note.
