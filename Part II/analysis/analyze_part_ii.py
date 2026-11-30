"""Convert saved Angstrom fits to physical properties; never edit raw inputs."""
from pathlib import Path
import csv,json,hashlib,math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2]; P1=ROOT/'Part I'; OUT=ROOT/'Part II/results';OUT.mkdir(exist_ok=True)
def read(p):return list(csv.DictReader(p.open()))
def save(name,rr):
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
# Literature nominal properties. Bounds below are explicit analyst assumptions,
# not manufacturer-certified measurement uncertainties.
rho=2700.;c=896.;d=.0127;L=.205
rb=.01*rho;cb=.05*c;db=.000025;Lb=.001
A=np.pi*d*d/4;P=np.pi*d
KCOEF=[.07918,1.0957,-.07277,.08084,.02803,-.09464,.04179,-.00571,0]
CCOEF=[46.6467,-314.292,866.662,-1298.3,1162.27,-637.795,210.351,-38.3094,2.96344]
def nist(co,T):return 10**sum(a*np.log10(T)**i for i,a in enumerate(co))
print('NIST 300 K:',nist(KCOEF,300),nist(CCOEF,300))
fits=read(P1/'docs/stage_6/spatial_fits/transport_results.csv');means={int(v['period_s']):v for v in read(P1/'docs/stage_6/validity_checks/mean_length_uncertainties.csv')}
runs={}
for period in [100,200]:
 v=json.loads((P1/f'docs/stage_4/pilot_{period}s/provenance.json').read_text());runs[period]=(P1/v['source'],v['origin_s'])
for v in read(P1/'docs/stage_5/available_intervals/selection_manifest.csv'):runs[int(v['period_s'])]=(P1/v['raw_file'],float(v['phase_origin_s']))
rng=np.random.default_rng(20261130);results=[];inputs=[];valid=[];sens=[];provenance=[]
for name,value,bound,unit,source in [('rho',rho,rb,'kg/m3','6061-T6 nominal; analyst ±1% uniform bound'),('c',c,cb,'J/(kg K)','6061-T6 nominal; analyst ±5% uniform bound'),('d',d,db,'m','sensor map provisional caliper bound'),('L',L,Lb,'m','sensor map provisional ruler bound')]:inputs.append(dict(quantity=name,value=value,bound=bound,unit=unit,source=source))
inputs.extend([dict(quantity='A',value=A,bound=A*2*db/d,unit='m2',source='pi*d^2/4; first-order diameter bound'),dict(quantity='P',value=P,bound=np.pi*db,unit='m',source='pi*d; same diameter, correlated with A')])
for i,(x,b) in enumerate(zip([0,.0275,.05,.08,.1075],[0,.001,.001,.002,.003]),1):inputs.append(dict(quantity=f'x_T{i}',value=x,bound=b,unit='m',source='Part I sensor map; simplified bounds, correlated endpoints unresolved'))
for row in fits:
 period=int(row['period_s']);lo=float(row['start_s']);hi=float(row['end_s']);path,origin=runs[period]
 rr=[v for v in read(path) if v.get('run_state')=='RUNNING' and lo<=float(v['time_ms'])/1000<hi]
 t=np.array([float(v['time_ms'])/1000 for v in rr]);Y=np.array([[float(v[f'T{j}_C']) for j in range(1,5)] for v in rr])
 def fit(mask):
  z=2*np.pi*(t[mask]-origin)/period;mat=np.column_stack([np.ones(mask.sum()),np.sin(z),np.cos(z)])
  coeff=np.linalg.lstsq(mat,Y[mask],rcond=None)[0];return np.hypot(coeff[1],coeff[2]),np.unwrap(np.arctan2(coeff[2],coeff[1]))
 B,ph=fit(np.ones(len(t),dtype=bool));cycle=[fit((t>=lo+j*period)&(t<lo+(j+1)*period)) for j in range(5)]
 bs=np.array([v[0] for v in cycle]);ps=ph+np.angle(np.exp(1j*(np.array([v[1] for v in cycle])-ph)))
 samples=[]
 for j in range(4000):
  ids=rng.integers(0,5,5);x=np.array([0,.0275,.05,.08])+rng.uniform(-np.array([0,.001,.001,.002]),np.array([0,.001,.001,.002]))
  q=-np.polyfit(x,np.log(bs[ids].mean(axis=0)),1)[0];qp=-np.polyfit(x,ps[ids].mean(axis=0),1)[0]
  kap=(2*np.pi/period)/(2*q*qp);nu=kap*(q*q-qp*qp)
  rd=rng.uniform(rho-rb,rho+rb);cd=rng.uniform(c-cb,c+cb);dd=rng.uniform(d-db,d+db)
  k=rd*cd*kap;h=rd*cd*nu*dd/4
  samples.append([q,qp,kap,nu,k,h,nu/kap,nu*dd*dd/(16*kap)])
 s=np.array(samples);np.savez_compressed(OUT/f'joint_samples_{period}s.npz',samples=s,columns=np.array(['q','qprime','kappa','nu','k','h','m2_periodic','Bi_A_over_P']))
 q=float(row['q_per_m']);qp=float(row['qprime_per_m']);kap=float(row['kappa_m2_s']);nu=float(row['nu_per_s']);k=rho*c*kap;h=rho*c*nu*d/4
 r=dict(period_s=period,status=row['status'],start_s=lo,end_s=hi,omega_rad_s=2*np.pi/period,q_per_m=q,qprime_per_m=qp,kappa_m2_s=kap,nu_per_s=nu,k_W_mK=k,h_W_m2K=h)
 for j,key in enumerate(['q_per_m','qprime_per_m','kappa_m2_s','nu_per_s','k_W_mK','h_W_m2K','m2_periodic','Bi_A_over_P']):
  r[key+'_conditional_sd']=s[:,j].std(ddof=1);r[key+'_low95'],r[key+'_high95']=np.percentile(s[:,j],[2.5,97.5])
 r['q_qprime_covariance']=np.cov(s[:,:2],rowvar=False)[0,1];r['k_h_covariance']=np.cov(s[:,4:6],rowvar=False)[0,1];r['k_minus_167_percent']=100*(k/167-1);results.append(r)
 m=float(means[period]['m_per_m']);me=float(means[period]['m_plot_error'])
 valid.append(dict(period_s=period,mu=float(means[period]['mu']),m_per_m=m,m_conditional_error=me,m2_mean=m*m,m2_mean_linear_error=2*m*me,m2_periodic=nu/kap,m2_periodic_conditional_sd=s[:,6].std(ddof=1),h_from_stationary_with_periodic_k=m*m*k*d/4,Bi_periodic=nu*d*d/(16*kap),Bi_mean=m*m*d*d/16,Bi_radius_mean=m*m*d*d/8,positive_loss_model=nu>0))
 for suffix in ['last3','with_drift']:
  kk=rho*c*float(row['kappa_m2_s_'+suffix]);hh=rho*c*float(row['nu_per_s_'+suffix])*d/4;sens.append(dict(period_s=period,variant=suffix,k_W_mK=kk,h_W_m2K=hh,k_shift_percent=100*(kk/k-1),h_shift_W_m2K=hh-h))
 provenance.append(dict(path=str(path.relative_to(ROOT)),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),start_s=lo,end_s=hi,period_s=period))
