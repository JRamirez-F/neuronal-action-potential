"""Step 5 regression audit. Place beside model.py; no model modifications.
Reference equations: Pospischil 2008 p429 and ModelDB 123623 HH_traub.mod / IM_cortex.mod.
"""
from pathlib import Path
from dataclasses import asdict, replace
import hashlib, json, platform, sys
import numpy as np
import scipy
import model
from model import RAT, EDU, FERRET, kinetics, rest, rhs, simulate, features, currents
OUT=Path(__file__).resolve().parent
EXPECTED='d571dac229247148a06f53e279a8a51d5f72e75463bb862b65307ed22d426d43'

def reference(v,p):
    # Independent algebraic transcription. Exact limiting values at removable singularities.
    u=v-p.vt
    def f(x,k): return k if x==0 else x/np.expm1(x/k)
    a=np.array([.32*f(13-u,4),.128*np.exp((17-u)/18),.032*f(15-u,5)])
    b=np.array([.28*f(u-40,5),4/(1+np.exp((40-u)/5)),.5*np.exp((10-u)/40)])
    q=3**((p.temperature-36)/10)
    return np.r_[a/(a+b),1/(1+np.exp(-(v+35)/10))],np.r_[1/((a+b)*q),p.tau_max/(2.3**((p.temperature-36)/10)*(3.3*np.exp((v+35)/20)+np.exp(-(v+35)/20)))]

def main():
    raw=Path(model.__file__).read_bytes(); normalized=raw.replace(b'\r\n',b'\n')
    sha=hashlib.sha256(raw).hexdigest(); norm=hashlib.sha256(normalized).hexdigest()
    checks=[]
    def add(name,passed,**details):
        checks.append(dict(name=name,passed=bool(passed),**details)); print(f'{"PASS" if passed else "FAIL"} | {name} | {details}')
    add('Frozen model source hash (LF normalized)',norm==EXPECTED,raw_sha256=sha,normalized_sha256=norm)
    rat=dict(diameter=61.4,length=61.4,cm=1.,gl=.0205,el=-70.3,gna=56.,ena=50.,gkd=6.,ek=-90.,gm=.075,vt=-56.2,tau_max=608.,temperature=36.)
    alt=dict(diameter=96,length=96,cm=1.,gl=.1,el=-70,gna=50,ena=50,gkd=5,ek=-100,gm=.07,vt=-55,tau_max=1000,temperature=36.)
    for p,expected in [(RAT,rat),(EDU,{**rat,'vt':-66.5}),(FERRET,alt)]:
        add('Parameter profile: '+p.name,all(getattr(p,k)==v for k,v in expected.items()))
    ei=et=0.; count=0; bounds=True
    for p in (RAT,EDU,FERRET):
        for temp in (26.,36.,46.): # algebra only, not physiological temperature validation
            pp=replace(p,temperature=temp)
            for v in np.r_[np.linspace(-100,60,321),p.vt+13,p.vt+15,p.vt+40]:
                a,b=kinetics(float(v),pp); c,d=reference(float(v),pp)
                ei=max(ei,float(np.max(np.abs(a-c)))); et=max(et,float(np.max(np.abs(b-d)))); count+=1
                bounds &= bool(np.all((a>=0)&(a<=1)) and np.all(b>0))
    add('Independent kinetic equation comparison',ei<1e-10 and et<1e-8 and bounds,points=count,max_inf_error=ei,max_tau_error_ms=et)
    y=rest(EDU); resid=float(np.max(np.abs(rhs(0,y,EDU,0))))
    add('Rest and geometry',abs(y[0]+71.88326710541816)<1e-6 and abs(EDU.capacitance_pf-118.43678640327374)<1e-6 and resid<1e-8,rest_mV=float(y[0]),capacitance_pF=EDU.capacitance_pf,residual=resid)
    f=features(simulate(EDU,((10,15,500),),end=65,dt=.01,max_step=.02))
    add('Reference AP regression',f['spikes']==1 and abs(f['threshold_mV']+55.00589164964656)<.02 and abs(f['peak_mV']-47.991460753789774)<.02 and abs(f['halfwidth_ms']-.712480926897717)<.005,features=f)
    for amp,duration,n in [(200,5,0),(500,1,0),(300,5,1)]:
        f=features(simulate(EDU,((10,10+duration,amp),),end=65,dt=.02,max_step=.04))
        add(f'{amp} pA / {duration} ms regression',f['spikes']==n,spikes=f['spikes'],max_mV=f['max_mV'])
    # Independently compute the Step 4 decomposition and species balance.
    p=EDU; v=y[0]; i,_=currents(y,p); D=p.ena-p.ek; a=p.gl*(p.el-p.ek)/D
    P=-(i[0]+a*(v-p.ena))/(3-(p.ena-v)/D); gNa=a+P/D; gK=p.gl-gNa
    vv=np.linspace(-100,60,1601); err=float(np.max(np.abs(gNa*(vv-p.ena)+gK*(vv-p.ek)+P-p.gl*(vv-p.el))))
    bal=[float(i[0]+gNa*(v-p.ena)+3*P),float(i[1]+i[2]+gK*(v-p.ek)-2*P)]
    add('Leak and pump identity',err<1e-10 and max(map(abs,bal))<1e-10 and abs(P-.165443663301821)<1e-10,algebra_error=err,species_balance=bal,pump_current_density=float(P),gNa=float(gNa),gK=float(gK))
    # Audit local historical output fingerprints, if available. Missing optional records are reported, not silently verified.
    historical={}
    for name in ('strength_duration_results.json','refractory_results.json','repetitive_firing_results.json','resting_conductances_results.json'):
        path=OUT/name
        if path.exists():
            d=json.loads(path.read_text(encoding='utf-8')); h=d.get('model_sha256'); historical[name]=h
            add('Historical model hash: '+name,h in (EXPECTED,sha) and norm==EXPECTED,recorded=h)
        else: historical[name]='not found (optional)'; print('SKIP | '+name+' not found (optional)')
    data=dict(audit_version='0.2-step5.1',python=sys.version,platform=platform.platform(),numpy=np.__version__,scipy=scipy.__version__,checks=checks,historical_outputs=historical,all_checks_passed=all(c['passed'] for c in checks),limitations='Algebraic source transcription and selected regressions only; not NEURON parity or independent experimental validation. Temperature grid tests code algebra only.')
    (OUT/'scientific_audit_results.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    print('All checks passed:',data['all_checks_passed']); return 0 if data['all_checks_passed'] else 1
if __name__=='__main__':raise SystemExit(main())
