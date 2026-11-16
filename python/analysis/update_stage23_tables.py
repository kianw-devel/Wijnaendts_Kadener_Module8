"""Updated S18.4–S18.8 tables from immutable snapshots and numerical one-lump runs.
No raw-file edits. Common fit: mean + sine + cosine, without removing drift.
"""
from pathlib import Path
import csv,json,hashlib,os
os.environ.setdefault('MPLCONFIGDIR','/tmp/module8-matplotlib')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];S2=ROOT/'docs/stage_2';S3=ROOT/'docs/stage_3'
D2=S2/'updated_comparison';D3=S3/'updated_comparison'
for d in (D2,D3):d.mkdir(exist_ok=True)
inputs=[]
def read(p):
    blob=p.read_bytes();inputs.append(dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(blob).hexdigest()))
    return list(csv.DictReader(blob.decode().splitlines()))
def save(p,rows):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def fit(t,y,reference,period):
    z=t-t[0];w=2*np.pi/period;X=np.column_stack([np.ones(len(t)),np.sin(w*z),np.cos(w*z)])
    b=np.linalg.lstsq(X,y,rcond=None)[0];br=np.linalg.lstsq(X,reference,rcond=None)[0];pred=X@b;res=y-pred
    lag=(np.arctan2(br[2],br[1])-np.arctan2(b[2],b[1])+np.pi)%(2*np.pi)-np.pi
    return dict(mean_TEC_C=float(b[0]),fundamental_amplitude_C=float(np.hypot(b[1],b[2])),residual_amplitude_C=float(np.ptp(res)/2),fit_rms_C=float(np.sqrt(np.mean(res**2))),phase_lag_deg=float(np.degrees(lag))),pred,res
def arrays(rs):
    return tuple(np.array([float(r[k]) for r in rs]) for k in ('time_ms','TEC_C','signed_pwm'))
# Preserve the same experiment windows already documented, with the updated fit definition.
bm=next(r for r in read(S2/'analysis_output/tec_metrics.csv') if float(r['period_s'])==100)
zero=read(S2/'analysis_output/input_snapshot_fbdf1eb4a069/raw.csv')
zero=[r for r in zero if float(bm['window_start_arduino_s'])<=float(r['time_ms'])/1000<=float(bm['window_end_arduino_s'])]
pp=json.loads((S2/'analysis_output/positive_only_settled_provenance.json').read_text());pos=read(ROOT/pp['snapshot']/'raw.csv');pos=[r for r in pos if pp['window_start_s']<=float(r['time_ms'])/1000<pp['window_end_s']]
experimental=[];series=[]
for label,ua,ub,rs in [('Zero-centered',0,50,zero),('Positive-only',30,10,pos)]:
    t,y,u=arrays(rs);t=t/1000;m,pred,res=fit(t,y,u,100)
    experimental.append(dict(drive=label,ua_pwm=ua,ub_pwm=ub,period_s=100,window_start_s=t[0],window_end_s=t[-1],**m))
    series.append((label,t-t[0],y,u,pred,res))
