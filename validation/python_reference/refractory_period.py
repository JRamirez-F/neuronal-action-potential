"""Model 0.2 / Step 2. Place beside unchanged Model 0.1 model.py.
Paired-pulse recovery of excitability, not an imposed refractory timer.
"""
from pathlib import Path
import csv, json, hashlib
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
from model import EDU, rest, rhs, currents
import model
OUT=Path(__file__).resolve().parent
P=EDU
FIRST_START=2.; WIDTH=1.; FIRST_CURRENT=2000.
DELAYS=[.25,.5,.75,1.,1.25,1.5,2.,2.5,3.,4.,5.,7.5,10.,20.,50.,100.,200.,500.]
SCAN=[0.,500.,1000.,1500.,2000.,3000.,4000.]
POST=60.; DT=.02; MAX_STEP=2.; RTOL=1e-9; ATOL=1e-11; TOL=1.
TROUGH=-40.; CROSS=0.; EDU_MAX=2000.

def upward_zero(t,y,*args):return y[0]
upward_zero.direction=1
upward_zero.terminal=True

def solve(y,a,b,amp,step=MAX_STEP,events=None):
    sol=solve_ivp(rhs,(a,b),y,args=(P,amp),method='DOP853',rtol=RTOL,atol=ATOL,max_step=step,dense_output=True,events=events)
    if not sol.success: raise RuntimeError(sol.message)
    return sol

def sample(sol,a,b,dt=DT):
    t=np.linspace(a,b,int(np.ceil((b-a)/dt))+1);return t,sol.sol(t)

Y0=rest(P)
first=solve(Y0,FIRST_START,FIRST_START+WIDTH,FIRST_CURRENT)
rec=solve(first.y[:,-1],FIRST_START+WIDTH,510.,0.)
t0,y0=sample(rec,3.,12.,.001)
PEAK=float(t0[np.argmax(y0[0])])

def trial(delay,amp,step=MAX_STEP,dt=DT,post=POST,baseline=False,return_trace=False):
    start=0. if baseline else PEAK+delay
    initial=Y0 if baseline else rec.sol(start)
    s1=solve(initial,start,start+WIDTH,amp,step)
    t1,y1=sample(s1,start,start+WIDTH,dt)
    event=upward_zero if not return_trace and min(initial[0],np.min(y1[0]))<=TROUGH else None
    s2=solve(s1.y[:,-1],start+WIDTH,start+WIDTH+post,0.,step,events=event)
    t2,y2=sample(s2,start+WIDTH,float(s2.t[-1]),dt)
    if event is not None and len(s2.t_events[0]): y2[0,-1]=0.0
    t=np.r_[t1[:-1],t2];y=np.c_[y1[:,:-1],y2];v=y[0];i,g=currents(y,P)
    # Distinct upward zero crossing, after a trough below -40 mV and with
    # inward Na current greater than applied current density at crossing.
    prev_min=float(initial[0]) if baseline else float(np.min(rec.sol(np.linspace(PEAK,start,max(2,int(np.ceil(delay/dt))+1)))[0]))
    crossings=np.flatnonzero((v[:-1]<CROSS)&(v[1:]>=CROSS))+1
    detected=False; crossing=None
    for j in crossings:
        inj=amp*1e-6/P.area if t[j]<start+WIDTH else 0.
        if min(prev_min,float(np.min(v[:j])))<=TROUGH and -i[0,j]>inj:
            detected=True;crossing=float(t[j]);break
    if return_trace:return dict(t=t,y=y,i=i,g=g,detected=detected,crossing=crossing,start=start)
    return detected

def boundary(delay,baseline=False,step=MAX_STEP,dt=DT,post=POST):
    kw=dict(baseline=baseline,step=step,dt=dt,post=post)
    last=SCAN[0]
    if trial(delay,last,**kw):return 0.,0.
    for hi in SCAN[1:]:
        if trial(delay,hi,**kw):
            lo=last
            while hi-lo>TOL:
                mid=(lo+hi)/2
                if trial(delay,mid,**kw):hi=mid
                else:lo=mid
            return lo,hi
        last=hi
    return None,None

