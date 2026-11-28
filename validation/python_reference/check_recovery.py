"""Additional Model 0.1 diagnostic: no change to model parameters.
Place beside model.py, then run python check_recovery.py.
"""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from model import EDU, simulate, features

out = Path(__file__).resolve().parent
r = simulate(EDU, ((10,15,500),), end=500, dt=.02, max_step=.04)
t, v = r['t'], r['y'][0]
f = features(r)
print('500 pA, 5 ms:', f)
for tm in (30, 65, 100, 200, 300, 500):
    print(f'V at {tm:3d} ms = {np.interp(tm,t,v):.3f} mV')
for amplitude, duration in [(0,5),(200,5),(300,5),(700,5),(500,1)]:
    rr=simulate(EDU,((10,10+duration,amplitude),),end=65)
    ff=features(rr)
    print(f'{amplitude:3d} pA / {duration} ms: {ff["spikes"]} AP(s); peak {ff["max_mV"]:.2f} mV; threshold {ff.get("threshold_mV",float("nan")):.2f} mV')
plt.style.use('dark_background')
fig,ax=plt.subplots(2,2,figsize=(12,7),layout='constrained')
for a in (ax[0,0],ax[0,1],ax[1,0]):
    a.plot(t,v,color='#50dcc8',lw=2,label='Membrane voltage')
    a.axhline(v[0],color='white',ls=':',alpha=.65,label='Rest')
    a.set_ylabel('V (mV)')
ax[0,0].set(xlim=(8,25),title='A · AP and early afterhyperpolarization')
ax[0,0].axvspan(10,15,color='white',alpha=.08,label='500 pA pulse')
ax[0,1].set(xlim=(9,14.5),ylim=(-75,-35),title='B · Prethreshold shoulder (voltage zoom)')
ax[0,1].axhline(-55,color='#eeb764',ls='--',label='−55 mV reference')
ax[0,1].scatter(f['threshold_time_ms'],f['threshold_mV'],color='#eeb764',s=35,zorder=3,label='Measured threshold')
ax[1,0].set(xlim=(17,500),ylim=(-77,-70),title='C · Slow return to resting potential')
for tm in (30,100,300,500):
    ax[1,0].scatter(tm,np.interp(tm,t,v),s=16,color='#50dcc8')
ax[1,1].plot(t,r['i'][2],color='#bc90ef',lw=2,label='M-type K⁺ current')
ax[1,1].axhline(r['i'][2,0],ls=':',color='white',alpha=.65,label='Resting M current')
ax[1,1].set(xlim=(17,500),title='D · Persistent outward M current',ylabel='Current density (µA/cm²)')
for a in ax.flat:
    a.set_xlabel('Biological time (ms)'); a.grid(alpha=.15); a.legend(fontsize=8)
fig.suptitle('Model 0.1 | 500 pA, 5 ms pulse · unmodified kinetics')
fig.savefig(out/'recovery_diagnostic.png',dpi=160)
plt.close(fig)