save(D2/'experimental_table.csv',experimental)
# Same historical measured parameters for both numerical experiments; no fitted simulation parameters.
heat=.4872434257285;cool=.19566755027076152;tau=97.;room=23.52
sim=[];simseries=[]
for label,ua,ub in [('Zero-centered',0,50),('Positive-only',30,10)]:
    def rhs(t,Y):
        u=ua+ub*np.sin(2*np.pi*t/100)
        return [(room+(heat if u>=0 else cool)*u-Y[0])/tau]
    # Wait 30 periods; fit the final three, after initial-condition memory decays.
    t=np.arange(2700,3000,.1)
    # Fixed-step fourth-order Runge–Kutta; halve the step to verify convergence.
    def integrate(dt):
        Y=room; values=[]
        for j in range(int(3000/dt)):
            now=j*dt
            if j>=int(2700/dt) and j % int(round(.1/dt)) == 0: values.append(Y)
            k1=rhs(now,[Y])[0];k2=rhs(now+dt/2,[Y+dt*k1/2])[0]
            k3=rhs(now+dt/2,[Y+dt*k2/2])[0];k4=rhs(now+dt,[Y+dt*k3])[0]
            Y+=dt*(k1+2*k2+2*k3+k4)/6
        return np.array(values)
    coarse=integrate(.05); y=integrate(.025)
    assert len(y)==len(t) and np.max(abs(y-coarse))<1e-5
    u=ua+ub*np.sin(2*np.pi*t/100);m,pred,res=fit(t,y,u,100)
    sim.append(dict(drive=label,ua_pwm=ua,ub_pwm=ub,period_s=100,room_C=room,chi_h_C_per_pwm=heat,chi_c_C_per_pwm=cool,tau_s=tau,**m))
    simseries.append((label,t-t[0],y,u,pred,res))
    filename='zero_centered_simulation_trace.csv' if ua==0 else 'positive_only_simulation_trace.csv'
    with (D2/filename).open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['time_s','temperature_C','signed_pwm','fitted_temperature_C','residual_C']);writer.writerows(zip(t-t[0],y,u,pred,res))
    if ua>ub:
        expected=heat*ub/np.sqrt(1+(2*np.pi*tau/100)**2)
        assert abs(m['fundamental_amplitude_C']-expected)<1e-7
        assert abs(m['mean_TEC_C']-(room+heat*ua))<1e-7
save(D2/'one_lump_simulation_table.csv',sim)
for filename,ss,title in [('experimental_waveforms.png',series,'Measured 100 s raw-PWM trials'),('one_lump_simulation.png',simseries,'Numerical one-lump simulation: same measured parameters')]:
    fig,ax=plt.subplots(3,2,figsize=(11,8),sharex='col')
    for c,(label,t,y,u,pred,res) in enumerate(ss):
        ax[0,c].plot(t,y,label='Temperature');ax[0,c].plot(t,pred,'--',label='Common sine fit');ax[0,c].set_title(label);ax[0,c].legend(fontsize=8)
        ax[1,c].plot(t,u,color='black');ax[2,c].plot(t,res)
        for j,lab in enumerate(['TEC temperature (°C)','Signed PWM','Residual (°C)']):ax[j,c].set_ylabel(lab);ax[j,c].grid(alpha=.2)
        ax[2,c].set_xlabel('Time in fit interval (s)')
        if filename=='one_lump_simulation.png' and c==1:
            ax[2,c].set_ylim(-.01,.01)
            ax[2,c].text(.5,.9,'Residual below 1e−8 °C (numerical precision)',ha='center',transform=ax[2,c].transAxes,fontsize=8)
    fig.suptitle(title);fig.tight_layout();fig.savefig(D2/filename,dpi=150);plt.close(fig)
