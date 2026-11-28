"""Model 0.2 step 1: use unchanged model.py from Model 0.1."""
from pathlib import Path
import csv, json, hashlib
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt
from model import EDU, rest, rhs, simulate
import model
OUT=Path(__file__).resolve().parent
DURATIONS=[.25,.5,1,2,3,5,10,20,50,100,200,500]
POST=60.; TOL=.25; STEP=2.; RTOL=1e-9; ATOL=1e-11
INITIAL=rest(EDU)
def spike(t,y,*args): return y[0]
spike.direction=1; spike.terminal=True
def fires(current,duration,step=STEP,post=POST):
    y=INITIAL.copy()
    for length,amp in [(duration,current),(post,0.)]:
        sol=solve_ivp(rhs,(0.,length),y,args=(EDU,amp),method='DOP853',rtol=RTOL,atol=ATOL,max_step=step,events=spike)
        if not sol.success: raise RuntimeError(sol.message)
        if len(sol.t_events[0]): return True
        y=sol.y[:,-1]
    return False
def threshold(duration,step=STEP,post=POST):
    lo,hi=0.,500.
    while not fires(hi,duration,step,post):
        hi*=2
        if hi>64000: raise RuntimeError('No threshold bracket')
    while hi-lo>TOL:
        mid=(lo+hi)/2
        if fires(mid,duration,step,post): hi=mid
        else: lo=mid
    return lo,hi
def main():
    rows=[]
    for d in DURATIONS:
        lo,hi=threshold(d)
        rows.append(dict(duration_ms=d,no_spike_pA=lo,spike_pA=hi,threshold_estimate_pA=(lo+hi)/2))
        print(f'{d:7g} ms | threshold {(lo+hi)/2:8.2f} pA | bracket [{lo:.3f}, {hi:.3f}]',flush=True)
    rheo=rows[-1]['threshold_estimate_pA']; target=2*rheo
    lo,hi=.01,500.
    assert not fires(target,lo) and fires(target,hi)
    while hi-lo>.001:
        mid=(lo+hi)/2
        if fires(target,mid): hi=mid
        else: lo=mid
    chron=(lo+hi)/2
    checks=[]
    for d in (1,5,500):
        fine=threshold(d,.5,120.)
        coarse=next(r for r in rows if r['duration_ms']==d)['threshold_estimate_pA']
        checks.append(dict(duration_ms=d,default_pA=coarse,refined_pA=sum(fine)/2,difference_pA=sum(fine)/2-coarse))
    result=dict(profile=EDU.name,model_sha256=hashlib.sha256(Path(model.__file__).read_bytes()).hexdigest(),protocol=dict(durations_ms=DURATIONS,post_ms=POST,current_tolerance_pA=TOL,max_step_ms=STEP,rtol=RTOL,atol=ATOL,method='DOP853',spike_detection='first upward 0 mV crossing during pulse or post-pulse window',initial_state='steady equilibrium',chronaxie_duration_tolerance_ms=.001,refined_max_step_ms=.5,refined_post_ms=120),rheobase_estimate_pA=rheo,rheobase_pulse_ms=500,chronaxie_estimate_ms=chron,chronaxie_bracket_ms=[lo,hi],refined_checks=checks,thresholds=rows,reference='Pospischil et al. 2008 doi:10.1007/s00422-008-0263-8; EDU calibration unchanged',limitations='Finite pulse estimate of rheobase; first-spike criterion, not sustained firing; bisection assumes a locally monotone firing boundary; not experimental validation.')
    (OUT/'strength_duration_results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    with (OUT/'strength_duration.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(f'Rheobase estimate (500 ms): {rheo:.2f} pA; chronaxie: {chron:.3f} ms',flush=True)
    print('Refined checks:',checks,flush=True)
    plt.style.use('dark_background')
    fig,ax=plt.subplots(1,2,figsize=(12,4.8),layout='constrained')
    d=[r['duration_ms'] for r in rows];i=[r['threshold_estimate_pA'] for r in rows]
    ax[0].loglog(d,i,'o-',label='Computed first-spike boundary')
    ax[0].axhline(rheo,ls='--',label=f'500 ms estimate: {rheo:.1f} pA')
    ax[0].axhline(target,ls=':');ax[0].axvline(chron,ls=':',label=f'Chronaxie: {chron:.2f} ms')
    ax[0].scatter([chron],[target],zorder=4)
    ax[0].set(xlabel='Pulse duration (ms)',ylabel='Threshold current (pA)',title='A | Strength-duration relationship');ax[0].legend(fontsize=8)
    for duration in (1,5):
        r=simulate(EDU,((10,10+duration,500),),end=35,dt=.01,max_step=.05)
        line,=ax[1].plot(r['t']-10,r['y'][0],label=f'500 pA / {duration} ms');ax[1].axvline(duration,color=line.get_color(),ls=':',alpha=.7)
    ax[1].axhline(-55,ls='--',label='Teaching threshold reference')
    ax[1].set(xlim=(-2,25),xlabel='Time from pulse onset (ms)',ylabel='Membrane voltage (mV)',title='B | Same intensity, different duration');ax[1].legend(fontsize=8)
    for a in ax:a.grid(alpha=.18,which='both')
    fig.suptitle('Model 0.2 / Step 1 | Unchanged Model 0.1 parameters')
    fig.savefig(OUT/'strength_duration.png',dpi=160);plt.close(fig)
if __name__=='__main__':main()
