"""Verify saved conversions, source hashes and local report links."""
from pathlib import Path
from urllib.parse import unquote
import csv,json,hashlib,re,math
R=Path(__file__).resolve().parents[2];O=R/'Part II/results'
p=json.loads((O/'provenance.json').read_text());rr=list(csv.DictReader((O/'physical_properties.csv').open()))
checks=[]
for v in p['raw_sources']:
 assert hashlib.sha256((R/v['path']).read_bytes()).hexdigest()==v['sha256'];checks.append('raw hash '+v['path'])
for v in rr:
 kap=float(v['kappa_m2_s']);nu=float(v['nu_per_s']);k=float(v['k_W_mK']);h=float(v['h_W_m2K']);q=float(v['q_per_m']);qp=float(v['qprime_per_m'])
 assert math.isclose(k,p['rho_kg_m3']*p['c_J_kgK']*kap,rel_tol=1e-12)
 assert math.isclose(h,p['rho_kg_m3']*p['c_J_kgK']*nu*.0127/4,rel_tol=1e-12)
 assert math.isclose(kap,(2*math.pi/int(v['period_s']))/(2*q*qp),rel_tol=1e-12)
 assert float(v['k_W_mK_conditional_sd'])>0
 checks.append('dimensional conversion '+v['period_s'])
assert float(rr[0]['h_W_m2K'])<0,'Negative loss must remain visible'
for path in [R/'Part II/README.md',R/'Part II/final_thermal_transport_analysis.md',R/'Part I/docs/assessments/final_thermal_transport_analysis.md']:
 for dest in re.findall(r'\]\(([^)]+)\)',path.read_text()):
  if not dest.startswith(('http','#')):assert (path.parent/unquote(dest)).exists(),(path,dest)
 checks.append('local links '+str(path.relative_to(R)))
assert hashlib.sha256((R/'Part II/analysis/analyze_part_ii.py').read_bytes()).hexdigest()==p['analysis_sha256']
(O/'verification.txt').write_text('\n'.join(['PASS: '+v for v in checks]+['PASS: negative loss retained; script hash matched'])+'\n')
print('PASS:',len(checks)+2,'checks')
