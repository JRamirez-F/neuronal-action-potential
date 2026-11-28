"""Step 6. Export synchronized scientific state, not a browser solver.
Copy beside frozen model.py and resting_conductances.py. Run python animation_interface.py.
"""
import hashlib, json, gzip, sys
from dataclasses import asdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import model
from resting_conductances import derive, split, species

OUT=Path(__file__).resolve().parent/'animation_data'
HASH='d571dac229247148a06f53e279a8a51d5f72e75463bb862b65307ed22d426d43'
F=96485.33212; NA=6.02214076e23
CHANNELS=('nav','kd','m','na_leak','k_leak','pump_net')
# Units are explicit in each column name, with separate metadata for dimensionless gates.
PROTOCOLS={
 'rest': ((), 30., .01, .05, 0),
 'subthreshold': (((10,15,200),),80.,.01,.05,0),
 'single_ap': (((10,15,500),),500.,.005,.05,1),
 'paired_pulse': (((2,3,2000),(5.77,6.77,2000)),80.,.005,.05,2),
 'train': (((10,1010,100),),1510.,.025,.25,25),
}
P=model.EDU; COEFF=derive(P); FACTOR=P.area*1e-9/F*NA # uA/cm2 -> ions/ms for whole effective compartment
TOL={'current_identity_uA_cm2':1e-10,'probability':1e-12,'rest_balance_uA_cm2':1e-10,'dv_mV_ms':1e-9,
     'interpolated_voltage_mV':.15,'interpolated_gate':.003,'interpolated_current_uA_cm2':2.0}

def normalized_hash(path):
    return hashlib.sha256(Path(path).read_bytes().replace(b'\r\n',b'\n')).hexdigest()

def stimulus(t,pulses):
    t=np.asarray(t); return sum((c*((t>=a)&(t<b)) for a,b,c in pulses),np.zeros_like(t,dtype=float))

def columns(t,y,pulses):
    t=np.asarray(t); v,m,h,n,z=y
    i=split(y,P,COEFF,'pump'); _,g=model.currents(y,P)
    inj=stimulus(t,pulses); po=m**3*h
    out={'time_ms':t,'voltage_mV':v,'stimulus_pA':inj,'dv_mV_ms':(inj*1e-6/P.area-i.sum(axis=0))/P.cm,
         'gate_m':m,'gate_h':h,'gate_n':n,'gate_p':z,
         'nav_open':po,'nav_closed_available':h-po,'nav_inactivated':1-h,
         'kd_open':n**4,'m_open':z,
         'g_nav_mS_cm2':g[0],'g_kd_mS_cm2':g[1],'g_m_mS_cm2':g[2],
         'g_na_leak_mS_cm2':np.ones_like(v)*COEFF['pump_gNa'],'g_k_leak_mS_cm2':np.ones_like(v)*COEFF['pump_gK']}
    for k,c in enumerate(CHANNELS):out['i_'+c+'_uA_cm2']=i[k]
    # Outward positive particle flux for monovalent cations, not current density.
    for k,c in enumerate(CHANNELS[:-1]):out['flux_'+c+'_ions_ms']=i[k]*FACTOR
    out.update(pump_cycles_ms=i[5]*FACTOR,flux_pump_na_ions_ms=3*i[5]*FACTOR,flux_pump_k_ions_ms=-2*i[5]*FACTOR,
               flux_total_na_ions_ms=species(i)[0]*FACTOR,flux_total_k_ions_ms=species(i)[1]*FACTOR)
    return out

def state_at(r,t,pulses):
    # Interpolate the five state variables, NOT stimulus or nonlinear derived quantities.
    if not np.isfinite(t) or t<r['t'][0] or t>r['t'][-1]:raise ValueError('Time outside recording')
    y=np.array([np.interp(t,r['t'],s) for s in r['y']])
    return {k:float(v) for k,v in columns(t,y,pulses).items()}

