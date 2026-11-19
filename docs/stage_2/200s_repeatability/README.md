# 200 s raw-PWM repeatability check

Source: [raw CSV](../../../python/run_data/run_20261118_102223_192874_raw%20pwm%20sine_kp1_ki0p08.csv).

Settings: ua = 0, ub = 50 PWM, period = 200 s; no feedback or compensation. Retain measured cycles 2–4, Arduino time 1778.772–2378.772 s. Cycle 1 is excluded as startup, while the raw file remains unchanged.

Cycle means are 28.594, 28.680, and 28.708 °C; amplitudes are 6.746, 6.764, and 6.750 °C. The mean spread is 0.114 °C and amplitude spread is 0.018 °C. These cycles are approximately repeatable, with a small remaining upward mean drift. The logged ambient reference is 22 °C, not independently verified here.

## Combined results

Mean TEC: **28.661 °C**; amplitude: **6.753 °C**; lag relative to applied PWM: **59.36°** (32.98 s); residual RMS: **0.566 °C**; residual amplitude: **0.863 °C**. Mean minus logged 22 °C room reference: **6.661 °C**. The logged room reference remains unverified.

![Measured fit, PWM, and residual](200s_fit.png)

![Six-channel active history](six_channel_history.png)
