"""Bounded high-grid posterior integration, no full high-resolution tensors."""
import numpy as np
from scipy.special import expit,logsumexp
from .diagnostics import weighted_summary

METRICS=("probability_x0","probability_x1","PD","PR")
P=np.array([.025,.5,.975])
# Uniform bins in probability, PD, or log PR; log PR bounded by exposure coefficient.
BINS=4096

class SlabGrid:
    def __init__(self,n,y,sd,nodes,extent):
        self.z=np.linspace(-extent,extent,nodes)
        self.n=n;self.y=y;self.sd=sd;self.extent=extent;self.nodes=nodes
        self.b=self.z[:,None];self.c=self.z[None,:]
        self.logs=np.array([logsumexp(self.logw(a)) for a in self.z])
        self.normal=float(logsumexp(self.logs))
    def logw(self,a):
        b,c=self.b,self.c
        lp=-.5*((a/1.5)**2+(b/self.sd)**2+(c/self.sd)**2)
        for x in (0,1):
            for g in (0,1):
                eta=a+x*b+g*c
                lp=lp+self.y[x,g]*eta-self.n[x,g]*np.logaddexp(0,eta)
        return lp
    def slabs(self):
        for i,a in enumerate(self.z):
            yield i,a,np.exp(self.logw(a)-self.normal)
    def values(self,a):
        p0=np.broadcast_to((expit(a)+expit(a+self.c))/2,(self.nodes,self.nodes))
        p1=(expit(a+self.b)+expit(a+self.b+self.c))/2
        return p0,p1,p1-p0,p1/p0
    def sample(self,rng,count):
        # Preserve one uniform per draw, inverse full grid CDF, no N^3 allocation.
        uniforms=rng.random(count)
        slab_mass=np.exp(self.logs-self.normal); slab_cdf=np.cumsum(slab_mass)
        slab_cdf[-1]=1
        ix=np.searchsorted(slab_cdf,uniforms,side="right")
        result=np.empty((count,3))
        for i,a,w in self.slabs():
            mask=ix==i
            if not mask.any():continue
            before=slab_cdf[i-1] if i else 0.0
            cdf=np.cumsum(w.ravel());cdf[-1]=slab_mass[i]
            pick=np.searchsorted(cdf,np.minimum(uniforms[mask]-before,np.nextafter(cdf[-1],0)),side="right")
            j,k=np.unravel_index(pick,w.shape)
            result[mask]=np.column_stack([np.full(len(j),a),self.z[j],self.z[k]])
        return result

def index(v,k,extent):
    if k==3: t=(np.log(v)+extent)/(2*extent)
    elif k==2: t=(v+1)/2
    else:t=v
    return np.clip((t*BINS).astype(np.int32),0,BINS-1)

