"""Model 0.1: independent Python implementation of Pospischil et al. 2008.
Units: mV, ms, uF/cm2, mS/cm2, uA/cm2; total injected current in pA.
Reference: doi:10.1007/s00422-008-0263-8, Fig. 2a and equations 1–4.
Alternative profile: ModelDB 123623/sPY_template (ferret-based example).
No explicit pump, ionic concentration dynamics, or anatomical AIS in this version.
"""
from dataclasses import dataclass, replace
from math import exp, expm1, pi
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

@dataclass(frozen=True)
class Params:
    name: str = 'Rat RS, Fig. 2a'
    diameter: float = 61.4
    length: float = 61.4
    cm: float = 1.
    gl: float = .0205
    el: float = -70.3
    gna: float = 56.
    ena: float = 50.
    gkd: float = 6.
    ek: float = -90.
    gm: float = .075
    vt: float = -56.2
    tau_max: float = 608.
    temperature: float = 36.
    @property
    def area(self): return pi*self.diameter*self.length*1e-8
    @property
    def capacitance_pf(self): return self.cm*self.area*1e6

RAT = Params()
EDU = replace(RAT,name="Educational candidate (threshold calibration)",vt=-66.5)
FERRET = Params(name='ModelDB sPY template',diameter=96,length=96,gl=.1,el=-70,gna=50,gkd=5,ek=-100,gm=.07,vt=-55,tau_max=1000)

def vtrap(x,k):
    z=x/k
    return k*(1-z/2+z*z/12) if abs(z)<1e-6 else x/expm1(z)

def kinetics(v,p):
    u=v-p.vt
    a=(.32*vtrap(13-u,4), .128*exp((17-u)/18), .032*vtrap(15-u,5))
    b=(.28*vtrap(u-40,5), 4/(1+exp((40-u)/5)), .5*exp((10-u)/40))
    q=3**((p.temperature-36)/10)
    inf=[x/(x+y) for x,y in zip(a,b)]
    tau=[1/(q*(x+y)) for x,y in zip(a,b)]
    inf.append(1/(1+exp(-(v+35)/10)))
    tau.append(p.tau_max/(2.3**((p.temperature-36)/10)*(3.3*exp((v+35)/20)+exp(-(v+35)/20))))
    return np.array(inf),np.array(tau)

def currents(y,p):
    v,m,h,n,z=y
    g=np.array([p.gna*m**3*h,p.gkd*n**4,p.gm*z,np.ones_like(v)*p.gl])
    i=g*np.array([v-p.ena,v-p.ek,v-p.ek,v-p.el])
    return i,g

def rest(p):
    def equilibrium(v): return sum(currents(np.r_[v,kinetics(v,p)[0]],p)[0])
    v=brentq(equilibrium,-100,-65)
    return np.r_[v,kinetics(v,p)[0]]

def rhs(t,y,p,current_pa):
    v=y[0]; inf,tau=kinetics(v,p)
    i,_=currents(y,p)
    return np.r_[(current_pa*1e-6/p.area-i.sum())/p.cm,(inf-y[1:])/tau]

def simulate(p=EDU,pulses=((10,15,500),),end=80,dt=.01,max_step=.05):
    """pulses: (start ms, stop ms, pA), additive. Split at pulse edges."""
    if dt<=0 or end<=0 or any(not 0<=a<b<=end for a,b,_ in pulses): raise ValueError('Invalid time or pulse')
    edges=sorted({0.,float(end),*(x for a,b,_ in pulses for x in (a,b))})
    y=rest(p); times=[]; states=[]; stim=[]
    for a,b in zip(edges[:-1],edges[1:]):
        current=sum(c for s,e,c in pulses if s<=(a+b)/2<e)
        tt=np.linspace(a,b,int(np.ceil((b-a)/dt))+1)
        sol=solve_ivp(rhs,(a,b),y,args=(p,current),t_eval=tt,rtol=1e-9,atol=1e-11,max_step=max_step,method='DOP853')
        if not sol.success: raise RuntimeError(sol.message)
        y=sol.y[:,-1]; sl=slice(None) if b==end else slice(None,-1)
        times.extend(sol.t[sl]); states.extend(sol.y.T[sl]); stim.extend([current]*len(sol.t[sl]))
    t=np.array(times); y=np.array(states).T; stim=np.array(stim); i,g=currents(y,p)
    dv=(stim*1e-6/p.area-i.sum(axis=0))/p.cm
    m,h,n,z=y[1:]; na_open=m**3*h
    return dict(t=t,y=y,stim=stim,i=i,g=g,dv=dv,na_open=na_open,na_inactivated=1-h,na_closed=h-na_open,k_open=n**4)

def features(r,threshold_slope=10):
    t=r['t']; v=r['y'][0]; dv=r['dv']; peaks=np.flatnonzero((v[1:-1]>v[:-2])&(v[1:-1]>=v[2:])&(v[1:-1]>0))+1
    out=dict(rest_mV=float(v[0]),spikes=len(peaks),max_mV=float(v.max()))
    if not len(peaks): return out
    peak=peaks[0]; candidates=np.flatnonzero((dv[:peak-1]<threshold_slope)&(dv[1:peak]>=threshold_slope))+1
    if not len(candidates): return out
    k=candidates[-1]; f=(threshold_slope-dv[k-1])/(dv[k]-dv[k-1]); threshold=v[k-1]+f*(v[k]-v[k-1]); thtime=t[k-1]+f*(t[k]-t[k-1])
    stop=peaks[1] if len(peaks)>1 else len(v)-1
    trough=peak+np.argmin(v[peak:stop+1]); half=(threshold+v[peak])/2
    up=np.flatnonzero(v[k:peak+1]>=half)[0]+k
    down=peak+np.flatnonzero(v[peak:trough+1]<=half)[0]
    def cross(j): return t[j-1]+(half-v[j-1])*(t[j]-t[j-1])/(v[j]-v[j-1])
    out.update(threshold_mV=float(threshold),threshold_time_ms=float(thtime),peak_mV=float(v[peak]),peak_time_ms=float(t[peak]),amplitude_mV=float(v[peak]-threshold),halfwidth_ms=float(cross(down)-cross(up)),max_upstroke_mV_ms=float(dv[k:peak+1].max()),max_downstroke_mV_ms=float(dv[peak:trough+1].min()),trough_mV=float(v[trough]),ahp_from_rest_mV=float(v[0]-v[trough]))
    return out

if __name__=='__main__':
    from validation import main
    main()
