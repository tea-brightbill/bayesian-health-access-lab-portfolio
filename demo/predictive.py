import numpy as np
from scipy.special import expit
from .config import SEED

def predictive(rows,w,z):
    n=2000
    r=np.random.Generator(np.random.PCG64(SEED+2))
    prior=r.normal(0,[1.5,1,1],(n,3))
    if hasattr(w,"sample"): post=w.sample(r,n)
    else:
        picks=r.choice(w.size,size=n,p=w.ravel()/w.sum())
        ix=np.unravel_index(picks,w.shape)
        post=np.column_stack([z[j] for j in ix])
    result=[]
    for label,coefs in (("prior",prior),("U_posterior",post)):
        count=np.zeros(n,dtype=int)
        for x in (0,1):
            for g in (0,1):
                count+=r.binomial(60,expit(coefs[:,0]+x*coefs[:,1]+g*coefs[:,2]))
        freq=np.bincount(count,minlength=241)
        result.extend(dict(track="SYNTHETIC_DEMO",distribution=label,count=k,frequency=int(v),draws=n,observed_count=sum(q["outcome"] for q in rows)) for k,v in enumerate(freq))
    return result
