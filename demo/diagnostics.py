import numpy as np

def weighted_summary(x,w):
    x=np.asarray(x).ravel();w=np.asarray(w).ravel()
    if len(x)!=len(w) or not np.all(np.isfinite(x)) or not np.all(np.isfinite(w)) or np.any(w<0) or w.sum()<=0: raise ValueError("invalid distribution")
    mean=float(np.dot(x,w)/w.sum())
    order=np.argsort(x,kind="stable")
    sx=x[order]; sw=w[order]
    # Combine ties before interpolating at weighted CDF midpoints.
    starts=np.r_[0,np.flatnonzero(sx[1:]!=sx[:-1])+1]
    mass=np.add.reduceat(sw,starts); vals=sx[starts]
    nz=mass>0; mass=mass[nz]; vals=vals[nz]
    c=(np.cumsum(mass)-mass/2)/mass.sum()
    q=np.interp([.025,.5,.975],c,vals)
    return [mean,float(q[1]),float(q[0]),float(q[2])]

def compare(old,new):
    checks=[]
    for k in old:
        a,b=np.asarray(old[k]),np.asarray(new[k])
        tol=.005 if k.startswith("probability") or k=="PD" else .04
        checks.append(dict(metric=k,mean_delta=float(abs(a[0]-b[0])),max_quantile_delta=float(max(abs(a[1:]-b[1:]))),mean_tolerance=tol,quantile_tolerance=.04,passed=bool(abs(a[0]-b[0])<=tol and max(abs(a[1:]-b[1:]))<=.04)))
    return checks
