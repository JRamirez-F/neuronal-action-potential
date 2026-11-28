"""Model 0.2 Step 3. Copy beside unchanged model.py; run this script."""
from pathlib import Path
from dataclasses import replace, asdict
import csv,json,hashlib
import numpy as np
import matplotlib.pyplot as plt
from model import EDU,RAT,simulate,features
import model
OUT=Path(__file__).resolve().parent
ON=10.; DUR=1000.; OFF=ON+DUR; END=OFF+500.
CURRENTS=(0,10,20,30,50,75,100,150,200,300,500,1000,2000)
DT=.05; STEP=.5

def run(c,p=EDU,dt=DT,step=STEP):
    return simulate(p,((ON,OFF,c),),end=END,dt=dt,max_step=step)

def metrics(r,c):
    t=r['t']; v=r['y'][0]; g=r['g']
    up=np.flatnonzero((v[:-1]<0)&(v[1:]>=0))+1
    pk=np.flatnonzero((v[1:-1]>v[:-2])&(v[1:-1]>=v[2:])&(v[1:-1]>0))+1
    chosen=[]
    for j,k in enumerate(up):
        q=pk[(pk>=k)&(pk<(up[j+1] if j+1<len(up) else len(v)))]
        if len(q): chosen.append(q[0])
    pk=np.array(chosen,dtype=int); pk=pk[(t[pk]>=ON)&(t[pk]<OFF)]
    ts=t[pk]-ON; isi=np.diff(ts)
    f1=float(1000/isi[0]) if len(isi) else None
    fL=float(1000/np.mean(isi[-3:])) if len(isi)>=3 else None
    post=t>=OFF; j=np.flatnonzero(post)[np.argmin(v[post])]
    return dict(current_pA=c,spikes=len(ts),mean_Hz=len(ts)*1000/DUR,late_window_Hz=np.count_nonzero(ts>=DUR/2)*2000/DUR,first_ISI_Hz=f1,last_three_ISI_Hz=fL,adaptation_percent=100*(1-fL/f1) if f1 is not None and fL is not None else None,first_latency_ms=float(ts[0]) if len(ts) else None,rest_mV=float(v[0]),post_pulse_min_mV=float(v[j]),post_pulse_ahp_mV=float(v[0]-v[j]),post_pulse_min_time_ms=float(t[j]-OFF),M_conductance_end_mS_cm2=float(np.interp(OFF,t,g[2])),spike_times_ms=ts.tolist())