save('physical_properties.csv',results);save('input_parameters.csv',inputs);save('final_validity_checks.csv',valid);save('window_sensitivity.csv',sens)
# Exact finite-tip corrections use fitted q and qprime, not literature guesses.
fin=[]
for r in results:
 z=complex(r['q_per_m'],r['qprime_per_m'])
 for j,x in enumerate([0,.0275,.05,.08,.1075],1):
  ratio=(1+np.exp(-2*z*(L-x)))/(1+np.exp(-2*z*L));fin.append(dict(period_s=r['period_s'],sensor=f'T{j}',x_m=x,retained=j<=4,complex_error=abs(ratio-1),amplitude_change=abs(ratio)-1,phase_change_rad=np.angle(ratio),passes_5percent=abs(ratio-1)<=.05))
save('finite_tip_checks.csv',fin)
# Compare final dimensional quantities across forcing periods.
f,axs=plt.subplots(1,2,figsize=(11,4),layout='constrained')
for ax,key,title in zip(axs,['k_W_mK','h_W_m2K'],['Thermal conductivity (W/(m K))','Effective side heat transfer (W/(m² K))']):
 for r in results:ax.errorbar(r['period_s'],r[key],yerr=r[key+'_conditional_sd'],fmt='o' if r['period_s']<300 else 's',color='C0' if r['period_s']<300 else 'C1')
 ax.set(xlabel='Forcing period (s)',ylabel=title,xticks=[100,200,300,400,500]);ax.grid(alpha=.2)
axs[0].axhspan(min(nist(KCOEF,300),167),max(nist(KCOEF,300),167),alpha=.15,color='green',label='Published nominal reference span, not tolerance');axs[0].legend(fontsize=7)
axs[1].axhline(0,color='black',lw=.8);axs[1].axhspan(2,25,color='grey',alpha=.1,label='Illustrative natural-air scale 2–25; not acceptance');axs[1].legend(fontsize=7)
f.suptitle('Conditional SD bars; squares: provisional long-period selections');f.savefig(OUT/'physical_properties.png',dpi=170);plt.close(f)
prov=dict(raw_sources=provenance,analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),seed=20261130,draws=4000,rho_kg_m3=rho,c_J_kgK=c,assumed_uniform_bounds=dict(rho=rb,c=cb,d_m=db,L_m=Lb),nist_300K=dict(k=nist(KCOEF,300),c=nist(CCOEF,300)),sources=['https://online.kaiseraluminum.com/depot/PublicProductInformation/Document/1011/Kaiser_Aluminum_Soft_Alloy_Tube.pdf','https://www.nist.gov/mml/acmd/aluminum-6061-t6-uns-aa96061'],limitations='Conditional cycle/position/material assumptions; not total confidence or instrument calibration. Period timing treated exact. No clipping of negative nu or h.')
(OUT/'provenance.json').write_text(json.dumps(prov,indent=2)+'\n')
for r in results:print(r['period_s'],f"k={r['k_W_mK']:.2f} +/- {r['k_W_mK_conditional_sd']:.2f}; h={r['h_W_m2K']:.2f} +/- {r['h_W_m2K_conditional_sd']:.2f}")
