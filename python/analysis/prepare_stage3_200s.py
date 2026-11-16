"""Prepare the next PI pilot; no serial connection or hardware commands."""
from pathlib import Path
import csv,os
os.environ.setdefault('MPLCONFIGDIR','/tmp/module8-matplotlib')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=Path(__file__).resolve().parents[2]/'docs/stage_3/period_200s';out.mkdir(parents=True,exist_ok=True)
t=np.linspace(0,400,1601);sp=40+15*np.sin(2*np.pi*t/200)
heat=.4872434257285;cool=.19566755027076152;ambient=23.5
raw=(sp-ambient)/heat;pwm=np.where(raw>=0,raw,raw*heat/cool)
with (out/'planned_drive.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['time_s','requested_setpoint_C','static_feedforward_reference_pwm']);w.writerows(zip(t,sp,pwm))
fig,ax=plt.subplots(figsize=(8,4));ax.plot(t,sp,label='Requested setpoint: 40 ±15 °C');ax.axhline(56,color='red',ls='--',label='56 °C stop threshold');ax.set(xlabel='Time (s)',ylabel='Requested temperature (°C)',title='Planned 200 s PI pilot; Kp=20, Ki=0.5');ax.legend();ax.grid(alpha=.2);fig.tight_layout();fig.savefig(out/'planned_drive.png',dpi=150)
(out/'README.md').write_text('''# Next pilot: 200 s PI

| Setting | Planned value |
|---|---:|
| Mode | PI |
| Kp | 20 PWM/°C |
| Ki | 0.5 PWM/(°C s) |
| Mean Ta | 40 °C |
| Amplitude Tb | 15 °C |
| Period | 200 s |
| Room-temperature input | 23.5 °C (previous estimate) |

The previous 100 s, Tb=16 °C run reached 55.998871 °C. Reduce Tb to 15 °C for a requested 25–55 °C range, giving 1 °C of nominal headroom below the 56 °C stop threshold. Actual overshoot can consume this headroom; the previous gains are starting values, not validated settings at 200 s. Keep all existing interlocks and anti-windup active.

Start with output stopped. Set the values above, press Zero integral, then Start / apply sine settings. Preserve recording through the period/settings transition. Check the first two cycles (400 s) before further tuning. Stop if a limit is reached; retain any interrupted attempt. Do not label startup cycles settled.

![Planned drive](planned_drive.png)

[Planned command samples](planned_drive.csv) contain a static feedforward reference of approximately 3.08–64.65 PWM. This reference is **not** the PI output prediction: the actual PI command depends on measured error and accumulated integral.

The amplitude reduction is a documented revision permitted by the instructions. The earlier 100 s, Tb=16 °C records remain tuning evidence; they are not an equal-drive comparison with Tb=15 °C. For the final common-setting comparison, use the same revised Ta/Tb for feedforward, P-only and PI and repeat the 100 s cases at those revised settings if retained. Keep Ta/Tb fixed when comparing 100, 200 and 300 s, unless further safety evidence requires another documented change.

Save actual gains/settings, all raw records/events, cycle checks, tracking fits and metrics after acquisition. No 200 s measurement or safe-tracking claim is made by this preparation.

Reproduce: `python3 python/analysis/prepare_stage3_200s.py`.
''')
print('Planned setpoint',sp.min(),sp.max(),'static reference PWM',pwm.min(),pwm.max())