def fmt(x): return 'n/a' if x is None else f'{x:.2f}'
def main():
    rows=[]; traces={}
    for c in CURRENTS:
        r=run(c); s=metrics(r,c); rows.append(s)
        if c in (10,20,50,100,300,500,2000): traces[c]=r
        print(f'{c:4d} pA | {s["spikes"]:3d} APs | mean {s["mean_Hz"]:6.1f} Hz | early {fmt(s["first_ISI_Hz"])} Hz | late {fmt(s["last_three_ISI_Hz"])} Hz | post-pulse min {s["post_pulse_min_mV"]:.2f} mV',flush=True)
    control=traces[100]; noM=run(100,replace(EDU,name='EDU diagnostic gM=0',gm=0.))
    comparisons=[metrics(control,100),metrics(noM,100)]
    checks=[]
    for c in (20,100,500):
        fine=metrics(run(c,dt=.025,step=.25),c); b=next(x for x in rows if x['current_pA']==c)
        checks.append(dict(current_pA=c,default_count=b['spikes'],refined_count=fine['spikes'],default_late_Hz=b['last_three_ISI_Hz'],refined_late_Hz=fine['last_three_ISI_Hz'],max_spike_time_difference_ms=float(np.max(np.abs(np.array(b['spike_times_ms'])-fine['spike_times_ms']))) if b['spikes']==fine['spikes'] and b['spikes'] else None))
    singles=[]
    for p,c in ((RAT,700),(EDU,700),(EDU,500)):
        r=simulate(p,((10,15,c),),end=500,dt=.02,max_step=.2)
        singles.append(dict(profile=p.name,current_pA=c,duration_ms=5,**features(r)))
    print('Single AP AHP:',[(x['profile'],x['current_pA'],x.get('trough_mV')) for x in singles],flush=True)
    print('M-current diagnostic (100 pA):',[(x['spikes'],x['adaptation_percent'],x['post_pulse_min_mV']) for x in comparisons],flush=True)
    print('Refined checks:',checks,flush=True)
    result=dict(profile=asdict(EDU),model_sha256=hashlib.sha256(Path(model.__file__).read_bytes()).hexdigest(),reference='Pospischil et al. 2008, doi:10.1007/s00422-008-0263-8; Fig. 2a; EDU VT=-66.5 mV unchanged',protocol=dict(start_ms=ON,pulse_ms=DUR,post_ms=END-OFF,currents_pA=CURRENTS,method='DOP853',rtol=1e-9,atol=1e-11,sample_ms=DT,max_step_ms=STEP,refined_sample_ms=.025,refined_max_step_ms=.25,spike_detection='positive local peak after a new upward 0 mV crossing; count peaks within pulse',early_frequency='1000/first ISI',late_frequency='1000/mean last 3 complete ISIs; >=4 APs',adaptation='100*(1-late/early)',late_window='spikes in last 500 ms / 0.5 s',ahp='minimum V in 500 ms after stimulus offset relative to own rest',single_AP_AHP_protocol='5 ms pulse at 10 ms; end 500 ms, dt .02 ms, max step .2 ms'),results=rows,refined_checks=checks,single_AP_AHP=singles,M_diagnostic=dict(current_pA=100,control=comparisons[0],gm_zero=comparisons[1],note='Separate diagnostic profile; re-equilibrated; changes rest and input resistance too'),limitations='Finite 1 s pulse; late rate not necessarily steady state. Counts exclude post-pulse spikes. No explicit calcium-dependent AHP. Numerical, not experimental validation.')
    (OUT/'repetitive_firing_results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    with (OUT/'repetitive_firing.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=[k for k in rows[0] if k!='spike_times_ms'],extrasaction='ignore'); w.writeheader();w.writerows(rows)
    plt.style.use('dark_background'); fig,ax=plt.subplots(3,2,figsize=(13,10),layout='constrained')
    for j,c in enumerate((20,100,300)):
        r=traces[c]; ax[0,0].plot(r['t']-ON,r['y'][0]+j*140,lw=.85,label=f'{c} pA (offset {j*140} mV)')
    ax[0,0].set(xlim=(-10,1000),xlabel='Time from onset (ms)',ylabel='Voltage + display offset (mV)',title='A | Repetitive firing');ax[0,0].legend(fontsize=8)
    for c in (50,100,300):
        ts=np.array(next(x for x in rows if x['current_pA']==c)['spike_times_ms']); ax[0,1].plot(ts[1:],1000/np.diff(ts),'o-',ms=2,label=f'{c} pA')
    ax[0,1].set(xlabel='Time of second spike in ISI (ms)',ylabel='Instantaneous rate (Hz)',title='B | Spike-frequency adaptation');ax[0,1].legend(fontsize=8)
    for key,label in [('mean_Hz','Mean rate'),('first_ISI_Hz','First ISI'),('last_three_ISI_Hz','Last 3 ISIs')]:
        ax[1,0].plot(CURRENTS,[np.nan if x[key] is None else x[key] for x in rows],'o-',ms=4,label=label)
    ax[1,0].set(xlabel='Current (pA)',ylabel='Rate (Hz)',title='C | Frequency-current relation',xscale='symlog',xlim=(0,2100));ax[1,0].legend(fontsize=8)
    for r,label in [(control,'Baseline EDU'),(noM,'Diagnostic gM = 0')]:
        s=metrics(r,100); ts=np.array(s['spike_times_ms']); ax[1,1].plot(ts[1:],1000/np.diff(ts),'o-',ms=2,label=label)
    ax[1,1].set(xlabel='Time from onset (ms)',ylabel='Instantaneous rate (Hz)',title='D | M-current removal at 100 pA');ax[1,1].legend(fontsize=8)
    for c in (20,50,100,300,500):
        r=traces[c];ax[2,0].plot(r['t']-OFF,r['y'][0],label=f'{c} pA');ax[2,1].plot(r['t']-ON,r['g'][2],label=f'{c} pA')
    ax[2,0].axhline(control['y'][0,0],ls='--',label='Rest');ax[2,0].set(xlim=(0,500),ylim=(-91,-68),xlabel='Time after stimulus offset (ms)',ylabel='Voltage (mV)',title='E | Post-stimulus recovery (zoom)');ax[2,0].legend(ncol=2,fontsize=8)
    ax[2,1].axvline(DUR,ls='--');ax[2,1].set(xlim=(0,1500),xlabel='Time from onset (ms)',ylabel='gM (mS/cm²)',title='F | Slow K conductance');ax[2,1].legend(ncol=2,fontsize=8)
    for a in ax.flat:a.grid(alpha=.15)
    fig.suptitle('Model 0.2 / Step 3 | Repetitive firing — unchanged EDU baseline');fig.savefig(OUT/'repetitive_firing.png',dpi=160);plt.close(fig)
if __name__=='__main__':main()
