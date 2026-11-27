"""Fit the last five measured complete cycles; document settling shortfalls."""
from pathlib import Path
import csv,json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/stage_5/available_intervals';OUT.mkdir(parents=True,exist_ok=True)
summary=[];manifest=[]
for period,prefix in [(300,'20261123_101037'),(400,'20261123_104402'),(500,'20261123_121220')]:
 p=next(p for p in (ROOT/'python/run_data').glob('run_'+prefix+'*.csv') if not p.stem.endswith('_commands'));blob=p.read_bytes();rows=list(csv.DictReader(blob.decode().splitlines()));r=[v for v in rows if v['run_state']=='RUNNING' and v['control_mode']=='PI'];step=r[-1]['step'];r=[v for v in r if v['step']==step];events=[json.loads(l) for l in p.with_name(p.stem+'_events.jsonl').read_text().splitlines() if l.strip()];o=next(e['phase_origin_s'] for e in events if e.get('event')=='sine_phase_origin' and str(e.get('segment_id'))==step)
 t=np.array([float(v['time_ms'])/1000 for v in r]);n=int((t[-1]-o)/period);assert n>=5;lo=o+(n-5)*period;hi=o+n*period;mask=(t>=lo)&(t<hi);z=2*np.pi*(t[mask]-o)/period;A=np.column_stack([np.ones(sum(mask)),np.sin(z),np.cos(z)])
 folder=OUT/str(period);folder.mkdir(exist_ok=True);fig,axes=plt.subplots(6,2,figsize=(12,13),sharex=True,constrained_layout=True)
 for j,ch in enumerate(['TEC_C','T1_C','T2_C','T3_C','T4_C','T5_C']):
  y=np.array([float(v[ch]) for v in r])[mask];b=np.linalg.lstsq(A,y,rcond=None)[0];pred=A@b;res=y-pred
  summary.append(dict(period_s=period,channel=ch,mean_C=b[0],amplitude_C=np.hypot(*b[1:]),phase_rad=np.arctan2(b[2],b[1]),residual_rms_C=np.sqrt(np.mean(res**2)),residual_amplitude_C=np.ptp(res)/2,start_s=lo,end_s=hi,status='Provisional measured interval; five post-settling cycles not established'))
  axes[j,0].plot(t[mask]-lo,y,lw=.8);axes[j,0].plot(t[mask]-lo,pred,'--',lw=1);axes[j,0].set_ylabel(ch+' (°C)');axes[j,1].plot(t[mask]-lo,res,lw=.8);axes[j,1].set_ylabel('Residual (°C)')
 axes[-1,0].set_xlabel('Time from fit start (s)');axes[-1,1].set_xlabel('Time from fit start (s)');fig.suptitle(f'{period} s: last five measured complete cycles — provisional');fig.savefig(folder/'fits_and_residuals.png',dpi=140);plt.close(fig)
 manifest.append(dict(period_s=period,raw_file=str(p.relative_to(ROOT)),sha256=hashlib.sha256(blob).hexdigest(),phase_origin_s=o,start_cycle=n-4,end_cycle=n,start_s=lo,end_s=hi,status='Provisional; settling/retained-cycle protocol shortfall'))
for name,data in [('selection_manifest.csv',manifest),('sensor_fits.csv',summary)]:
 with (OUT/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
lines=['# Available measured production intervals','','Use the last five complete cycles from each selected raw record, as requested. These are **provisional measured fit intervals**, not five certified post-settling cycles. No measurements were generated, simulated, removed from the source, or relabeled as settled. Partial end cycles are excluded from fitting and remain in the raw record.','','| Period (s) | Cycles | Arduino interval (s) |','|---|---|---|']
for m in manifest:lines.append(f'| {m["period_s"]} | {m["start_cycle"]}–{m["end_cycle"]} | {m["start_s"]:.3f}–{m["end_s"]:.3f} |')
lines+=['','## Shortcoming and effect on interpretation','','The 300 s record did not demonstrate two consecutive settling passes for a qualifying sensor set before ending. The 400 s interval includes cycles used to establish settling, leaving only two full cycles after confirmation. The selected 500 s record includes startup and did not establish the required settling pass. Thus these selections depart from the requirement for five cycles after settling. Residual drift/startup may bias mean, amplitude, phase, and later spatial/transport estimates. Fit residuals and sensitivity to shorter later windows must be used to assess that bias; numerical fit precision alone does not remove it. No additional experimental acquisition is available from the user. Report this limitation explicitly in A5.','','Fits use a constant plus sine and cosine at the recorded forcing period, without subtracting drift or cleaning raw data. Phase is saved in the common waveform convention; downstream spatial lag must be unwrapped relative to T1 in subsequent analysis. These are descriptive fits, not final uncertainty-qualified material parameters.','','[Selection manifest and source hashes](selection_manifest.csv); [all-sensor fits](sensor_fits.csv); [original settling audit](../README.md).','']
for m in manifest:lines+= [f'## {m["period_s"]} s',f'![Measured fits and residuals]({m["period_s"]}/fits_and_residuals.png)','']
(OUT/'README.md').write_text('\n'.join(lines));print('\n'.join(lines[:10]))
p=ROOT/'docs/stage_5/README.md';s=p.read_text();s+='\n## Selected available intervals\n\nAt the user’s request, [the last five measured complete cycles](available_intervals/README.md) are now fitted at each period. They are provisional and retain the audit’s settling shortfalls; no simulated cycles replace measurements. Use these selections for subsequent analysis with explicit limitations.\n';p.write_text(s)
