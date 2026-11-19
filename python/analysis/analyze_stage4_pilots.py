"""Assess saved six-channel PI pilots without editing acquisition records."""
from pathlib import Path
import csv,json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/stage_4';OUT.mkdir(exist_ok=True)
CHANNELS=['TEC_C','T1_C','T2_C','T3_C','T4_C','T5_C'];X=np.array([0,.0275,.05,.08,.1075])
# Prospective screening tolerances; historical application is retrospective.
MEAN_TOL=.10;AMP_TOL=.05;PHASE_TOL=.05
allcycles=[];summary=[];checks=[];sources=[];notes=[]
def save(name,rows):
 if rows:
  with (OUT/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def fit(t,y,period,origin):
 z=2*np.pi*(t-origin)/period;A=np.column_stack([np.ones(len(t)),np.sin(z),np.cos(z)]);b=np.linalg.lstsq(A,y,rcond=None)[0];pred=A@b;res=y-pred
 cov=np.linalg.inv(A.T@A)*(res@res/max(1,len(y)-3));B=np.hypot(*b[1:]);g=np.array([0,b[1]/B,b[2]/B]);h=np.array([0,-b[2]/B**2,b[1]/B**2]);seB=np.sqrt(max(0,g@cov@g));sephase=np.sqrt(max(0,h@cov@h))
 drift=np.polyfit(t-t.mean(),res,1)[0]*60
 return dict(mean_C=b[0],amplitude_C=B,phase_rad=np.arctan2(b[2],b[1]),mean_se_C=np.sqrt(cov[0,0]),amplitude_se_C=seB,phase_se_rad=sephase,residual_rms_C=np.sqrt(np.mean(res**2)),residual_amplitude_C=np.ptp(res)/2,residual_drift_C_min=drift),pred,res
for period,filename in [(100,'run_20261116_113942_842617_pi_kp20_ki0p5.csv'),(200,'run_20261116_102445_811772_pi_kp20_ki0p5.csv')]:
 p=ROOT/'python/run_data'/filename;rows=list(csv.DictReader(p.open()));rr=[r for r in rows if r['run_state']=='RUNNING' and r['control_mode']=='PI' and float(r['period_s'])==period and float(r['Tb_C'])==14];step=rr[-1]['step'];rr=[r for r in rr if r['step']==step]
 ev=[json.loads(l) for l in p.with_name(p.stem+'_events.jsonl').read_text().splitlines()];o=next(e['phase_origin_s'] for e in ev if e.get('event')=='sine_phase_origin' and str(e.get('segment_id'))==step)
 t=np.array([float(r['time_ms'])/1000 for r in rr]);n=int((t[-1]-o)/period);values={ch:np.array([float(r[ch]) for r in rr]) for ch in CHANNELS};fits={ch:[] for ch in CHANNELS}
 for k in range(n):
  mask=(t>=o+k*period)&(t<o+(k+1)*period)
  for ch in CHANNELS:
   m,_,_=fit(t[mask],values[ch][mask],period,o);fits[ch].append(m);allcycles.append(dict(period_s=period,cycle=k+1,channel=ch,**m))
 # Require consecutive agreement at each rod sensor; test measured boundary T1, not TEC.
 for k in range(1,n):
  for ch in CHANNELS:
   a,b=fits[ch][k-1:k+1];dm=abs(b['mean_C']-a['mean_C']);da=abs(b['amplitude_C']-a['amplitude_C'])/max(a['amplitude_C'],1e-9);dp=abs((b['phase_rad']-a['phase_rad']+np.pi)%(2*np.pi)-np.pi)
   checks.append(dict(period_s=period,cycle=k+1,channel=ch,mean_change_C=dm,relative_amplitude_change=da,phase_change_rad=dp,screen_pass=dm<=MEAN_TOL and da<=AMP_TOL and dp<=PHASE_TOL))
 # Last three complete cycles provide descriptive pilot fits, not automatic qualification.
 lo=o+max(0,n-3)*period;hi=o+n*period;mask=(t>=lo)&(t<hi)
 fig,ax=plt.subplots(6,2,figsize=(12,13),sharex=True,constrained_layout=True);rod=[]
 for j,ch in enumerate(CHANNELS):
  m,pred,res=fit(t[mask],values[ch][mask],period,o);summary.append(dict(period_s=period,channel=ch,start_s=lo,end_s=hi,cycles_used=min(n,3),**m));rod.append(m)
  ax[j,0].plot(t[mask]-lo,values[ch][mask],lw=1,label=ch);ax[j,0].plot(t[mask]-lo,pred,'--',lw=1);ax[j,0].set_ylabel(ch+' (°C)');ax[j,1].plot(t[mask]-lo,res,lw=1);ax[j,1].set_ylabel('Residual (°C)')
 ax[-1,0].set_xlabel('Time from fit start (s)');ax[-1,1].set_xlabel('Time from fit start (s)');fig.suptitle(f'{period} s historical pilot: last three complete cycles (descriptive)');fig.savefig(OUT/f'{period}s_sensor_fits.png',dpi=140);plt.close(fig)
 B=np.array([v['amplitude_C'] for v in rod[1:]]);phase=np.unwrap([v['phase_rad'] for v in rod[1:]]);lag=phase[0]-phase
 fig,ax=plt.subplots(1,2,figsize=(10,4),constrained_layout=True);ax[0].errorbar(X,B,yerr=[v['amplitude_se_C'] for v in rod[1:]],fmt='o-');ax[0].set_yscale('log');ax[0].set(xlabel='Position from T1 (m)',ylabel='Amplitude (°C)');ax[1].plot(X,lag,'o-');ax[1].set(xlabel='Position from T1 (m)',ylabel='Unwrapped lag relative to T1 (rad)');fig.savefig(OUT/f'{period}s_spatial_pilot.png',dpi=160);plt.close(fig)
 notes.append(f'### {period} s\n\n{n} complete cycles are present ({(t[-1]-o)/period:.2f} total periods). Descriptive fit interval: {lo:.3f}–{hi:.3f} s. T5/T1 amplitude ratio = {B[-1]/B[0]:.3f}; T1→T5 lag = {lag[-1]:.3f} rad.\n\n| Rod sensor | Amplitude (°C) | Residual RMS (°C) | Lag from T1 (rad) |\n|---|---:|---:|---:|\n'+'\n'.join(f'| T{i+1} | {B[i]:.4f} | {rod[i+1]["residual_rms_C"]:.4f} | {lag[i]:.3f} |' for i in range(5))+f'\n\n![All-sensor fits and residuals]({period}s_sensor_fits.png)\n\n![Spatial pilot]({period}s_spatial_pilot.png)\n')
 sources.append(dict(file=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),complete_cycles=n,origin_s=o))
