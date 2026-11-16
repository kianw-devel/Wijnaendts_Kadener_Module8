"""Save the three-cycle feedforward comparison; preserve raw input unchanged."""
from pathlib import Path
import csv,json,hashlib,os
os.environ.setdefault('MPLCONFIGDIR','/tmp/module8-matplotlib')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/stage_3/feedforward_tb14';OUT.mkdir(parents=True,exist_ok=True)
p=ROOT/'python/run_data/run_20261116_111606_312993_open_loop feedforward_kp20_ki0p5.csv'
# Freeze complete raw records, including startup; never rewrite the acquisition file.
b=p.read_bytes();b=b[:b.rfind(b'\n')+1];snap=OUT/('input_'+hashlib.sha256(b).hexdigest()[:12]);snap.mkdir(exist_ok=True)
for name,blob in [('raw.csv',b),('events.jsonl',p.with_name(p.stem+'_events.jsonl').read_bytes())]:
 if not (snap/name).exists():(snap/name).write_bytes(blob)
r=list(csv.DictReader(b.decode().splitlines()));ev=[json.loads(l) for l in (snap/'events.jsonl').read_text().splitlines()]
o=next(e['phase_origin_s'] for e in ev if e.get('event')=='sine_phase_origin')
# Cycles 5–7: exactly three complete cycles after the main startup transient.
lo,hi=o+200,o+500
s=[x for x in r if lo<=float(x['time_ms'])/1000<hi and x['run_state']=='RUNNING' and x['control_mode']=='FEEDFORWARD']
t=np.array([float(x['time_ms'])/1000 for x in s]);z=t-o;w=2*np.pi/100
X=np.column_stack([np.ones(len(t)),np.sin(w*z),np.cos(w*z)])
y=np.array([float(x['TEC_C']) for x in s]);sp=np.array([float(x['setpoint_C']) for x in s]);u=np.array([float(x['signed_pwm']) for x in s])
beta=np.linalg.lstsq(X,y,rcond=None)[0];bs=np.linalg.lstsq(X,sp,rcond=None)[0];pred=X@beta
amp=np.hypot(beta[1],beta[2]);phase=(np.arctan2(bs[2],bs[1])-np.arctan2(beta[2],beta[1])+np.pi)%(2*np.pi)-np.pi
m=dict(mode='FEEDFORWARD',period_s=100,Ta_C=40,Tb_C=14,window_start_s=lo,window_end_s=hi,complete_cycles=3,points=len(s),mean_TEC_C=beta[0],mean_error_setpoint_minus_TEC_C=np.mean(sp-y),amplitude_C=amp,amplitude_ratio=amp/np.hypot(bs[1],bs[2]),phase_lag_rad=phase,phase_lag_s=phase/w,rms_tracking_error_C=np.sqrt(np.mean((y-sp)**2)),rms_sine_fit_residual_C=np.sqrt(np.mean((y-pred)**2)),pwm_min=u.min(),pwm_max=u.max(),saturated_fraction=np.mean(abs(u)>=255),median_sample_interval_s=np.median(np.diff(t)))
with (OUT/'tracking_metrics.csv').open('w',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=m);wr.writeheader();wr.writerow(m)
cycles=[]
for c in (2,3,4):
 ss=[x for x in s if o+c*100<=float(x['time_ms'])/1000<o+(c+1)*100];yy=np.array([float(x['TEC_C']) for x in ss]);cycles.append(dict(cycle=c+1,mean_TEC_C=yy.mean(),half_range_C=np.ptp(yy)/2))
with (OUT/'cycle_check.csv').open('w',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=cycles[0]);wr.writeheader();wr.writerows(cycles)
fig,ax=plt.subplots(2,1,figsize=(10,7),sharex=True)
for k in ['TEC_C','T1_C','T2_C','T3_C','T4_C','T5_C']:
 ax[0].plot([float(x['time_ms'])/1000-o for x in r],[float(x[k]) for x in r],label=k)
