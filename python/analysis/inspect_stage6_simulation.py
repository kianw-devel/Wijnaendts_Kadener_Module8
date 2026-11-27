"""Inspect a saved course simulator export without altering its raw records."""
from pathlib import Path
import csv,json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/stage_6/integrated_comparison';p=OUT/'raw/pi_200s_kp7p843_ki0p19608.csv'
with p.open() as f:meta=json.loads(f.readline()[2:]);r=list(csv.DictReader(f))
t=np.array([float(v['time_s']) for v in r]);period=float(meta['drive']['period']);channels=['setpoint_C','TEC_C']+[f'T{i}_C' for i in range(6)];Y=np.array([[float(v[c]) for c in channels] for v in r]);omega=2*np.pi/period
assert np.all(np.diff(t)>0)
def fit(mask):
 z=omega*t[mask];A=np.column_stack([np.ones(sum(mask)),np.sin(z),np.cos(z)]);b=np.linalg.lstsq(A,Y[mask],rcond=None)[0];return b,np.hypot(b[1],b[2]),np.arctan2(b[2],b[1]),np.sqrt(np.mean((Y[mask]-A@b)**2,axis=0))
cycles=[];prior=None
for k in range(int(np.ceil(t[0]/period)),int(np.floor(t[-1]/period))):
 mask=(t>=k*period)&(t<(k+1)*period);b,B,phase,rms=fit(mask)
 for j,c in enumerate(channels):
  dm=abs(b[0,j]-prior[0][0,j]) if prior else np.nan;da=abs(B[j]/prior[1][j]-1) if prior else np.nan;dp=abs(np.angle(np.exp(1j*(phase[j]-prior[2][j])))) if prior else np.nan
  cycles.append(dict(cycle_index=k,start_s=k*period,end_s=(k+1)*period,channel=c,mean_C=b[0,j],amplitude_C=B[j],phase_rad=phase[j],rms_sine_residual_C=rms[j],mean_change_C=dm,amplitude_relative_change=da,phase_change_rad=dp,passes_working_repeatability=bool(dm<=.1 and da<=.05 and dp<=.05)))
 prior=(b,B,phase)
end=np.floor(t[-1]/period)*period;start=end-5*period;mask=(t>=start)&(t<end);b,B,phase,rms=fit(mask);metrics=[]
for j,c in enumerate(channels):metrics.append(dict(channel=c,start_s=start,end_s=end,mean_C=b[0,j],amplitude_C=B[j],lag_relative_to_setpoint_deg=np.degrees(np.angle(np.exp(1j*(phase[0]-phase[j])))),rms_sine_residual_C=rms[j]))
for name,rows in [('simulation_cycle_checks.csv',cycles),('simulation_metrics.csv',metrics)]:
 with (OUT/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
fig,ax=plt.subplots(2,1,figsize=(11,7),constrained_layout=True,sharex=True)
for j,c in enumerate(channels):ax[0].plot(t[mask]-start,Y[mask,j],label=c,ls='--' if j==0 else '-')
ax[0].set(ylabel='Simulated temperature (°C)',title='200 s coupled-model export — last five complete fixed-time windows');ax[0].legend(ncol=4,fontsize=8);u=np.array([float(v['pwm_signed_counts']) for v in r]);ax[1].plot(t[mask]-start,u[mask]);ax[1].set(xlabel='Time from selected interval start (s)',ylabel='Signed PWM (counts)');fig.savefig(OUT/'simulation_200s.png',dpi=160);plt.close(fig)
prov=dict(original_filename='angstrom-coupled.csv',saved_file=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),metadata=meta,first_s=t[0],last_s=t[-1],selected_start_s=start,selected_end_s=end,saturation_fraction=float(np.mean(abs(u[mask])>=254.999)),max_gap_s=float(np.max(np.diff(t))))
(OUT/'simulation_provenance.json').write_text(json.dumps(prov,indent=2)+'\n')
lines=['# Saved 200 s coupled simulation','','Original `angstrom-coupled.csv` renamed to [pi_200s_kp7p843_ki0p19608.csv](raw/pi_200s_kp7p843_ki0p19608.csv) without changing its bytes. Metadata, hash and selection: [provenance](simulation_provenance.json).','','Export covers '+f'{t[0]:.3f}–{t[-1]:.3f} s. Last five complete fixed-time windows: {start:.0f}–{end:.0f} s. These are selected for inspection, not automatically certified by elapsed time.','', '![Simulation](simulation_200s.png)','','| Channel | Mean (°C) | Amplitude (°C) | Lag relative to setpoint (°) |','|---|---:|---:|---:|']
for v in metrics:lines.append(f'| {v["channel"]} | {v["mean_C"]:.3f} | {v["amplitude_C"]:.3f} | {v["lag_relative_to_setpoint_deg"]:.2f} |')
lines+=['','## Repeatability','','[Cycle checks](simulation_cycle_checks.csv) apply the previously documented working thresholds: successive-cycle mean change ≤0.1 °C, amplitude change ≤5%, phase change ≤0.05 rad. They are analysis choices, not instructor-mandated values. Fixed windows share the same drive phase even if their edges do not coincide with setpoint zero crossings. Export metadata record settings at export only; they cannot prove all historical settings stayed fixed.','']
for c in channels[2:]:
 cr=[v for v in cycles if v['channel']==c and v['start_s']>=start];lines.append(f'- {c}: {sum(v["passes_working_repeatability"] for v in cr)}/{len(cr)} selected windows pass the preceding-cycle comparison.')
lines+=['','## Matching limitations','','Export settings match period 200 s, mean 40 °C, amplitude 14 °C, PI Kp=7.843 %/°C and Ki=0.19608 %/(°C s), D off. Ambient is 22 °C, versus the assumed 23.5 °C analytical ambient. Simulator feedback is rod T0; experimental feedback is embedded TEC.','','Simulator coordinates are 0, 24.6, 57.4, 98.4, 147.6 and 194.75 mm. Experimental rod coordinates are 0, 27.5, 50, 80 and 107.5 mm. Only the origin coincides. Exported values at neighboring coordinates must not be relabeled as measurements at matching positions. Interpolation across these widely spaced nodes has unresolved spatial error. A strict matched-position integrated comparison therefore remains incomplete.','','Next: check whether simulator sensor positions can be edited. If supported, retain T0 at 0 and set at least two downstream positions to measured coordinates (27.5, 50 or 80 mm), then export a new same-period run. Preserve this export as evidence of the existing configuration. If coordinates are fixed, document a coarse-position comparison or obtain a model output at the actual measured coordinates before claiming the required match.','']
(OUT/'simulation_export_README.md').write_text('\n'.join(lines));print('\n'.join(lines[-13:]));print(json.dumps(prov,indent=2))
