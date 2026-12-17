import numpy as np
from scipy.special import expit
from .config import SEED,LABEL,GROUP_SIZES

def generate():
    rng=np.random.Generator(np.random.PCG64(SEED))
    rows=[]
    for s in range(4):
        for j in range(6):
            for i in range(10):
                x,g=divmod((j*10+i)%4,2)
                rows.append(dict(track=LABEL,artificial_id=f"F{len(rows)+1:03}",stratum=s+1,
                    cluster=f"S{s+1}C{j+1}",exposure=x,group="AB"[g],weight=s+1,
                    outcome=int(rng.random()<expit(-.7+.65*x-.35*g))))
    hrng=np.random.Generator(np.random.PCG64(SEED+1))
    groups=[dict(track=LABEL,group=f"F{j+1}",n=n,y=int(hrng.binomial(n,hrng.beta(3,4))))
            for j,n in enumerate(GROUP_SIZES)]
    return rows,groups
