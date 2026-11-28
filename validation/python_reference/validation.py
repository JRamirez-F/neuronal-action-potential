"""Reproduce initial model comparison, diagnostic plot and CSV exports."""
from pathlib import Path
import csv, json
import numpy as np
import matplotlib.pyplot as plt
from model import RAT, EDU, FERRET, simulate, features, rest, rhs

OUT=Path(__file__).resolve().parent

def main():
    results=[]
    for p,amp in [(RAT,500),(RAT,700),(FERRET,2000),(EDU,200),(EDU,300),(EDU,400),(EDU,500),(EDU,700)]:
        r=simulate(p,((10,15,amp),),end=65)
        results.append(dict(profile=p.name,stim_pA=amp,duration_ms=5,**features(r)))
    conv=[]
    for dt in [.02,.01,.005]:
        r=simulate(EDU,((10,15,500),),end=65,dt=dt,max_step=2*dt)
        conv.append(dict(sample_ms=dt,max_solver_step_ms=2*dt,**features(r)))
    r=simulate(EDU,((10,15,500),),end=65)
    sub=simulate(EDU,((10,15,200),),end=65)
    reference=simulate(RAT,((10,15,700),),end=65)
    # Near-equilibrium input resistance from a small negative long pulse.
    passive=simulate(EDU,((10,510,-5),),end=510,dt=.1,max_step=.5)
    rin=(passive['y'][0,-1]-passive['y'][0,0])/(-5)*1000
    # Local linearized system: largest fast/subthreshold voltage mode not assumed to be single exponential.
    vm=rest(EDU); residual=float(np.max(np.abs(rhs(0,vm,EDU,0))))
    checks=dict(max_rest_derivative=residual, steady_Rin_MOhm=float(rin),capacitance_pF=EDU.capacitance_pf,passive_leak_tau_ms=EDU.cm/EDU.gl,
       sodium_fraction_error=float(np.max(np.abs(r['na_open']+r['na_closed']+r['na_inactivated']-1))),gate_min=float(r['y'][1:].min()),gate_max=float(r['y'][1:].max()))
    assert residual<1e-8 and checks['sodium_fraction_error']<1e-12 and checks['gate_min']>=0 and checks['gate_max']<=1
    data=dict(protocol='5 ms rectangular depolarizing current; threshold = first-spike rising dV/dt 10 mV/ms (last upward crossing before peak); width = half of threshold-to-peak amplitude',comparison=results,convergence=conv,checks=checks)
    (OUT/'results.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    headers=['time_ms','Vm_mV','stim_pA','dVdt_mV_per_ms','INa_uA_cm2','IKd_uA_cm2','IM_uA_cm2','Ileak_uA_cm2','gNa_mS_cm2','gKd_mS_cm2','gM_mS_cm2','gleak_mS_cm2','m','h','n','p','Na_open','Na_closed_available','Na_inactivated','Kdr_open']
    np.savetxt(OUT/'trace_500pA.csv',np.column_stack([r['t'],r['y'][0],r['stim'],r['dv'],r['i'].T,r['g'].T,r['y'][1:].T,r['na_open'],r['na_closed'],r['na_inactivated'],r['k_open']]),delimiter=',',header=','.join(headers),comments='')
    # Diagnostic multipanel figure, not the final student UI.
    plt.style.use('dark_background')
    fig,ax=plt.subplots(3,2,figsize=(13,9),sharex=True,layout='constrained')
    t=r['t']; v=r['y'][0]; f=features(r)
    ax[0,0].plot(t,v,label='Educational: 500 pA');ax[0,0].plot(sub['t'],sub['y'][0],label='Educational: 200 pA');ax[0,0].plot(reference['t'],reference['y'][0],label='Published parameters: 700 pA',alpha=.7,ls=':');ax[0,0].axhline(-55,ls='--',lw=.8,label='−55 mV reference');ax[0,0].scatter(f['threshold_time_ms'],f['threshold_mV'],s=22);ax[0,0].set_ylabel('V (mV)');ax[0,0].legend(fontsize=8,loc='upper right')
    for j,label in enumerate(['Na','Kd','M','leak']): ax[0,1].plot(t,r['i'][j],label=label)
    ax[0,1].set_ylabel('Current density (µA/cm²)');ax[0,1].legend(fontsize=8)
    for j,label in enumerate(['Na','Kd','M','leak']): ax[1,0].plot(t,r['g'][j],label=label)
    ax[1,0].set_ylabel('Conductance density (mS/cm²)');ax[1,0].legend(fontsize=8)
    for j,label in enumerate(['m','h','n','p']): ax[1,1].plot(t,r['y'][j+1],label=label)
    ax[1,1].set_ylabel('Gating variable');ax[1,1].legend(fontsize=8)
    ax[2,0].stackplot(t,r['na_closed'],r['na_open'],r['na_inactivated'],labels=['Available closed','Open','Inactivated'],alpha=.8);ax[2,0].set_ylabel('Na channel fraction (HH)');ax[2,0].legend(fontsize=8,loc='center right')
    ax[2,1].plot(t,r['k_open'],label='Delayed rectifier K open');ax[2,1].plot(t,r['y'][4],label='M open');ax[2,1].set_ylabel('Open fraction');ax[2,1].legend(fontsize=8)
    for a in ax.flat:
        a.set_xlim(8,30);a.axvspan(10,15,alpha=.08,color='white');a.axvline(f['threshold_time_ms'],ls=':',lw=.7,color='white',alpha=.65);a.grid(alpha=.15)
    for a in ax[-1]: a.set_xlabel('Biological time (ms)')
    fig.suptitle('Action Potential Simulator | Model 0.1 — preliminary numerical diagnostics',fontsize=15)
    fig.savefig(OUT/'diagnostics.png',dpi=160);plt.close(fig)
    print(json.dumps(data,indent=2))
if __name__=='__main__': main()