def peaks(r,pulses):
    t=r['t']; v=r['y'][0]; dv=r['dv']; pk=np.flatnonzero((v[1:-1]>v[:-2])&(v[1:-1]>=v[2:])&(v[1:-1]>0))+1
    events=[]; prev=0
    for j in pk:
        crossings=np.flatnonzero((dv[prev:j-1]<10)&(dv[prev+1:j]>=10))+prev+1
        # Avoid labeling a discontinuous current onset as a voltage-derived threshold.
        crossings=[k for k in crossings if r['stim'][k]==r['stim'][k-1]]
        ev={'peak_time_ms':float(t[j]),'peak_mV':float(v[j]),'during_stimulus':bool(stimulus(t[j],pulses)!=0),'threshold_time_ms':None,'threshold_mV':None}
        if len(crossings):
            k=crossings[-1]; f=(10-dv[k-1])/(dv[k]-dv[k-1]);ev.update(threshold_time_ms=float(t[k-1]+f*(t[k]-t[k-1])),threshold_mV=float(v[k-1]+f*(v[k]-v[k-1])))
        events.append(ev);prev=j
    return events

def overview(t,v,bins=1200):
    # Bins retain minima/maxima, with their original timestamps; never average away spikes.
    edges=np.linspace(t[0],t[-1],min(bins,len(t)-1)+1); starts=np.searchsorted(t,edges);starts[-1]=len(t)
    out=[]
    for a,b in zip(starts[:-1],starts[1:]):
        if b<=a:continue
        lo=a+np.argmin(v[a:b]);hi=a+np.argmax(v[a:b]);out.append([float(t[lo]),float(v[lo]),float(t[hi]),float(v[hi])])
    return out

def dump(path,x,compressed=False):
    if compressed:
        with gzip.open(path,'wt',encoding='utf-8',compresslevel=4) as f:json.dump(x,f,separators=(',',':'),allow_nan=False)
    else:path.write_text(json.dumps(x,indent=2,allow_nan=False),encoding='utf-8')

