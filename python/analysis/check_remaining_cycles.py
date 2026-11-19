"""Audit later PI cycles and save the available 200 s cycles 2–4."""
from pathlib import Path
import csv,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/stage_3/later_cycle_check';OUT.mkdir(exist_ok=True)
lines=['# Later-cycle audit','']
for period,filename in [(200,'run_20261116_102445_811772_pi_kp20_ki0p5.csv'),(300,'run_20261116_105553_476894_pi_kp20_ki0p5.csv')]:
 p=ROOT/'python/run_data'/filename
 rows=list(csv.DictReader(p.open()))
 r=[v for v in rows if v['run_state']=='RUNNING' and v['control_mode']=='PI' and float(v['period_s'])==period and float(v['Tb_C'])==14]
 # Ignore the single record from the preceding run segment.
 step=r[-1]['step'];r=[v for v in r if v['step']==step]
 events=[json.loads(l) for l in p.with_name(p.stem+'_events.jsonl').read_text().splitlines()]
 o=next(e['phase_origin_s'] for e in events if e.get('event')=='sine_phase_origin' and str(e['segment_id'])==step)
 t=np.array([float(v['time_ms'])/1000 for v in r]);y=np.array([float(v['TEC_C']) for v in r]);sp=np.array([float(v['setpoint_C']) for v in r]);u=np.array([float(v['signed_pwm']) for v in r])
 def fit(mask):
  z=2*np.pi*(t[mask]-o)/period;A=np.column_stack([np.ones(sum(mask)),np.sin(z),np.cos(z)]);c=np.linalg.lstsq(A,y[mask],rcond=None)[0];b=np.linalg.lstsq(A,sp[mask],rcond=None)[0];lag=(np.arctan2(b[2],b[1])-np.arctan2(c[2],c[1])+np.pi)%(2*np.pi)-np.pi
  return dict(mean_C=c[0],amplitude_C=np.hypot(c[1],c[2]),lag_deg=np.degrees(lag),rms_tracking_C=np.sqrt(np.mean((y[mask]-sp[mask])**2)),saturation_fraction=np.mean(abs(u[mask])>=255)),A@c
 n=int((t[-1]-o)/period);results=[]
 lines += [f'## {period} s PI',f'Raw source: `{filename}`. Kp=20, Ki=0.5, mean setpoint 40 °C, amplitude 14 °C. {n} complete cycles recorded.','', '| Cycle | Mean (°C) | Amplitude (°C) | Lag (°) |','|---|---:|---:|---:|']
 for k in range(n):
  mask=(t>=o+k*period)&(t<o+(k+1)*period);m,_=fit(mask);results.append(dict(cycle=k+1,**m));lines.append(f'| {k+1} | {m["mean_C"]:.4f} | {m["amplitude_C"]:.4f} | {m["lag_deg"]:.3f} |')
 with (OUT/f'{period}s_cycles.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=results[0]);w.writeheader();w.writerows(results)
 if n>=4:
  mask=(t>=o+period)&(t<o+4*period);m,pred=fit(mask)
  with (OUT/f'{period}s_selected_metrics.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=m);w.writeheader();w.writerow(m)
  fig,ax=plt.subplots(2,1,sharex=True,figsize=(9,6),constrained_layout=True);ax[0].plot(t[mask]-o,sp[mask],'--',label='Requested');ax[0].plot(t[mask]-o,y[mask],label='Measured TEC');ax[0].plot(t[mask]-o,pred,':',label='Fit');ax[0].set_ylabel('Temperature (°C)');ax[0].legend();ax[1].plot(t[mask]-o,u[mask]);ax[1].set(xlabel='Time from sine start (s)',ylabel='Applied PWM');fig.savefig(OUT/f'{period}s_cycles_2_to_4.png',dpi=150);plt.close(fig)
  lines += ['',f'Cycles 2–4 are available, excluding startup. Combined mean {m["mean_C"]:.3f} °C, amplitude {m["amplitude_C"]:.3f} °C, phase lag {m["lag_deg"]:.2f}°, RMS tracking error {m["rms_tracking_C"]:.3f} °C. These approximately repeatable TEC cycles supersede the startup-inclusive interval for settled comparison. No new 200 s PI acquisition is needed.','',f'![Selected cycles]({period}s_cycles_2_to_4.png)','']
 else:lines += ['','Only cycles 2–3 remain after excluding startup. There is no complete fourth cycle in this file, so three post-startup cycles cannot be recovered.','']
lines += ['## Remaining work','','Stage 2: the historical 200 s raw-PWM run has only two complete cycles and substantial drift. It still lacks a repeatable settled interval.','','Stage 3: the 300 s PI file lacks a third post-startup cycle. The focused course-simulator same-Kp P/PI comparison also remains outstanding.','']
(OUT/'README.md').write_text('\n'.join(lines))
print('\n'.join(lines))