save('cycle_fits.csv',allcycles);save('settling_comparisons.csv',checks);save('sensor_fits.csv',summary);(OUT/'provenance.json').write_text(json.dumps(sources,indent=2))
intro='''# Stage 4: Pilot assessment and experiment plan

Existing 100/200 s PI records were assessed across TEC and T1–T5. Both use Ta=40 °C, Tb=14 °C, Kp=20 PWM/°C and Ki=0.5 PWM/(°C s). T1 is the measured rod boundary. Sensor positions use the [recorded map](../sensor_map/README.md); confirm the apparatus has not moved.

These historical runs are screening evidence, not automatically qualified Stage 4 pilots. Five complete periods must be retained **after** a numerical settling test passes at T1 and every retained rod sensor. Three repeatable TEC cycles alone do not meet that requirement.

## Proposed screening criterion for the next acquisition

Compare successive complete-cycle constant-plus-sine/cosine fits. At each retained rod sensor require mean change ≤0.10 °C, relative amplitude change ≤5%, and wrapped cycle-to-cycle phase change ≤0.05 rad for two consecutive comparisons. Require amplitude at least five times residual RMS as a conservative signal-quality screen, inspect residuals for drift/spikes/clipping, and retain five subsequent complete cycles while continuing the same checks. These are proposed practical tolerances, not instructor-prescribed values; tighten or revise them against measured noise and fit uncertainty before declaring a pass. Applying them to old data is retrospective.

CSV fit uncertainties are ordinary least-squares standard errors conditional on independent residuals. Thermal residuals are correlated and include drift/distortion, so these errors can be optimistic and are not total physical uncertainties. Cycle-to-cycle scatter and residual traces must also be considered. Phase is unwrapped spatially, with positive downstream lag.

'''
end='''
## Next measurement plan

Use the existing fixed sensor map initially. Start PI at Ta=40 °C, Tb=14 °C, period=100 s, Kp=20, Ki=0.5. Record all six channels and the full startup. Once the rod-sensor criterion passes, retain five full additional periods (500 s); do not stop after five startup cycles. Then test 200 s at the same Ta/Tb and gains, preserving the transition and retaining five settled periods (1000 s) after the same test passes. Total duration is settling time plus these retained durations; no fixed settling time is assumed. Sample interval is approximately 0.84–0.86 s; verify it from the actual CSV.

Keep output limits/interlocks unchanged, T1 below 56 °C with margin, and period ≥100 s. Stop at any safety event. Use the same raw CSV through transitions where supported; record segment and settings. The GUI’s phase continuity during period changes must be verified before making that transition; no code change or phase-continuity guarantee is made by this analysis.

Use the pilot amplitudes and phases to choose at least three measurable rod sensors, aiming for far/first amplitude near 1/e and total lag roughly 0.5–2 rad where feasible. Do not move sensors solely to force a fit. If they move, remeasure positions and update the map before production. Save raw/event files, acquisition checkpoint, fit windows, cycle tests, per-sensor fits/residuals and spatial plots. Ambient remains the logged estimate; measure room temperature independently when possible.
'''
(OUT/'README.md').write_text(intro+'\n'.join(notes)+end)
print(json.dumps(sources));print('Rod quality:')
for r in summary:
 if r['channel']!='TEC_C':print(r['period_s'],r['channel'],round(r['amplitude_C'],3),round(r['residual_rms_C'],3))