def main():
    OUT.mkdir(exist_ok=True); actual=normalized_hash(model.__file__)
    if actual!=HASH:raise RuntimeError('Frozen model fingerprint mismatch; audit before using')
    checks=[]; results={}; traces={}
    def check(name,passed,**details):
        checks.append(dict(name=name,passed=bool(passed),**details)); print(('PASS' if passed else 'FAIL')+' | '+name+' | '+str(details),flush=True)
    check('Frozen model identity',actual==HASH,sha256=actual)
    config=dict(schema_version='0.2-step6.2',model_sha256=actual,profile=asdict(P),area_cm2=P.area,capacitance_pF=P.capacitance_pf,
        derived_leak_and_pump=COEFF,constants={'faraday_C_mol':F,'avogadro_per_mol':NA,'density_to_ions_ms':FACTOR},
        kinetic_coefficients={'gate_order':['m','h','n','p'],'alpha_m':[.32,13,4],'beta_m':[.28,40,5],'alpha_h':[.128,17,18],'beta_h':[4,40,5],'alpha_n':[.032,15,5],'beta_n':[.5,10,40],'M':[35,10,20,3.3],'Q10_fast':3,'Q10_M':2.3,'reference_temperature_C':36,'powers':[3,1,4,1],'vtrap_taylor_cutoff':1e-6},
        playback_proposal={'base_slowdown':1000,'individual_spike_speed_multipliers':[.25,.5,1,2,4],'overview_slowdowns':[1,10,100],'display_refresh_Hz_target':60},
        status='read-only generated snapshot; runtime configuration migration and browser integration deferred',references=['Pospischil et al. 2008 doi:10.1007/s00422-008-0263-8','ModelDB 123623 HH_traub.mod and IM_cortex.mod','Step 4 registry: derived leak and pump','SI constants; Step 5 registry'])
    dump(OUT/'model_snapshot.json',config)
    for name,(pulses,end,dt,step,expected) in PROTOCOLS.items():
        r=model.simulate(P,pulses,end=end,dt=dt,max_step=step); t=r['t']; y=r['y']; c=columns(t,y,pulses); events=peaks(r,pulses)
        i=split(y,P,COEFF,'pump'); orig=r['i'].sum(axis=0); err=float(np.max(np.abs(i.sum(axis=0)-orig)))
        fsum=float(np.max(np.abs(c['nav_open']+c['nav_closed_available']+c['nav_inactivated']-1)))
        probs=np.array([c[k] for k in ('nav_open','nav_closed_available','nav_inactivated','kd_open','m_open')]); dv=float(np.max(np.abs(c['dv_mV_ms']-r['dv'])))
        balance=float(np.max(np.abs(species(i)[:,0])))
        stoich=float(np.max(np.abs(c['flux_pump_na_ions_ms']+c['flux_pump_k_ions_ms']-c['pump_cycles_ms'])))
        edge_ok=np.array_equal(c['stimulus_pA'][t<end],r['stim'][t<end]) and all(state_at(r,a,pulses)['stimulus_pA']==sum(j for s,e,j in pulses if s<=a<e) and state_at(r,b,pulses)['stimulus_pA']==sum(j for s,e,j in pulses if s<=b<e) for a,b,_ in pulses)
        flux_ok=all(np.array_equal(np.sign(c['flux_'+k+'_ions_ms']),np.sign(c['i_'+k+'_uA_cm2'])) for k in CHANNELS[:-1])
        ov=overview(t,y[0]); ovmax=max(z[3] for z in ov); ovmin=min(z[1] for z in ov)
        valid=all(np.isfinite(v).all() and v.shape==t.shape for v in c.values()) and np.all(np.diff(t)>0)
        check(name+': synchronized finite columns',valid,samples=len(t),columns=len(c))
        check(name+': current and dV/dt identity',err<TOL['current_identity_uA_cm2'] and dv<TOL['dv_mV_ms'],current_error=err,dv_error=dv)
        check(name+': probabilities',fsum<TOL['probability'] and probs.min()>=-TOL['probability'] and probs.max()<=1+TOL['probability'],sum_error=fsum)
        check(name+': pump, resting species and signed flux',balance<TOL['rest_balance_uA_cm2'] and stoich<1e-8 and flux_ok,rest_balance=balance,pump_roundoff_ions_ms=stoich)
        check(name+': events and overview',len(events)==expected and ovmax==float(y[0].max()) and ovmin==float(y[0].min()) and edge_ok,APs=len(events),during_stimulus=sum(e['during_stimulus'] for e in events),overview_bins=len(ov))
        # Dense arrays are compressed for transfer; overview and events in separate small JSON.
        meta=dict(schema_version=config['schema_version'],protocol=name,model_sha256=actual,pulses=[dict(start_ms=a,end_ms=b,current_pA=k) for a,b,k in pulses],end_ms=end,sample_max_ms=dt,max_solver_step_ms=step,method='DOP853',rtol=1e-9,atol=1e-11,columns=list(c),sample_count=len(t),sign_convention='outward positive ionic currents and monovalent cation flux; injected current positive inward/depolarizing',stimulus_interval='start inclusive, end exclusive',event_rule='positive local voltage maxima; threshold last continuous upward dV/dt crossing of 10 mV/ms since previous peak; null if absent; protocol-specific',overview_columns=['min_time_ms','min_mV','max_time_ms','max_mV'])
        dump(OUT/(name+'.json.gz'),dict(metadata=meta,columns={k:v.tolist() for k,v in c.items()}),True)
        dump(OUT/(name+'_overview.json'),dict(metadata=meta,events=events,overview=ov))
        results[name]=dict(samples=len(t),AP_count=len(events),APs_during_stimulus=sum(e['during_stimulus'] for e in events),peak_mV=float(y[0].max()),min_mV=float(y[0].min()),current_error=err,compressed_bytes=(OUT/(name+'.json.gz')).stat().st_size)
        if name in ('single_ap','train'):traces[name]=(r,c,events)
    # Midpoint interpolation against a twice-finer independent numerical recording, single AP.
    r,c,events=traces['single_ap']; fine=model.simulate(P,PROTOCOLS['single_ap'][0],end=30,dt=.0025,max_step=.025)
    t=fine['t']; mask=(t>=10)&(t<=25); t=t[mask]; yy=fine['y'][:,mask]; interp=np.array([np.interp(t,r['t'],s) for s in r['y']]); exact=columns(t,yy,PROTOCOLS['single_ap'][0]); approx=columns(t,interp,PROTOCOLS['single_ap'][0]);
    ve=float(np.max(np.abs(yy[0]-interp[0]))); ge=float(np.max(np.abs(yy[1:]-interp[1:]))); ie=float(max(np.max(np.abs(exact['i_'+k+'_uA_cm2']-approx['i_'+k+'_uA_cm2'])) for k in CHANNELS))
    check('Single AP interpolation against finer recording',ve<TOL['interpolated_voltage_mV'] and ge<TOL['interpolated_gate'] and ie<TOL['interpolated_current_uA_cm2'],max_voltage_mV=ve,max_gate=ge,max_current_uA_cm2=ie)
    # Verify compressed serialization round-trip and seeking order independence.
    with gzip.open(OUT/'single_ap.json.gz','rt',encoding='utf-8') as f: back=json.load(f)['columns']
    check('Serialized single AP exact round-trip',all(np.array_equal(np.asarray(back[k]),v) for k,v in c.items()))
    a=state_at(r,14.123,PROTOCOLS['single_ap'][0]);state_at(r,100,PROTOCOLS['single_ap'][0]); b=state_at(r,14.123,PROTOCOLS['single_ap'][0]);check('Seek backward is deterministic',a==b)
    result=dict(schema_version=config['schema_version'],model_sha256=actual,script_sha256=normalized_hash(__file__),resting_conductances_sha256=normalized_hash(sys.modules['resting_conductances'].__file__),checks=checks,protocols=results,tolerances=TOL,all_checks_passed=all(q['passed'] for q in checks),limitations='Export/seek verification only; no live browser solver, particle trajectories, experimental validation, dynamic concentrations or ATP kinetics. Interpolation checked for single AP only. Event detection limited to these protocols. Snapshot is not runtime config.')
    dump(OUT/'animation_interface_results.json',result)
    # Visual diagnostic: same time axes within groups; overview does not connect min/max into false trace.
    fig,ax=plt.subplots(3,2,figsize=(13,10),layout='constrained'); ts=r['t']; zoom=(ts>=9)&(ts<=23)
    for a in (ax[0,0],ax[1,0],ax[2,0]):a.axvline(events[0]['threshold_time_ms'],ls=':',lw=1);a.axvline(events[0]['peak_time_ms'],ls=':',lw=1);a.grid(alpha=.2)
    ax[0,0].plot(ts[zoom],c['voltage_mV'][zoom]);ax[0,0].axhline(-55,ls='--',lw=.8);ax[0,0].set(title='A | Reference AP / shared cursor events',ylabel='mV');stim_ax=ax[0,0].twinx();stim_ax.step(ts[zoom],c['stimulus_pA'][zoom],where='post',color='gray',alpha=.5);stim_ax.set_ylabel('Stimulus (pA)')
    for k in ('nav_open','nav_closed_available','nav_inactivated','kd_open','m_open'):ax[1,0].plot(ts[zoom],c[k][zoom],label=k)
    ax[1,0].set(title='C | Channel-state fractions',ylabel='Probability');ax[1,0].legend(fontsize=8,ncol=2)
    for k,color in [('nav','#1689BC'),('kd','#9256BF'),('m','#9256BF')]:ax[2,0].plot(ts[zoom],c['i_'+k+'_uA_cm2'][zoom],label=k,color=color,ls='--' if k=='m' else '-')
    ax[2,0].set(title='E | Ionic currents (outward positive)',ylabel='µA/cm²',xlabel='Biological time (ms)');ax[2,0].legend()
    tr,tc,te=traces['train'];tt=tr['t'];ax[0,1].plot(tt,tc['voltage_mV'],lw=.65);ax[0,1].scatter([e['peak_time_ms'] for e in te],[e['peak_mV'] for e in te],s=8);ax[0,1].set(title='B | Full recording and peak navigation',ylabel='mV')
    for k,color in [('na_leak','#1689BC'),('k_leak','#9256BF'),('pump_na','#1689BC'),('pump_k','#9256BF')]:ax[1,1].plot(ts[zoom],c['flux_'+k+'_ions_ms'][zoom],label=k,color=color,ls='--' if k.startswith('pump') else '-')
    ax[1,1].set(title='D | Basal transport and leak (whole compartment)',ylabel='ions/ms',xlabel='Biological time (ms)');ax[1,1].legend(fontsize=8,ncol=2)
    ax[2,1].plot(tt,tc['g_m_mS_cm2']);ax[2,1].set(title='F | Slow M conductance during train',ylabel='mS/cm²',xlabel='Biological time (ms)')
    for a in ax.flat:a.grid(alpha=.2)
    fig.suptitle('Step 6 | Synchronized export from frozen EDU model');fig.savefig(OUT/'animation_interface.png',dpi=150);plt.close(fig)
    print('All checks passed:',result['all_checks_passed']);print('Output:',OUT)
    if not result['all_checks_passed']:sys.exit(1)
if __name__=='__main__':main()
