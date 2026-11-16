"""Preserve and assess the cutoff-limited S18.4 pilot without fitting a partial cycle.
Run: python3 python/analysis/analyze_positive_only_pilot.py
"""
from pathlib import Path
import csv,json,hashlib,os
os.environ.setdefault('MPLCONFIGDIR','/tmp/module8-matplotlib')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/stage_2';DATA=OUT/'analysis_output';FIG=OUT/'figures'
RAW=ROOT/'python/run_data/run_20261111_094050_406001_manual_kp1_ki0p08.csv'
for p in [DATA,FIG]:p.mkdir(parents=True,exist_ok=True)
blob=RAW.read_bytes();rows=list(csv.DictReader(blob.decode().splitlines()))
EP=RAW.with_name(RAW.stem+'_events.jsonl');eb=EP.read_bytes();events=[json.loads(l) for l in eb.decode().splitlines() if l.strip()]
active=[r for r in rows if r['control_mode']=='RAW_HEAT' and r['run_state']=='RUNNING']
assert active
step=active[-1]['step'];active=[r for r in active if r['step']==step]
origin=next(e['phase_origin_s'] for e in events if e.get('event')=='sine_phase_origin' and str(e['segment_id'])==step)
period=float(active[0]['period_s']);ua=float(active[0]['ua_pwm']);ub=float(active[0]['ub_pwm'])
t=np.array([float(r['time_ms'])/1000 for r in rows]);tec=np.array([float(r['TEC_C']) for r in rows]);pwm=np.array([float(r['signed_pwm']) for r in rows])
start=float(active[0]['time_ms'])/1000;end=float(active[-1]['time_ms'])/1000
first_zero=next(r for r in rows if float(r['time_ms'])/1000>end and float(r['signed_pwm'])==0)
zero_time=float(first_zero['time_ms'])/1000
cross=next(r for r in rows if float(r['TEC_C'])>=56)
cross_time=float(cross['time_ms'])/1000
before=[r for r in rows if float(r['time_ms'])/1000<start][-10:]
ambient_est=float(np.mean([float(r[k]) for r in before for k in ['TEC_C','T1_C','T2_C','T3_C','T4_C','T5_C']]))
# Historical-parameter prediction, not an inferred calibration of this pilot.
chi=.4872434257285;tau=97.;w=2*np.pi/period
mean=ambient_est+chi*ua;amp=chi*ub/np.sqrt(1+(w*tau)**2);delta=np.arctan(w*tau)
summary=dict(raw_file=RAW.name,step=step,period_s=period,ua_pwm=ua,ub_pwm=ub,active_duration_s=end-start,observed_cycle_fraction=(end-start)/period,
             commanded_pwm_min=ua-ub,commanded_pwm_max=ua+ub,observed_pwm_min=min(int(r['signed_pwm']) for r in active),observed_pwm_max=max(int(r['signed_pwm']) for r in active),
             first_56C_arduino_s=cross_time,first_zero_pwm_after_active_s=zero_time,peak_recorded_TEC_C=float(tec.max()),
             fresh_pretrial_six_sensor_estimate_C=ambient_est,historical_predicted_periodic_mean_C=mean,historical_predicted_periodic_amplitude_C=amp,
             fitted_mean_C='',fitted_amplitude_C='',fitted_phase_lag_rad='',fitted_RMS_C='',status='cutoff-limited startup; no complete cycle; no settled sinusoidal fit')
with (DATA/'positive_only_pilot_summary.csv').open('w',newline='') as f:
 out=csv.DictWriter(f,fieldnames=summary);out.writeheader();out.writerow(summary)
# Preserve exact input bytes even if the acquisition file later grows.
snapshot=DATA/('positive_pilot_snapshot_'+hashlib.sha256(blob).hexdigest()[:12]);snapshot.mkdir(exist_ok=True)
for name,content in [('raw.csv',blob),('events.jsonl',eb)]:
 p=snapshot/name
 if not p.exists():
  with p.open('xb') as f:f.write(content)
 else:assert p.read_bytes()==content