lines=['# S18.4: Updated waveform-shape comparison','', 'Common fit: Tfit = a + b sin(ωt) + c cos(ωt), including its fitted mean. Residual amplitude is (max residual − min residual)/2. No linear drift is subtracted. These updated values therefore differ slightly from the earlier sine-plus-drift RMS analysis. RMS residual is not residual amplitude.','', '## Experiment','', '| 100 s drive | ua (PWM) | ub (PWM) | Fundamental amplitude (°C) | Residual amplitude (°C) |','|---|---:|---:|---:|---:|']
for r in experimental:lines.append(f'| {r["drive"]} | {r["ua_pwm"]} | {r["ub_pwm"]} | {r["fundamental_amplitude_C"]:.4f} | {r["residual_amplitude_C"]:.4f} |')
lines+=['','![Experiment](experimental_waveforms.png)','','The two documented experimental intervals contain two approximately repeatable TEC cycles each; no new claim of all-sensor stationarity is made. The zero-centered record uses ub=50; the positive-only record uses ub=10 after the higher-power pilot reached the stop threshold. Reduced ub and the changed mean temperature limit attribution solely to polarity reversal.','', '## One-lump numerical simulation','', 'Both cases use Troom=23.52 °C, χh=0.48724343 °C/PWM, χc=0.19566755 °C/PWM and τth=97 s. Integrate τth dT/dt = Troom + χ(u)u − T, switching susceptibility with the sign of u. Fit the last three cycles of a 3000 s simulation. These are offline numerical model results, not readings exported from the course GUI.','', '| 100 s drive | ua (PWM) | ub (PWM) | Fundamental amplitude (°C) | Residual amplitude (°C) |','|---|---:|---:|---:|---:|']
for r in sim:lines.append(f'| {r["drive"]} | {r["ua_pwm"]} | {r["ub_pwm"]} | {r["fundamental_amplitude_C"]:.4f} | {r["residual_amplitude_C"]:.4f} |')
lines+=['','![Simulation](one_lump_simulation.png)','','Positive-only PWM gives a smaller measured residual relative to its fundamental amplitude. The one-lump model also predicts less distortion when the drive stays on one constant-gain heating branch. Remaining experimental residuals can include drift, sensor noise, thermal dynamics absent from the one-lump model and temperature-dependent actuator response. The amplitude/temperature changes prevent claiming polarity reversal as the only cause.','', 'Parameters are historical apparatus measurements, not a fresh calibration of the attached rod. If the instructor requires operating the specific course GUI, its Apply/Reset/Run and displayed outputs remain to be checked there; no GUI execution is claimed.','']
(D2/'README.md').write_text('\n'.join(lines))
# Tracking windows: preserve prior selections and sign-convert only in the new tables.
specs=[('Feedforward','feedforward',446.182,746.182),('P-only Kp=1','p_only',155.332,455.332),('Initial PI Kp=1 Ki=0.08','pi_initial',752.657,1052.657),('PI Kp=2 Ki=0.08','pi_kp2',248.513,548.513)]
tracking=[]
for label,folder,lo,hi in specs:
    folder=S3/folder;pr=json.loads((folder/'provenance.json').read_text());rs=read(folder/pr['snapshot']/'raw.csv');rs=[r for r in rs if lo<=float(r['time_ms'])/1000<hi and r['run_state']=='RUNNING'];tracking.append((label,rs,pr['source']))
prov=json.loads((S3/'tuning/provenance.json').read_text());item=next(x for x in prov['inputs'] if '115842_877238' in x['file']);rs=read(ROOT/item['snapshot']/'raw.csv');lo,hi=prov['selected_window_s'];rs=[r for r in rs if lo<=float(r['time_ms'])/1000<hi and r['run_state']=='RUNNING'];tracking.append(('Selected PI Kp=20 Ki=0.5',rs,item['file']))
track=[];fitseries=[]
for label,rs,source in tracking:
    t,y,u=arrays(rs);t=t/1000;sp=np.array([float(r['setpoint_C']) for r in rs]);m,pred,res=fit(t,y,sp,100)
    row=dict(trial=label,source=source,kp=float(rs[0]['kp']) if rs[0]['control_mode']!='FEEDFORWARD' else '',ki=float(rs[0]['ki']) if rs[0]['control_mode']=='PI' else (0 if rs[0]['control_mode']=='P_ONLY' else ''),period_s=100,Ta_C=40,Tb_C=16,window_start_s=t[0],window_end_s=t[-1],median_sample_interval_s=np.median(np.diff(t)),**m,mean_error_measured_minus_requested_C=np.mean(y)-40,amplitude_ratio=m['fundamental_amplitude_C']/16,rms_tracking_error_C=np.sqrt(np.mean((y-sp)**2)),saturation_fraction=np.mean(abs(u)>=255),peak_selected_TEC_C=y.max())
    track.append(row);fitseries.append((label,t-t[0],y,sp,pred))
