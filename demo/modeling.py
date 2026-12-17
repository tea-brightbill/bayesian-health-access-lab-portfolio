import numpy as np
from scipy.special import expit,logsumexp
from .standardization import targets
from .diagnostics import weighted_summary,compare
from .config import GRID
from .refinement import SlabGrid,summarize,independent_cdf

def cells(rows,weighted):
    n=np.zeros((2,2)); y=n.copy()
    scale=sum(r["weight"] for r in rows)/len(rows) if weighted else 1
    for r in rows:
        x,g=r["exposure"],"AB".index(r["group"])
        w=r["weight"]/scale if weighted else 1
        n[x,g]+=w;y[x,g]+=w*r["outcome"]
    return n,y

def grid(rows,weighted,sd,nodes,extent):
    n,y=cells(rows,weighted)
    if nodes>161:
        obj=SlabGrid(n,y,sd,nodes,extent)
        summaries,marg,edge,buffer=summarize(obj)
        obj.marginals=marg; obj.max_buffer=buffer
        return summaries,obj,obj.z,edge
    z=np.linspace(-extent,extent,nodes)
    b=z[:,None]; c=z[None,:]
    logw=np.empty((nodes,nodes,nodes))
    for i,a in enumerate(z):
        lp=-.5*((a/1.5)**2+(b/sd)**2+(c/sd)**2)
        for x in (0,1):
            for g in (0,1):
                eta=a+x*b+g*c
                lp=lp+y[x,g]*eta-n[x,g]*np.logaddexp(0,eta)
        logw[i]=lp
    logw-=logsumexp(logw)
    np.exp(logw,out=logw)
    w=logw
    edge=1-float(w[1:-1,1:-1,1:-1].sum())
    summaries={k:weighted_summary(z,w.sum(axis=axes)) for k,axes in [("intercept",(1,2)),("exposure_log_or",(0,2)),("group_log_or",(0,1))]}
    # One target array at a time; broadcast over cells instead of allocating N x grid.
    a=z[:,None,None]; b=z[None,:,None]; c=z[None,None,:]
    p0,p1,pd,pr=targets(a,b,c)
    for k,t in zip(("probability_x0","probability_x1","PD","PR"),(p0,p1,pd,pr)):
        summaries[k]=weighted_summary(np.broadcast_to(t,w.shape),w)
    del p0,p1,pd,pr
    return summaries,w,z,max(0,edge)

def fit(rows,weighted,sd):
    diagnostics=[]
    for extent in (6,8):
        previous=None
        expand=False
        for nodes in GRID:
            if previous is not None: del w
            s,w,z,edge=grid(rows,weighted,sd,nodes,extent)
            comparison=compare(previous,s) if previous else []
            diagnostics.append(dict(extent=extent,nodes=nodes,edge_mass=edge,comparison=comparison))
            if edge>1e-7:
                expand=True; del w; break
            if comparison and all(r["passed"] for r in comparison):
                if weighted:
                    obj=w if isinstance(w,SlabGrid) else SlabGrid(*cells(rows,weighted),sd,nodes,extent)
                    diagnostics[-1]["independent_PR_CDF"]=independent_cdf(obj,[s["PR"][2],s["PR"][1],s["PR"][3]])
                if isinstance(w,SlabGrid): diagnostics[-1]["max_quantile_bin_points"]=w.max_buffer
                return s,w,z,diagnostics
            previous=s
        if not expand: break
    raise RuntimeError(f"HOLD_GRID_REFINEMENT weighted={weighted} sd={sd}: {diagnostics}")