def summarize(grid):
    n=grid.nodes; z=grid.z
    hist=np.zeros((4,BINS)); means=np.zeros(4);marg=np.zeros((3,n));edge=0.
    for i,a,w in grid.slabs():
        marg[0,i]=w.sum();marg[1]+=w.sum(axis=1);marg[2]+=w.sum(axis=0)
        edge+=w.sum() if i in (0,n-1) else w[0,:].sum()+w[-1,:].sum()+w[1:-1,0].sum()+w[1:-1,-1].sum()
        for k,v in enumerate(grid.values(a)):
            hist[k]+=np.bincount(index(v,k,grid.extent).ravel(),weights=w.ravel(),minlength=BINS)
            means[k]+=np.sum(v*w)
    total=marg[0].sum()
    if abs(total-1)>1e-10:raise RuntimeError("HOLD_GRID_NORMALIZATION")
    # For each mass-crossing histogram bin, bracket exact weighted-CDF midpoint
    # interpolation with the closest positive-value support outside the bin.
    binned=[]
    for k in range(4):
        cumulative=np.cumsum(hist[k]); bins=np.searchsorted(cumulative,P*total)
        binned.append((cumulative,bins))
    states={(k,j):{"x":[],"w":[],"below":-np.inf,"bw":0.,"above":np.inf,"aw":0.,"count":0}
            for k in range(4) for j in sorted(set(binned[k][1]))}
    for _,a,w in grid.slabs():
        for k,v in enumerate(grid.values(a)):
            ix=index(v,k,grid.extent)
            for j in set(binned[k][1]):
                st=states[k,j]
                mid=(ix==j)&(w>0)
                if mid.any():
                    st["count"]+=int(mid.sum())
                    if st["count"]>2_000_000:raise RuntimeError("HOLD_QUANTILE_BUFFER_BOUND")
                    st["x"].append(v[mid]);st["w"].append(w[mid])
                below=(ix<j)&(w>0)
                if below.any():
                    b=float(v[below].max())
                    if b>=st["below"]:
                        mass=float(w[v==b].sum())
                        st["bw"]=mass+(st["bw"] if b==st["below"] else 0.);st["below"]=b
                above=(ix>j)&(w>0)
                if above.any():
                    b=float(v[above].min())
                    if b<=st["above"]:
                        mass=float(w[v==b].sum())
                        st["aw"]=mass+(st["aw"] if b==st["above"] else 0.);st["above"]=b
    out={k:weighted_summary(z,marg[i]) for i,k in enumerate(("intercept","exposure_log_or","group_log_or"))}
    for k,name in enumerate(METRICS):
        cumulative,bins=binned[k]; qs=[]
        for q,j in zip(P,bins):
            st=states[k,j]
            x=np.concatenate(st["x"]); w=np.concatenate(st["w"])
            offset=float(cumulative[j-1]) if j else 0.
            if st["bw"]>0:
                offset-=st["bw"];x=np.r_[st["below"],x];w=np.r_[st["bw"],w]
            if st["aw"]>0: x=np.r_[x,st["above"]];w=np.r_[w,st["aw"]]
            order=np.argsort(x,kind="stable");x=x[order];w=w[order]
            starts=np.r_[0,np.flatnonzero(x[1:]!=x[:-1])+1]
            vals=x[starts];mass=np.add.reduceat(w,starts)
            c=(offset+np.cumsum(mass)-mass/2)/total
            qs.append(float(np.interp(q,c,vals)))
        out[name]=[float(means[k]/total),qs[1],qs[0],qs[2]]
    return out,marg,max(0,float(edge)),max(st["count"] for st in states.values())

def independent_cdf(grid,qvals):
    """Direct CDF at the selected PR quantiles, independently enumerate support
    bracketing each q in value space, then check the midpoint interpolation."""
    acc=[dict(lo=-np.inf,hi=np.inf,lom=0.,him=0.,lt=0.,eq=0.,total=0.) for q in qvals]
    for _,a,w in grid.slabs():
        # Deliberately use explicit group probabilities, not grid.values().
        p00=expit(a);p01=expit(a+grid.c)
        p10=expit(a+grid.b);p11=expit(a+grid.b+grid.c)
        v=(p10+p11)/(p00+p01)
        for q,st in zip(qvals,acc):
            mask=(v<q)&(w>0);other=(v>q)&(w>0)
            st["lt"]+=float(w[mask].sum());st["eq"]+=float(w[v==q].sum());st["total"]+=float(w.sum())
            if mask.any():
                b=float(v[mask].max())
                if b>=st["lo"]:
                    st["lom"]=float(w[v==b].sum())+(st["lom"] if b==st["lo"] else 0.);st["lo"]=b
            if other.any():
                b=float(v[other].min())
                if b<=st["hi"]:
                    st["him"]=float(w[v==b].sum())+(st["him"] if b==st["hi"] else 0.);st["hi"]=b
    results=[]
    for q,p,st in zip(qvals,P,acc):
        flo=(st["lt"]-st["lom"]/2)/st["total"]
        fhi=(st["lt"]+st["eq"]+st["him"]/2)/st["total"]
        lo,hi=st["lo"],st["hi"]
        if st["eq"]>0:
            mid=(st["lt"]+st["eq"]/2)/st["total"]
            # A reported float may round exactly onto an atom. Include that
            # atom explicitly and interpolate on the correct side of its midpoint.
            if p<=mid: hi=q;fhi=mid
            else: lo=q;flo=mid
        expected=lo+(hi-lo)*(p-flo)/(fhi-flo)
        err=abs(float(expected)-q)
        if not np.isfinite(err) or err>1e-8:raise RuntimeError(f"HOLD_INDEPENDENT_PR_CDF error={err}; q={q}; p={p}; expected={expected}; flo={flo}; fhi={fhi}; support={st}")
        results.append(dict(probability=float(p),reported=q,independent=float(expected),abs_error=err,cdf_at_support_below=flo,cdf_at_support_above=fhi))
    return results
