"""Save the S18.5 command prediction without connecting to hardware."""
from pathlib import Path
import os,csv
os.environ.setdefault('MPLCONFIGDIR','/tmp/module8-matplotlib')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=Path(__file__).resolve().parents[2]/'docs/stage_3'
heat=.4872434257285;cool=.19566755027076152
# Ambient is provisional: replace with a current measured estimate before use.
ambient=23.52
t=np.linspace(0,100,1001);sp=40+16*np.sin(2*np.pi*t/100)
u0=(sp-ambient)/heat;u=np.where(u0>=0,u0,u0*heat/cool)
with (out/'predicted_feedforward.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['time_s','setpoint_C','raw_heating_scale_pwm','corrected_pwm']);w.writerows(zip(t,sp,u0,u))
fig,ax=plt.subplots(2,1,figsize=(8,6),sharex=True)
ax[0].plot(t,sp);ax[0].set(ylabel='Requested TEC temperature (°C)',title='S18.5 feedforward prediction; provisional ambient 23.52 °C')
ax[1].plot(t,u);ax[1].axhline(0,color='gray',lw=.6);ax[1].set(xlabel='Time (s)',ylabel='Corrected signed PWM')
for a in ax:a.grid(alpha=.2)
fig.tight_layout();fig.savefig(out/'predicted_feedforward.png',dpi=150)
(out/'README.md').write_text(f'''# S18.5: Feedforward preparation

Requested drive: Ta=40 °C, Tb=16 °C, period=100 s (24–56 °C).
Measured historical slopes: χh={heat:.8f}, χc={cool:.8f} °C/PWM; r={heat/cool:.4f}.
Ambient **23.52 °C is provisional**, taken from the earlier unpowered six-sensor average, not a new independent air measurement. Confirm/update it before running.

The GUI calculates u0=(Tset−Troom)/χh, leaves positive values unchanged, multiplies negative values by r, then applies the existing PWM clamp. No P or I feedback is added. The updated instructions do not require loading a curve file.

Predicted PWM range: **{u.min():.2f}–{u.max():.2f}**, inside ±255. For this ambient estimate the entire requested temperature range is above room temperature, so the predicted feedforward remains on the heating branch. This is a static prediction, not a guarantee of temperature tracking or safety margin. Existing temperature interlocks remain active.

![Predicted command](predicted_feedforward.png)

Saved command samples: [CSV](predicted_feedforward.csv). Reproduce with `python3 python/analysis/prepare_stage3.py`.
No Stage 3 heating trial has been analyzed here.
''')
print(f'PWM {u.min():.2f} to {u.max():.2f}; ratio {heat/cool:.4f}')
