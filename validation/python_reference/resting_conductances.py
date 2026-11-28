"""Model 0.2 Step 4: exact leak decomposition and constant-pump bookkeeping.
Copy beside unchanged model.py; run with Python. No concentration dynamics.
"""
from pathlib import Path
from dataclasses import asdict
import hashlib, json, csv
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
import model
from model import EDU, rest, currents, kinetics, simulate, features
OUT=Path(__file__).resolve().parent
F=96485.33212  # C/mol, rounded from exact SI Faraday constant
NA=6.02214076e23 # mol^-1, exact SI Avogadro constant
DT=.02; STEP=.1; RTOL=1e-9; ATOL=1e-11
NAMES=('Nav','Kv delayed rectifier','M-type Kv','Na leak','K leak','Pump net')

def derive(p=EDU):
    y=rest(p); v=y[0]; i,_=currents(y,p); d=p.ena-p.ek
    a=p.gl*(p.el-p.ek)/d
    A=-(i[0]+a*(v-p.ena))
    P=A/(3-(p.ena-v)/d)
    ap=a+P/d
    if not (0<=a<=p.gl and 0<=ap<=p.gl and P>=0):
        raise ValueError('Nonphysical conductance/pump for this profile')
    return dict(rest_mV=float(v),passive_gNa=a,passive_gK=p.gl-a,pump_gNa=ap,pump_gK=p.gl-ap,pump_current_density=float(P))

def split(y,p,coeff,mode):
    v=y[0]; i,_=currents(y,p)
    a,b,P=(coeff['pump_gNa'],coeff['pump_gK'],coeff['pump_current_density']) if mode=='pump' else (coeff['passive_gNa'],coeff['passive_gK'],0.)
    return np.array([i[0],i[1],i[2],a*(v-p.ena),b*(v-p.ek),np.ones_like(v)*P])

def species(i):
    # outward positive; pump moves 3 Na outward and 2 K inward
    return np.array([i[0]+i[3]+3*i[5],i[1]+i[2]+i[4]-2*i[5]])

def run_split(p,pulses,end,coeff,mode,dt=DT,step=STEP):
    def rhs(t,y,c):
        inf,tau=kinetics(y[0],p)
        return np.r_[(c*1e-6/p.area-split(y,p,coeff,mode).sum())/p.cm,(inf-y[1:])/tau]
    edges=sorted({0.,float(end),*(x for a,b,c in pulses for x in (a,b))})
    y=rest(p); times=[]; states=[]; stimulus=[]
    for a,b in zip(edges[:-1],edges[1:]):
        c=sum(c for s,e,c in pulses if s<=(a+b)/2<e)
        tt=np.linspace(a,b,int(np.ceil((b-a)/dt))+1)
        sol=solve_ivp(rhs,(a,b),y,args=(c,),t_eval=tt,rtol=RTOL,atol=ATOL,max_step=step,method='DOP853')
        if not sol.success: raise RuntimeError(sol.message)
        y=sol.y[:,-1]; sl=slice(None) if b==end else slice(None,-1)
        times.extend(sol.t[sl]);states.extend(sol.y.T[sl]);stimulus.extend([c]*len(sol.t[sl]))
    t=np.array(times);y=np.array(states).T;stim=np.array(stimulus); i=split(y,p,coeff,mode)
    return dict(t=t,y=y,stim=stim,i=i,dv=(stim*1e-6/p.area-i.sum(axis=0))/p.cm)