def main():
    lo,hi=boundary(0,baseline=True);base=(lo+hi)/2
    print(f'First AP peak: {PEAK:.3f} ms; resting 1 ms threshold: {base:.2f} pA',flush=True)
    rows=[]
    for d in DELAYS:
        a,b=boundary(d);mid=None if a is None else (a+b)/2
        y=rec.sol(PEAK+d);_,g=currents(y,P)
        row=dict(delay_from_first_peak_ms=d,lower_pA=a,upper_pA=b,threshold_pA=mid,threshold_ratio=None if mid is None else mid/base,second_AP_2000pA=bool(trial(d,EDU_MAX)),pretest_V_mV=float(y[0]),Na_availability=float(y[2]),gKd_mS_cm2=float(g[1]),gM_mS_cm2=float(g[2]))
        rows.append(row)
        print(f'{d:7g} ms | '+('not detected in scan' if mid is None else f'{mid:8.2f} pA ({mid/base:.3f}x)')+f' | 2000 pA: {row["second_AP_2000pA"]} | h={y[2]:.3f}',flush=True)
    checks=[]
    for d in [2.,5.,50.]:
        a,b=boundary(d,step=.5,dt=.01,post=120.)
        ref=next(r['threshold_pA'] for r in rows if r['delay_from_first_peak_ms']==d)
        fine=None if a is None else (a+b)/2
        checks.append(dict(delay_ms=d,default_pA=ref,refined_pA=fine,difference_pA=None if ref is None or fine is None else fine-ref))
    print('Refined checks:',checks,flush=True)
    result=dict(profile=P.name,model_sha256=hashlib.sha256(Path(model.__file__).read_bytes()).hexdigest(),first_peak_ms=PEAK,resting_threshold_pA=base,resting_threshold_bracket_pA=[lo,hi],protocol=dict(first_start_ms=FIRST_START,pulse_width_ms=WIDTH,first_current_pA=FIRST_CURRENT,delay_reference='first AP peak, conditioning pulse alone',delays_ms=DELAYS,scan_pA=SCAN,educational_test_pA=EDU_MAX,post_ms=POST,sample_ms=DT,max_step_ms=MAX_STEP,method='DOP853',rtol=RTOL,atol=ATOL,bracket_tolerance_pA=TOL,trough_mV=TROUGH,cross_mV=CROSS,criterion='distinct upward 0 mV crossing after trough <= -40 mV since first peak; inward Na current exceeds applied current density at crossing',refined_max_step_ms=.5,refined_sample_ms=.01,refined_post_ms=120.),rows=rows,refined_checks=checks,references=['Pospischil et al. 2008 doi:10.1007/s00422-008-0263-8; unchanged EDU profile','https://pmc.ncbi.nlm.nih.gov/articles/PMC3156869/'],limitations='Finite scan and operational spike criterion; absence of detected AP does not establish absolute refractory duration; bisection assumes local monotonicity; scan may miss narrow response windows; not experimental validation.')
    (OUT/'refractory_results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    with (OUT/'refractory_period.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    plt.style.use('dark_background');fig,ax=plt.subplots(2,2,figsize=(12,8),layout='constrained')
    for d in [.5,2.,5.,20.]:
        r=trial(d,EDU_MAX,return_trace=True);tpre=np.linspace(3,r['start'],max(2,int((r['start']-3)/DT)+1));tfirst,yfirst=sample(first,2,3)
        t=np.r_[tfirst[:-1],tpre[:-1],r['t']];v=np.r_[yfirst[0,:-1],rec.sol(tpre)[0,:-1],r['y'][0]]
        line,=ax[0,0].plot(t-PEAK,v,label=f'{d:g} ms: '+('2nd AP' if r['detected'] else 'no 2nd AP'))
        ax[0,0].axvspan(d,d+WIDTH,color=line.get_color(),alpha=.10)
    ax[0,0].axvline(0,ls=':',color='white',alpha=.5);ax[0,0].set(xlim=(-2,28),xlabel='Time from first AP peak (ms)',ylabel='Voltage (mV)',title='A | Paired 2,000 pA / 1 ms pulses');ax[0,0].legend(fontsize=8)
    xx=np.array(DELAYS); yy=np.array([np.nan if r['threshold_pA'] is None else r['threshold_pA'] for r in rows]);ax[0,1].semilogx(xx,yy,'o-',label='Detected second-spike threshold');ax[0,1].scatter(xx[np.isnan(yy)],np.full(np.isnan(yy).sum(),4000),marker='x',label='No AP detected in scan');ax[0,1].axhline(base,ls='--',label='Resting threshold');ax[0,1].axhline(EDU_MAX,ls=':',label='Educational maximum');ax[0,1].set(xlabel='Delay from first peak (ms)',ylabel='Test current (pA)',title='B | Recovery of excitability');ax[0,1].legend(fontsize=8)
    tt=np.geomspace(.1,500,1200);ys=rec.sol(PEAK+tt);_,gs=currents(ys,P)
    ax[1,0].semilogx(tt,ys[2]*100,label='Na availability (h)');ax[1,0].semilogx(tt,(1-ys[2])*100,label='Na inactivated (1-h)');ax[1,0].set(xlabel='Delay from first peak (ms)',ylabel='Fraction (%)',title='C | Sodium recovery, conditioning AP alone');ax[1,0].legend(fontsize=8)
    ax[1,1].loglog(tt,np.maximum(gs[1],1e-12),label='Delayed rectifier K');ax[1,1].loglog(tt,gs[2],label='M-current K');ax[1,1].set(xlabel='Delay from first peak (ms)',ylabel='Conductance (mS/cm²)',title='D | Potassium conductance, conditioning AP alone');ax[1,1].legend(fontsize=8)
    for a in ax.flat:a.grid(alpha=.2,which='both')
    fig.suptitle('Model 0.2 / Step 2 | Paired-pulse recovery — unchanged Model 0.1');fig.savefig(OUT/'refractory_period.png',dpi=160);plt.close(fig)
if __name__=='__main__':main()
