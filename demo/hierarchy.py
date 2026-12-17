import numpy as np
from scipy.special import betaln,betainc,logsumexp
from scipy.optimize import brentq
from scipy.integrate import quad

def log_density(m,groups):
    out=np.log(m)+np.log1p(-m)
    for r in groups:
        a,b=8*m,8*(1-m)
        out=out+betaln(a+r["y"],b+r["n"]-r["y"])-betaln(a,b)
    return out

def integrate(groups,n):
    m=(np.arange(n)+.5)/n
    lp=log_density(m,groups); w=np.exp(lp-logsumexp(lp))
    result={}
    for r in groups:
        a=8*m+r["y"];b=8*(1-m)+r["n"]-r["y"]
        q=[brentq(lambda x:float(np.dot(w,betainc(a,b,x)))-p,0,1,xtol=1e-12) for p in (.025,.5,.975)]
        result[r["group"]]=[float(np.dot(w,a/(a+b))),q[1],q[0],q[2]]
    return result

def fit(groups):
    old=None; diagnostics=[]
    for n in (1001,2001,4001):
        new=integrate(groups,n)
        delta=max(abs(a-b) for k in new for a,b in zip(new[k],old[k])) if old else None
        diagnostics.append(dict(nodes=n,max_delta=delta,tolerance=.005))
        if delta is not None and delta<=.005:
            shift=max(float(log_density(m,groups)) for m in np.linspace(.01,.99,99))
            density=lambda m:float(np.exp(log_density(m,groups)-shift))
            normal=quad(density,0,1,epsabs=1e-11)[0]
            ref={r["group"]:quad(lambda m:density(m)*(r["y"]+8*m)/(r["n"]+8),0,1,epsabs=1e-11)[0]/normal for r in groups}
            if max(abs(ref[k]-new[k][0]) for k in ref)>.005: raise RuntimeError("HOLD_HIERARCHY_REFERENCE")
            return new,diagnostics,ref
        old=new
    raise RuntimeError("HOLD_HIERARCHY_REFINEMENT")