save(D3/'tracking_comparison.csv',track)
ff=track[0];ua=(40-23.5)/heat;ub=16/heat
feed=[dict(case='S18.5 static calibration prediction',ua_pwm=ua,ub_pwm=ub,mean_TEC_C=40,amplitude_C=16,phase_lag_deg=0),dict(case='S18.6 measured response',ua_pwm=ua,ub_pwm=ub,mean_TEC_C=ff['mean_TEC_C'],amplitude_C=ff['fundamental_amplitude_C'],phase_lag_deg=ff['phase_lag_deg'])]
save(D3/'feedforward_prediction_vs_measurement.csv',feed)
# Reformat all recorded tuning pilots: keep incomplete metrics out of the settled-results columns.
log=read(S3/'tuning/all_trials.csv');triallog=[]
for r in log:
    adequate=int(r['fit_cycles'])>=3
    triallog.append(dict(period_s=r['period_s'],kp=r['kp'],ki=r['ki'],sample_interval_s='',mean_TEC_C=r['mean_TEC_C'] if adequate else '',amplitude_ratio=r['amplitude_ratio'] if adequate else '',phase_lag_deg=float(r['phase_lag_s'])*360/float(r['period_s']) if adequate else '',rms_tracking_error_C=r['rms_tracking_error_C'] if adequate else '',saturation_fraction=r['saturation_fraction'],peak_TEC_C=r['peak_TEC_C'],run=r['file'],notes=('Three complete fitted cycles; approximate repeatability only' if adequate else f'Pilot/transition: {r["fit_cycles"]} complete fitted cycles; settled metrics unavailable')))
    # Compute timing from exact preserved snapshot, only rows matching these gains/step.
    it=next(x for x in prov['inputs'] if x['file'].endswith('/'+r['file']));allr=read(ROOT/it['snapshot']/'raw.csv');tt=[float(x['time_ms'])/1000 for x in allr if x['step']==r['step'] and x['kp']==f'{float(r["kp"]):.6f}' and x['ki']==f'{float(r["ki"]):.6f}' and x['run_state']=='RUNNING'];
    if len(tt)>1:triallog[-1]['sample_interval_s']=np.median(np.diff(tt))
p_only=track[1]
triallog.insert(0,dict(period_s=100,kp=1,ki=0,sample_interval_s=p_only['median_sample_interval_s'],mean_TEC_C=p_only['mean_TEC_C'],amplitude_ratio=p_only['amplitude_ratio'],phase_lag_deg=p_only['phase_lag_deg'],rms_tracking_error_C=p_only['rms_tracking_error_C'],saturation_fraction=p_only['saturation_fraction'],peak_TEC_C=p_only['peak_selected_TEC_C'],run=Path(p_only['source']).name,notes='Initial P-only; same Kp as initial PI; selected three-cycle interval'))
for row in triallog:
    if float(row['kp'])==20 and float(row['ki'])==.5 and row['mean_TEC_C']!='':row['notes']+='; selected 100 s gains; essentially no headroom below 56 °C'
    if float(row['peak_TEC_C'])>=56:row['notes']+='; recorded TEC reached/exceeded host 56 °C threshold, inspect stop events'
save(D3/'gain_trial_log.csv',triallog)
fig,ax=plt.subplots(3,1,figsize=(10,8),sharex=True)
for a,i in zip(ax,[0,1,4]):
    label,t,y,sp,pred=fitseries[i];a.plot(t,sp,'--',label='Requested');a.plot(t,y,label='Measured TEC');a.set(title=label,ylabel='Temperature (°C)');a.legend(fontsize=8);a.grid(alpha=.2)