provenance=dict(raw_sha256=hashlib.sha256(blob).hexdigest(),events_sha256=hashlib.sha256(eb).hexdigest(),analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),input_snapshot=str(snapshot.relative_to(ROOT)),recorded_GUI_sha256=next(e.get('gui_sha256') for e in events if e.get('event')=='acquisition_metadata'))
(DATA/'positive_only_provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
# All temperatures and shutdown remain visible; safety status is never relabeled.
fig,ax=plt.subplots(2,1,figsize=(10,7),sharex=True,gridspec_kw={'height_ratios':[3,1]})
for k,c in zip(['TEC_C','T1_C','T2_C','T3_C','T4_C','T5_C'],['#d95f02','#0072B2','#009E73','#CC79A7','#b89b00','#6A3D9A']):
 ax[0].plot(t-origin,[float(r[k]) for r in rows],color=c,label=k)
ax[0].axhline(56,color='#b2182b',ls='--',label='Python A0 stop threshold: 56 °C')
ax[0].axvline(zero_time-origin,color='.4',ls=':',label='First recorded zero PWM after heating')
ax[0].set(ylabel='Raw temperature (°C)',title=f'Positive-only pilot: ua={ua:g}, ub={ub:g} PWM, period={period:g} s\nStopped during first cycle; no settled comparison available')
ax[0].legend(ncol=2,fontsize=8)
ax[1].plot(t-origin,pwm,color='#333333');ax[1].axhline(0,color='.7',lw=.7);ax[1].set(xlabel='Time from sine phase origin (s)',ylabel='Applied PWM')
for a in ax:a.grid(alpha=.2)
fig.tight_layout();fig.savefig(FIG/'04_positive_only_cutoff_pilot.png',dpi=160);plt.close(fig)
# Side by side: an actual fitted baseline versus an explicitly incomplete pilot.
BRAW=ROOT/'python/run_data/run_20261109_111119_352877_manual_kp1_ki0p08.csv'
br=list(csv.DictReader(BRAW.open()))
metrics=list(csv.DictReader((DATA/'tec_metrics.csv').open()));m=next(r for r in metrics if float(r['period_s'])==100)
lo,hi=float(m['window_start_arduino_s']),float(m['window_end_arduino_s'])
base=[r for r in br if lo<=int(r['time_ms'])/1000<=hi];bt=np.array([int(r['time_ms'])/1000 for r in base]);by=np.array([float(r['TEC_C']) for r in base]);bu=np.array([float(r['signed_pwm']) for r in base]);rel=bt-bt[0]
X=np.column_stack([np.ones(len(rel)),rel-rel.mean(),np.sin(w*rel),np.cos(w*rel)]);pred=X@np.linalg.lstsq(X,by,rcond=None)[0]
fig,ax=plt.subplots(3,2,figsize=(12,9),gridspec_kw={'height_ratios':[2,1,1]})
ax[0,0].plot(rel,by,label='Measured TEC',color='#d95f02');ax[0,0].plot(rel,pred,label='Sine + drift fit',color='#009E73');ax[0,0].set_title('100 s zero-centered baseline: ua=0, ub=50')
ax[1,0].plot(rel,bu,color='#333333');ax[2,0].plot(rel,by-pred,color='#6A3D9A');ax[2,0].axhline(0,color='.7',lw=.7)
mask=(t>=start)&(t<=zero_time+2)
ax[0,1].plot(t[mask]-origin,tec[mask],color='#d95f02',label='Measured startup only');ax[0,1].axhline(56,color='#b2182b',ls='--');ax[0,1].set_title(f'100 s heating-only pilot: ua={ua:g}, ub={ub:g}')
ax[1,1].plot(t[mask]-origin,pwm[mask],color='#333333')
ax[2,1].axis('off');ax[2,1].text(.5,.5,'No complete cycle or settled response.\nSinusoidal fit / RMS comparison not valid.',ha='center',va='center',transform=ax[2,1].transAxes)
for col in range(2):
 ax[0,col].set_ylabel('TEC temperature (°C)');ax[1,col].set_ylabel('Applied PWM');ax[2,col].set_ylabel('Residual (°C)')
 for row in range(3):ax[row,col].set_xlabel('Time (s)');ax[row,col].grid(alpha=.2)
 ax[0,col].legend(fontsize=8)
fig.tight_layout();fig.savefig(FIG/'05_zero_vs_positive_pilot.png',dpi=160);plt.close(fig)
report=['# S18.4: Positive-only PWM pilot','',
f'Raw [record](../../../{RAW.relative_to(ROOT)}), [commands](../../../{RAW.with_name(RAW.stem+"_commands.csv").relative_to(ROOT)}), and [events](../../../{EP.relative_to(ROOT)}). The trial was located by per-row RAW_HEAT metadata, not its manual filename.','',
f'Actual settings: **period {period:g} s, ua = {ua:g}, ub = {ub:g} PWM**. The intended range was **{ua-ub:g}–{ua+ub:g} PWM**. This differs from the earlier suggested ua=30/ub=10 pilot. The applied PWM stayed positive during active output and did not reach ±255. The active interval lasted **{end-start:.2f} s**, approximately **{(end-start)/period:.3f} cycle**.','',
f'**No settled positive-only dataset was obtained.** TEC first reached 56 °C at Arduino time **{cross_time:.3f} s**. PWM was zero in the next record at **{zero_time:.3f} s**. The maximum recorded TEC temperature was **{tec.max():.2f} °C**, including continued warming after zero PWM. The final saved record is {rows[-1]["run_state"]} with signed PWM {rows[-1]["signed_pwm"]}.','',
'The sequence is consistent with the Python A0 ≥56 °C stop rule; the event log records stop_zero_output. Arduino safety remains OK because its independent A0 limit is 60 °C and T1 remained below 56 °C. This is not evidence that the physical thermal cutoff or the Arduino 60 °C interlock was triggered. Do not raise those limits to continue this trial.','',
'![Full pilot temperatures and PWM](../figures/04_positive_only_cutoff_pilot.png)','',
'## Prediction before a revised run','',
'For constant heating susceptibility and strictly positive PWM, polarity-dependent gain switching is absent. The ideal one-lump settled waveform is sinusoidal; residual distortion should be smaller if sign-dependent gain was its main source. Other TEC nonlinearities and the changed operating temperature can still cause distortion.','',
'```math',r'\overline T=T_{\rm room}+\chi_hu_a,\quad B=\frac{\chi_hu_b}{\sqrt{1+(\omega\tau_{\rm th})^2}},\quad\delta=\tan^{-1}(\omega\tau_{\rm th}).','```','',
f'The event log ambient field is **22 °C**. The mean of all six sensors over the last ten pre-output records is **{ambient_est:.2f} °C**, an apparatus-based estimate rather than an independent air measurement. Using that estimate, historical χh={chi:.7f} °C/PWM and τth={tau:g} s predicts a periodic mean **{mean:.2f} °C** and amplitude **{amp:.2f} °C** for ua={ua:g}, ub={ub:g}. This operating mean is incompatible with the cutoff. These historical parameters are not fitted to this attached-rod run.','',
'Keeping ub=50 and requiring ua>50 also makes a mean near 40 °C incompatible with this historical gain at an ambient near 23 °C. The revised instructions permit lowering ub for safety if the change is recorded and accounted for. Any reduced-amplitude trial must state the new ua/ub and cannot be called an equal-amplitude comparison.','',
'## Required side-by-side comparison','',
'![Baseline versus interrupted pilot](../figures/05_zero_vs_positive_pilot.png)','',
'| Quantity | 100 s zero-centered baseline | 100 s positive-only pilot |','|---|---:|---:|',
f'| ua / ub (PWM) | 0 / 50 | {ua:g} / {ub:g} |',
f'| Fitted mean TEC (°C) | {float(m["mean_at_window_midpoint_C"]):.3f} | Not available: no complete settled cycle |',
f'| Fundamental amplitude (°C) | {float(m["fundamental_amplitude_C"]):.3f} | Not available |',
f'| Phase lag relative to PWM (rad) | {float(m["lag_rad"]):.3f} | Not available |',
f'| RMS sine-plus-drift residual (°C) | {float(m["fundamental_rms_C"]):.3f} | Not available |','',
'The baseline values retain the earlier approximate-repeatability qualification. A partial monotonic startup cannot establish mean, amplitude, phase, RMS sinusoidal distortion, or whether heating-only operation improved sinusoidal quality. No positive-only fit is reported. Even a successful later trial changes operating temperature, so any improvement cannot be attributed solely to eliminating polarity reversal.','',
'## Saved and remaining','',
'- The full raw record, command/event logs, exact input snapshot, summary CSV, provenance hashes and both figures are preserved.',
'- A revised positive-only pilot and subsequent complete repeatable cycles remain necessary to finish S18.4. Record any amplitude reduction and its safety reason; preserve this interrupted pilot as evidence.','']
P=OUT/'positive_only';P.mkdir(exist_ok=True);(P/'README.md').write_text('\n'.join(report))
main=OUT/'README.md';text=main.read_text();text=text.replace('- **S18.4 positive-only PWM has not been acquired in this recording.** It still needs ua > ub > 0, adjustment of ua toward mean TEC ≈40 °C, and comparison of mean/amplitude/phase/symmetry/distortion. No values or result are invented for it.','- **S18.4:** a later positive-only pilot was found and analyzed, but stopped before one full cycle after reaching the Python 56 °C threshold. See the [positive-only pilot report](positive_only/README.md). A settled positive-only comparison remains incomplete.')
if '## Positive-only pilot found' not in text:text+='\n## Positive-only pilot found\n\nSee the [S18.4 report](positive_only/README.md) for actual settings, shutdown evidence, prediction, and the side-by-side comparison. The updated S18.4 instructions use the 100 s baseline and matching ub where safe, explicitly allowing a documented amplitude reduction for safety.\n'
main.write_text(text)
assert RAW.read_bytes().startswith(blob)
print(json.dumps(summary,indent=2))
