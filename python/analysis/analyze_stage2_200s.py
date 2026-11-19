"""Analyze measured 200 s raw-PWM cycles 2–4 without changing raw data."""
from pathlib import Path
import csv
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'python/run_data/run_20261118_102223_192874_raw pwm sine_kp1_ki0p08.csv'
OUT = ROOT / 'docs/stage_2/200s_repeatability'
OUT.mkdir(parents=True, exist_ok=True)
# Keep every raw row in the source; select the documented interval only for fitting.
rows = list(csv.DictReader(SOURCE.open()))
running = [r for r in rows if r['run_state'] == 'RUNNING' and r['step'] == '3']
t = np.array([float(r['time_ms']) / 1000 for r in running])
y = np.array([float(r['TEC_C']) for r in running])
u = np.array([float(r['signed_pwm']) for r in running])
origin, period = 1578.772, 200.0
start, end = origin + period, origin + 4 * period
mask = (t >= start) & (t < end)
assert t[-1] >= end, 'Three retained cycles are not complete.'
assert np.max(np.diff(t[mask])) < 5, 'Gap in selected data.'
# Fit measured PWM too, so phase lag is relative to applied PWM.
def fit(values, selected):
    z = t[selected] - origin
    design = np.column_stack((np.ones(len(z)), np.sin(2*np.pi*z/period), np.cos(2*np.pi*z/period)))
    coefficients = np.linalg.lstsq(design, values[selected], rcond=None)[0]
    return coefficients, design @ coefficients
c, predicted = fit(y, mask)
p, _ = fit(u, mask)
residual = y[mask] - predicted
lag = (np.arctan2(p[2], p[1]) - np.arctan2(c[2], c[1]) + np.pi) % (2*np.pi) - np.pi
metrics = dict(period_s=period, ua_pwm=0, ub_pwm=50, start_s=start, end_s=end,
               mean_TEC_C=c[0], logged_room_C=22, mean_minus_logged_room_C=c[0]-22,
               amplitude_C=np.hypot(c[1],c[2]), phase_lag_deg=np.degrees(lag),
               phase_lag_s=lag*period/(2*np.pi), rms_residual_C=np.sqrt(np.mean(residual**2)),
               residual_amplitude_C=np.ptp(residual)/2)
with (OUT/'metrics.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=metrics);w.writeheader();w.writerow(metrics)
with (OUT/'cycle_metrics.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['cycle','mean_TEC_C','amplitude_C','phase_lag_deg'])
    for k in range(1,4):
        m=(t>=origin+k*period)&(t<origin+(k+1)*period)
        a,_=fit(y,m);b,_=fit(u,m)
        phase=(np.arctan2(b[2],b[1])-np.arctan2(a[2],a[1])+np.pi)%(2*np.pi)-np.pi
        w.writerow([k+1,a[0],np.hypot(a[1],a[2]),np.degrees(phase)])
# Aligned measured temperature, applied PWM, and sinusoidal-fit residual.
fig,ax=plt.subplots(3,1,sharex=True,figsize=(10,7),constrained_layout=True)
x=t[mask]-start
ax[0].plot(x,y[mask],label='Measured TEC');ax[0].plot(x,predicted,'--',label='Fundamental fit')
ax[0].set_ylabel('TEC temperature (°C)');ax[0].legend()
ax[1].plot(x,u[mask],color='tab:purple');ax[1].set_ylabel('Applied PWM (counts)')
ax[2].plot(x,residual,color='tab:gray');ax[2].axhline(0,color='black',lw=.6)
ax[2].set_ylabel('Residual (°C)');ax[2].set_xlabel('Time from retained interval start (s)')
for a in ax:a.grid(alpha=.25)
fig.suptitle('Measured raw PWM: 200 s period, ua = 0, ub = 50; cycles 2–4')
fig.savefig(OUT/'200s_fit.png',dpi=160);plt.close(fig)
fig,ax=plt.subplots(figsize=(10,4),constrained_layout=True)
for channel in ['TEC_C','T1_C','T2_C','T3_C','T4_C','T5_C']:
    ax.plot(t,[float(r[channel]) for r in running],label=channel)
ax.axvspan(start,end,alpha=.15,color='green',label='Retained cycles 2–4')
ax.set(xlabel='Arduino time (s)',ylabel='Temperature (°C)',title='Recorded six-channel active history')
ax.legend(ncol=4);ax.grid(alpha=.25);fig.savefig(OUT/'six_channel_history.png',dpi=160);plt.close(fig)
(OUT/'provenance.json').write_text(json.dumps({'source':str(SOURCE.relative_to(ROOT)), 'sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'selection':'cycles 2–4, approximate repeatability with residual mean drift','fit':'constant + sine + cosine; lag relative to fitted applied PWM'},indent=2))
readme=OUT/'README.md'
text=readme.read_text().split('## Combined results')[0]
text+='\n## Combined results\n\n'
text+=f"Mean TEC: **{c[0]:.3f} °C**; amplitude: **{metrics['amplitude_C']:.3f} °C**; lag relative to applied PWM: **{metrics['phase_lag_deg']:.2f}°** ({metrics['phase_lag_s']:.2f} s); residual RMS: **{metrics['rms_residual_C']:.3f} °C**; residual amplitude: **{metrics['residual_amplitude_C']:.3f} °C**. Mean minus logged 22 °C room reference: **{c[0]-22:.3f} °C**. The logged room reference remains unverified.\n\n![Measured fit, PWM, and residual](200s_fit.png)\n\n![Six-channel active history](six_channel_history.png)\n"
readme.write_text(text)
# Fill the previously missing experimental 200 s row, preserving earlier rows.
table=ROOT/'docs/stage_2/six_case_simulation/experimental_table.csv'
with table.open() as f:reader=csv.DictReader(f);fields=reader.fieldnames;data=list(reader)
for row in data:
    if row['period_s']=='200':row.update(mean_minus_room_C=c[0]-22,amplitude_C=metrics['amplitude_C'],phase_lag_deg=metrics['phase_lag_deg'],status='cycles 2–4 approximately repeatable; small mean drift; logged ambient 22 C unverified')
with table.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(data)
index=ROOT/'docs/stage_2/README.md';s=index.read_text()
if '200s_repeatability/README.md' not in s:s+='\n## Added 200 s measurement\n\n[Measured cycles 2–4, plots, and results](200s_repeatability/README.md) complete the previously missing 200 s raw-PWM case. This November 18 run uses its logged 22 °C ambient reference, separately from the earlier November 9 baseline estimate.\n'
index.write_text(s)
print(json.dumps(metrics,indent=2))