ax[-1].set_xlabel('Time in selected interval (s)');fig.tight_layout();fig.savefig(D3/'three_method_tracking.png',dpi=150);plt.close(fig)
lines=['# S18.5–S18.8: Updated tracking comparison','', 'Requested settings for every row below: Ta=40 °C, Tb=16 °C, period=100 s. No 15 °C-amplitude trial is substituted. Phase lag is in degrees; positive means TEC follows the requested setpoint. Mean error is measured mean minus requested mean. Fundamental fits use a constant plus sine and cosine, without a drift term.','', '## Feedforward prediction and measurement','', '| 100 s case | ua (PWM) | ub (PWM) | Mean TEC (°C) | Amplitude (°C) | Phase lag (°) |','|---|---:|---:|---:|---:|---:|']
for r in feed:lines.append(f'| {r["case"]} | {r["ua_pwm"]:.3f} | {r["ub_pwm"]:.3f} | {r["mean_TEC_C"]:.3f} | {r["amplitude_C"]:.3f} | {r["phase_lag_deg"]:.2f} |')
lines+=['','ua=(Ta−Troom)/χh and ub=Tb/χh, using the recorded Troom=23.5 °C. The predicted command stays positive (about 1.03–66.70 PWM); the recorded applied feedforward PWM is 1–67 after rounding. Static equilibrium calibration predicts amplitude 16 °C, but the thermal response attenuates and delays a 100 s drive.','', '## Tracking results','', '| Trial | Mean error (°C) | Fitted/requested amplitude | Phase lag (°) | RMS tracking error (°C) |','|---|---:|---:|---:|---:|']
for r in track:lines.append(f'| [{r["trial"]}](../../../{r["source"]}) | {r["mean_error_measured_minus_requested_C"]:.3f} | {r["amplitude_ratio"]:.4f} | {r["phase_lag_deg"]:.2f} | {r["rms_tracking_error_C"]:.3f} |')
lines+=['','![Three-method comparison](three_method_tracking.png)','','Initial P-only and PI use the same Kp=1. Integral action removes most mean droop, but initial PI amplitude/phase tracking remains poor. Increasing Kp and retuning Ki produces nearly the requested amplitude at the selected Kp=20, Ki=0.5. Gain units are PWM/°C and PWM/(°C s). The [trial log](gain_trial_log.csv) preserves unsuccessful and brief attempts. It uses the last complete cycles available in each full trial snapshot, which can be later than the fixed comparison windows above; blank settled metrics mean insufficient complete cycles, not zero error.','', '## Numerical evaluation criteria','', 'For explicit retrospective comparison, use |mean error| ≤1 °C, amplitude-ratio error ≤10%, and |phase lag| ≤20°. These are chosen analysis tolerances, not instructor-specified thresholds or criteria declared before acquisition. They are separate from settling and all safety limits. Under these tolerances only the selected PI row meets all three tracking conditions. It nevertheless reached 55.999 °C, essentially at the 56 °C stop threshold, so it has inadequate demonstrated overshoot margin.','', 'Feedforward achieves a mean near the target but misses amplitude/phase tolerances. P-only retains mean droop and attenuates the waveform. Initial PI fixes the mean but not amplitude/phase; tuned PI improves all three. The historical static susceptibility does not compensate dynamic lag. Differences between fitted sine and measured traces, and residual mean drift, remain documented in the original reports.','', '## Remaining work requiring acquisition or the course simulator','', '- Run the 200 s and 300 s PI tests, beginning with the previous selected gains and recording any retuning or safety stops. No such records were found in the saved data.', '- If the proposed amplitude reduction to 15 °C is adopted, obtain feedforward/P/PI comparison runs at that same revised amplitude. Keep the existing 16 °C results as tuning evidence.', '- Perform the focused coupled TEC–rod simulator P-only/PI comparison at the same Kp. Save at least three settled cycles, gains, metrics, feedback-sensor identity and output units. Existing preview screenshots are not this controlled comparison.', '- The selected experimental intervals show approximate periodic TEC behavior with residual drift, not a previously declared numerical settling pass. Stronger settling evidence may require further recording.', '', 'Reproduce the updated tables and one-lump numerical runs with `python3 python/analysis/update_stage23_tables.py`. Exact snapshots and SHA-256 hashes are listed in provenance.json. Raw acquisition files and old metric sign conventions remain unchanged.','']
(D3/'README.md').write_text('\n'.join(lines))
for parent,header in [(S2,'## Updated S18.4 tables'),(S3,'## Updated S18.5–S18.8 tables')]:
    p=parent/'README.md';s=p.read_text();link=f'\n{header}\n\nSee the [updated comparison](updated_comparison/README.md) for the new table definitions and remaining requirements.\n';p.write_text(s if header in s else s+link)
provenance=dict(analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),common_fit='constant + sine + cosine; no drift term',inputs=inputs,one_lump_parameters=dict(chi_h=heat,chi_c=cool,tau_s=tau,ambient_C=room),simulation_method='RK4 at 0.025 s, checked against 0.05 s (<1e-5 °C); final three periods of 3000 s')
(D3/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
print('Experimental waveform metrics:',experimental)
print('One-lump metrics:',sim)
print('Tracking rows:',len(track),'trial-log rows:',len(triallog))