def main():
    p=EDU; a=derive(p); y0=rest(p)
    r0=split(y0,p,a,'passive');r1=split(y0,p,a,'pump')
    print('Derived parameters:',a,flush=True)
    print('Resting currents (outward positive, uA/cm2):',dict(zip(NAMES,r1.tolist())),flush=True)
    print('Net Na, K at rest without pump:',species(r0),flush=True)
    print('Net Na, K at rest with pump:',species(r1),flush=True)
    v=np.linspace(-100,60,1601); yy=np.repeat(y0[:,None],len(v),axis=1);yy[0]=v
    old=currents(yy,p)[0].sum(axis=0)
    errors={m:float(np.max(np.abs(split(yy,p,a,m).sum(axis=0)-old))) for m in ('passive','pump')}
    print('Max algebraic total-current errors:',errors,flush=True)
    protocols=[('rest',(),100),('subthreshold',((10,15,200),),100),('single_AP',((10,15,500),),500),('paired',((2,3,2000),(5.77,6.77,2000)),80),('train',((10,1010,100),),1510)]
    rows=[]; single=None; train=None
    for name,pulses,end in protocols:
        base=simulate(p,pulses,end=end,dt=DT,max_step=STEP)
        for mode in ('passive','pump'):
            r=run_split(p,pulses,end,a,mode)
            assert np.array_equal(base['t'],r['t'])
            err=float(np.max(np.abs(base['y'][0]-r['y'][0])))
            f=features(base); g=features(r)
            row=dict(protocol=name,mode=mode,max_voltage_difference_mV=err,max_gate_difference=float(np.max(np.abs(base['y'][1:]-r['y'][1:]))),baseline_APs=f['spikes'],split_APs=g['spikes'],baseline_peak_mV=f['max_mV'],split_peak_mV=g['max_mV'],baseline_threshold_mV=f.get('threshold_mV'),split_threshold_mV=g.get('threshold_mV'))
            rows.append(row);print(name,mode,'| max dV:',f'{err:.3e}','mV | APs:',f['spikes'],g['spikes'],flush=True)
            if mode=='pump' and name=='single_AP':single=(base,r)
            if mode=='pump' and name=='train':train=(base,r)
    passed=all(x['max_voltage_difference_mV']<1e-3 and x['baseline_APs']==x['split_APs'] for x in rows) and np.max(np.abs(species(r1)))<1e-10 and max(errors.values())<1e-10
    cycles=a['pump_current_density']*p.area*1e-6/F*NA
    result=dict(profile=asdict(p),model_sha256=hashlib.sha256(Path(model.__file__).read_bytes()).hexdigest(),derived=a,resting_currents_uA_cm2=dict(zip(NAMES,r1.tolist())),rest_net_species_passive_uA_cm2=species(r0).tolist(),rest_net_species_pump_uA_cm2=species(r1).tolist(),pump_total_pA=a['pump_current_density']*p.area*1e6,pump_cycles_per_second_whole_compartment=cycles,Faraday_C_per_mol=F,Avogadro_per_mol=NA,algebraic_error_uA_cm2=errors,checks=rows,passed=bool(passed),protocol=dict(dt_ms=DT,max_step_ms=STEP,rtol=RTOL,atol=ATOL,method='DOP853',protocols=protocols,voltage_acceptance_mV=1e-3,algebraic_and_balance_acceptance_uA_cm2=1e-10,voltage_grid_mV=[-100,60,0.1],spike_detection='model.features: positive local maxima'),references=['Pospischil et al. 2008 doi:10.1007/s00422-008-0263-8','Gulledge et al. 2013 doi:10.1523/JNEUROSCI.0220-13.2013','SI constants https://physics.nist.gov/cuu/Constants/'],limitations='Derived nonunique effective Na/K decomposition assuming no other leak ions, fixed ENa/EK and constant net pump current; exact electrical equivalence, not independent experimental fit. Species balance only at rest. No ATP, ion concentration or pump kinetics; no realistic pump blockade or activity-dependent pump AHP.')
    (OUT/'resting_conductances_results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    with (OUT/'resting_conductances.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    base,r=single; t=r['t']; sp=species(r['i']);
    fig,ax=plt.subplots(3,2,figsize=(13,10),layout='constrained')
    ax[0,0].plot(v,p.gl*(v-p.el),label='Original leak');ax[0,0].plot(v,a['pump_gNa']*(v-p.ena)+a['pump_gK']*(v-p.ek)+a['pump_current_density'],'--',label='Split leak + pump');ax[0,0].axhline(0,lw=.7);ax[0,0].set(title='A | Exact electrical equivalence',xlabel='Voltage (mV)',ylabel='Current density (µA/cm²)');ax[0,0].legend()
    names=['Na channels total','Na pump','K channels total','K pump']; vals=[r1[0]+r1[3],3*r1[5],r1[1]+r1[2]+r1[4],-2*r1[5]]
    ax[0,1].bar(names,vals);ax[0,1].axhline(0,lw=.7);ax[0,1].tick_params(axis='x',rotation=15);ax[0,1].set(title='B | Species balance at rest',ylabel='Current density (µA/cm²)')
    ax[1,0].plot(t,base['y'][0],label='Original');ax[1,0].plot(t,r['y'][0],'--',label='Split + pump');ax[1,0].set(xlim=(8,30),title='C | Single AP overlay',xlabel='Time (ms)',ylabel='Voltage (mV)');ax[1,0].legend()
    for k in (0,1,2,3,4,5): ax[1,1].plot(t,r['i'][k],label=NAMES[k]);
    ax[1,1].set(xlim=(10,22),title='D | Ionic currents during AP',xlabel='Time (ms)',ylabel='Current density (µA/cm²)');ax[1,1].legend(fontsize=8,ncol=2)
    for k in (3,4,5): ax[2,0].plot(t,r['i'][k],label=NAMES[k]);ax[2,0].set(xlim=(0,40),title='E | Resting paths and pump (zoom)',xlabel='Time (ms)',ylabel='Current density (µA/cm²)');ax[2,0].legend()
    b,q=train;ax[2,1].plot(q['t'],b['y'][0]-q['y'][0]);ax[2,1].set(title='F | Voltage difference, sustained 100 pA',xlabel='Time (ms)',ylabel='Original − split (mV)')
    for z in ax.flat:z.grid(alpha=.2)
    fig.suptitle('Step 4 | Resting Na/K pathways and constant pump — no change to baseline voltage equation');fig.savefig(OUT/'resting_conductances.png',dpi=160);plt.close(fig)
    print('Whole-compartment net pump current (pA):',result['pump_total_pA']);print('All checks passed:',passed)
if __name__=='__main__': main()