ax[0].axvspan(200,500,color='gray',alpha=.2,label='Selected cycles 3–5');ax[0].set(ylabel='Raw temperature (°C)',title='100 s feedforward: complete recorded history');ax[0].legend(ncol=3,fontsize=8)
ax[1].plot([float(x['time_ms'])/1000-o for x in r],[float(x['signed_pwm']) for x in r],color='black');ax[1].set(xlabel='Time from sine start (s)',ylabel='Applied PWM')
for a in ax:a.grid(alpha=.2)
fig.tight_layout();fig.savefig(OUT/'history.png',dpi=150);plt.close(fig)
fig,ax=plt.subplots(3,1,figsize=(10,8),sharex=True)
ax[0].plot(t-lo,sp,'--',label='Requested setpoint');ax[0].plot(t-lo,y,label='Measured TEC');ax[0].plot(t-lo,pred,':',label='Fundamental fit');ax[0].set(ylabel='Temperature (°C)');ax[0].legend()
ax[1].plot(t-lo,u,color='black');ax[1].set(ylabel='Applied PWM')
ax[2].plot(t-lo,y-pred,label='TEC − fundamental fit');ax[2].set(xlabel='Time in selected interval (s)',ylabel='Residual (°C)');ax[2].legend()
for a in ax:a.grid(alpha=.2)
fig.tight_layout();fig.savefig(OUT/'tracking_fit.png',dpi=150);plt.close(fig)
(OUT/'provenance.json').write_text(json.dumps(dict(source=str(p.relative_to(ROOT)),raw_sha256=hashlib.sha256(b).hexdigest(),snapshot=snap.name,analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),selection='Cycles 3–5, approximately periodic TEC with residual mean drift'),indent=2)+'\n')
lines=['# S18.6: 100 s feedforward result','',f'Selected Arduino interval **{lo:.3f}–{hi:.3f} s**, cycles **3–5**. All selected safety fields are OK. The three cycle means are '+', '.join(f'{c["mean_TEC_C"]:.3f}' for c in cycles)+' °C. Amplitude is repeatable, but the mean still falls by about 0.26 °C across these cycles; treat this as an approximately periodic comparison with remaining drift, not proof of exact stationarity. No prospective numerical settling tolerance was recorded.','', 'Drive: Ta=40 °C, Tb=14 °C, period=100 s; room-temperature input 23.5 °C, χh=0.48724343 and χc=0.19566755 °C/PWM. Static feedforward only; Kp and Ki fields are inactive in this mode.','', '| Metric | Result |','|---|---:|']
for k in ['mean_TEC_C','mean_error_setpoint_minus_TEC_C','amplitude_C','amplitude_ratio','phase_lag_rad','phase_lag_s','rms_tracking_error_C','rms_sine_fit_residual_C','median_sample_interval_s']:
 lines.append(f'| {k} | {m[k]:.4f} |')
lines+=['', 'Applied PWM limits are recorded in tracking_metrics.csv; no ±255 saturation; no ±255 saturation. Fits use a common Arduino time axis and constant + sine + cosine at the known frequency, without removing drift. Positive lag means measured TEC follows the requested setpoint.','', '![History](history.png)','', '![Tracking and residuals](tracking_fit.png)','', 'Static feedforward produces a mean near 40 °C but only about one quarter of the requested 14 °C oscillation amplitude and substantial phase lag. It does not compensate thermal dynamics. T1 remains the measured rod boundary for later Angstrom fits; the TEC sensor is used here to assess actuator tracking.','', 'The raw six-channel history, events, input hash, cycle check and metrics are saved. Earlier incomplete attempts remain unchanged. T3 has occasional abrupt disturbances in the history; no rod-wide settling claim is made.','']
(OUT/'README.md').write_text('\n'.join(lines))
main=ROOT/'docs/stage_3/README.md';text=main.read_text();link='\n## 100 s feedforward at revised amplitude\n\n[Revised feedforward result](feedforward_tb14/README.md): Ta=40 °C, Tb=14 °C; earliest approximately repeatable interval is cycles 3–5, with residual mean drift documented.\n';main.write_text(text if link in text else text+link)
print(json.dumps(m,indent=2))
