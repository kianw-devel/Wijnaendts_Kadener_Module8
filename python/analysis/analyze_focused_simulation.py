"""Fit exported coupled-model P and PI simulations; preserve original CSV bytes."""
from pathlib import Path
import csv,json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/stage_3/focused_simulation'
fig,axes=plt.subplots(2,2,figsize=(12,7),sharex=True,constrained_layout=True)
metrics=[];provenance=[]
for col,(mode,name) in enumerate([('P only','p_only_100s_kp8.csv'),('PI','pi_100s_kp8_ki0p196.csv')]):
 p=OUT/'raw'/name
 with p.open() as f:
  meta=json.loads(f.readline()[2:]);r=list(csv.DictReader(f))
 t=np.array([float(v['time_s']) for v in r]);sp=np.array([float(v['setpoint_C']) for v in r]);u=np.array([float(v['pwm_signed_counts']) for v in r]);last=int(t[-1]//100);start=100*(last-3);end=100*last
 mask=(t>=start)&(t<end)
 for channel in ['T0_C','TEC_C']:
  y=np.array([float(v[channel]) for v in r]);z=2*np.pi*t[mask]/100;A=np.column_stack([np.ones(sum(mask)),np.sin(z),np.cos(z)]);b=np.linalg.lstsq(A,y[mask],rcond=None)[0];bs=np.linalg.lstsq(A,sp[mask],rcond=None)[0];lag=(np.arctan2(bs[2],bs[1])-np.arctan2(b[2],b[1])+np.pi)%(2*np.pi)-np.pi
  metrics.append(dict(mode=mode,channel=channel,kp_percent_per_C=8,ki_percent_per_C_s=meta['drive']['ki'] if meta['drive']['iOn'] else 0,start_s=start,end_s=end,mean_C=b[0],mean_error_C=b[0]-40,amplitude_ratio=np.hypot(*b[1:])/14,phase_lag_deg=np.degrees(lag),rms_tracking_C=np.sqrt(np.mean((y[mask]-sp[mask])**2)),saturation_fraction=np.mean(abs(u[mask])>=254.999)))
  axes[0,col].plot(t[mask]-start,y[mask],label=channel)
 axes[0,col].plot(t[mask]-start,sp[mask],'--',label='Requested');axes[0,col].set_title(mode);axes[0,col].set_ylabel('Temperature (°C)');axes[0,col].legend();axes[1,col].plot(t[mask]-start,u[mask]);axes[1,col].set(xlabel='Time from selected interval start (s)',ylabel='Signed PWM (counts)')
 provenance.append(dict(file='raw/'+name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),metadata=meta))
fig.savefig(OUT/'comparison.png',dpi=160);plt.close(fig)
with (OUT/'metrics.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=metrics[0]);w.writeheader();w.writerows(metrics)
(OUT/'provenance.json').write_text(json.dumps(provenance,indent=2))
lines=['# Focused 100 s P/PI simulation comparison','','Coupled TEC–rod simulator; aluminum, diameter 12.7 mm, modeled length 205 mm, ambient 22 °C. Both runs request mean 40 °C, amplitude 14 °C and period 100 s. P gain stays at 8 %/°C; PI adds Ki=0.196 %/(°C s). D is disabled.','','| Mode | Signal | Mean error (°C) | Amplitude ratio | Phase lag (°) | RMS tracking error (°C) |','|---|---|---:|---:|---:|---:|']
for m in metrics:lines.append(f'| {m["mode"]} | {m["channel"]} | {m["mean_error_C"]:.3f} | {m["amplitude_ratio"]:.3f} | {m["phase_lag_deg"]:.2f} | {m["rms_tracking_C"]:.3f} |')
lines+=['','![Comparison](comparison.png)','','Selections use the last three complete 100 s cycles in each export: P-only 100–400 s; PI '+str(int(metrics[-1]['start_s']))+'–'+str(int(metrics[-1]['end_s']))+' s. These are approximate periodic intervals; slow drift and export-only settings metadata limit certification that every parameter stayed unchanged throughout the record.','','The simulator feeds back rod sensor T0, whereas the physical GUI feeds back the separate TEC sensor. T0 tracking is therefore the primary simulated control comparison; TEC results are also reported to expose the sensor difference. Simulator rod sensor fractions are the exported defaults, not the experimental sensor coordinates. The 205 mm modeled span is an approximation to the measured first-hole-to-tip length.','','Output conversion: 1% = 2.55 PWM counts. Thus Kp=8 corresponds to 20.4 PWM/°C and Ki=0.196 corresponds to 0.4998 PWM/(°C s), close to the experiment’s 20 and 0.5. Same gains do not make the different feedback configurations equivalent.','','Raw exports: [P only](raw/p_only_100s_kp8.csv), [PI](raw/pi_100s_kp8_ki0p196.csv). They were renamed/moved without altering their contents. [Metrics](metrics.csv) and [metadata/hashes](provenance.json).','']
(OUT/'README.md').write_text('\n'.join(lines))
print(json.dumps(metrics,indent=2))
