"""Step 2 supplementary diagnostic. Place beside model.py and refractory_period.py.
No modifications to the ionic model. All displayed curves are solver output.
"""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from model import EDU, simulate, features
from refractory_period import PEAK, trial, FIRST_START, WIDTH, FIRST_CURRENT

OUT = Path(__file__).resolve().parent
DT=.005; STEP=.02
protocols=[('Single: 500 pA / 5 ms',[(2.,7.,500.)]),('Single: 2000 pA / 1 ms',[(2.,3.,2000.)]),('Paired: 2 ms after first peak',[(FIRST_START,FIRST_START+WIDTH,FIRST_CURRENT),(PEAK+2,PEAK+3,2000.)]),('Paired: 5 ms after first peak',[(FIRST_START,FIRST_START+WIDTH,FIRST_CURRENT),(PEAK+5,PEAK+6,2000.)])]
fig,ax=plt.subplots(2,2,figsize=(12,8),layout='constrained')
for a,(name,pulses) in zip(ax.flat,protocols):
    r=simulate(EDU,pulses=tuple(pulses),end=22,dt=DT,max_step=STEP)
    t=r['t']; v=r['y'][0]; dv=r['dv']; peaks=np.flatnonzero((v[1:-1]>v[:-2])&(v[1:-1]>=v[2:])&(v[1:-1]>0))+1
    a.plot(t,v,lw=1.9,label='Membrane voltage')
    a.axhline(-55,ls='--',alpha=.55,label='−55 mV reference')
    for s,e,c in pulses: a.axvspan(s,e,alpha=.13,label=f'{c:g} pA pulse' if s==pulses[0][0] else None)
    a.set(xlim=(0,16 if len(pulses)>1 else 12),ylim=(-85,55),title=name,xlabel='Time (ms)',ylabel='Voltage (mV)'); a.legend(fontsize=8,loc='center right'); a.grid(alpha=.18)
    print(name)
    for j,k in enumerate(peaks):
        prev=0 if j==0 else peaks[j-1]
        tr=prev+np.argmin(v[prev:k+1]); post=k+np.argmin(v[k:(peaks[j+1] if j+1<len(peaks) else len(v))]);
        cand=np.flatnonzero((dv[tr:k-1]<10)&(dv[tr+1:k]>=10))+tr+1
        th=float(v[cand[-1]]) if len(cand) else float('nan'); half=(v[k]+th)/2
        u=np.flatnonzero(v[tr:k+1]>=half); d=np.flatnonzero(v[k:post+1]<=half)
        def cross(q):return t[q-1]+(half-v[q-1])*(t[q]-t[q-1])/(v[q]-v[q-1])
        width=cross(k+d[0])-cross(tr+u[0]) if len(u) and len(d) and tr+u[0]>0 else float('nan')
        print(f'  AP {j+1}: peak {v[k]:.3f} mV at {t[k]:.3f} ms; halfwidth {width:.3f} ms; max upstroke {dv[tr:k+1].max():.1f} mV/ms')
    if len(pulses)>1:
        s,e,c=pulses[-1]; print(f'  V at second pulse offset: {np.interp(e,t,v):.3f} mV; delay from offset to second peak: {t[peaks[-1]]-e:.3f} ms')
fig.suptitle('Step 2 waveform audit | identical channel parameters, different stimulation protocols')
fig.savefig(OUT/'waveform_comparison.png',dpi=180);plt.close(fig)
