import csv,json,hashlib,pathlib,sys,platform
import numpy as np, scipy
from .config import MODELS,LABEL
from .synthetic_data import generate
from .validation import validate
from .modeling import fit,cells
from .hierarchy import fit as hfit
from .predictive import predictive
from .sensitivity import missingness_fixture
from .visualization import make_dashboard

def write_csv(path,rows):
    with path.open("x",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader();writer.writerows(rows)

def write_json(path,value):
    with path.open("x",encoding="utf-8",newline="\n") as f: json.dump(value,f,indent=2,allow_nan=False);f.write("\n")

def run(out):
    out=pathlib.Path(out);out.mkdir(parents=False,exist_ok=False)
    rows,groups=generate();validate(rows,groups)
    write_csv(out/"synthetic_rows.csv",rows);write_csv(out/"synthetic_groups.csv",groups)
    summaries=[];diagnostics={};cell_rows=[]
    for label,(weighted,sd) in MODELS.items():
        s,w,z,d=fit(rows,weighted,sd);diagnostics[label]=d
        n,y=cells(rows,weighted)
        for x in (0,1):
            for g in (0,1): cell_rows.append(dict(track=LABEL,model=label,exposure=x,group="AB"[g],total=float(n[x,g]),successes=float(y[x,g])))
        for metric,vals in s.items():
            scale=100 if metric=="PD" else 1
            units="percentage points" if metric=="PD" else "probability" if metric.startswith("probability") else "ratio" if metric=="PR" else "log odds"
            summaries.append(dict(track=LABEL,model=label,metric=metric,unit=units,interval="95% pseudo-credible" if weighted else "95% credible",mean=vals[0]*scale,median=vals[1]*scale,lower=vals[2]*scale,upper=vals[3]*scale))
        from .diagnostics import weighted_summary
        vals=weighted_summary(np.exp(z),w.marginals[1] if hasattr(w,"marginals") else w.sum(axis=(0,2)))
        summaries.append(dict(track=LABEL,model=label,metric="conditional_OR",unit="ratio",interval="95% pseudo-credible" if weighted else "95% credible",mean=vals[0],median=vals[1],lower=vals[2],upper=vals[3]))
        if label=="U":
            pred=predictive(rows,w,z);write_csv(out/"predictive.csv",pred)
        del w
    h,hd,ref=hfit(groups)
    hrows=[dict(track=LABEL,group=r["group"],n=r["n"],y=r["y"],raw=r["y"]/r["n"],mean=h[r["group"]][0],median=h[r["group"]][1],lower=h[r["group"]][2],upper=h[r["group"]][3],reference_mean=ref[r["group"]]) for r in groups]
    write_csv(out/"posterior_summary.csv",summaries);write_csv(out/"sufficient_statistics.csv",cell_rows);write_csv(out/"hierarchical_summary.csv",hrows)
    write_json(out/"numerical_diagnostics.json",{"track":LABEL,"logistic":diagnostics,"hierarchy":hd})
    write_json(out/"missingness_fixture.json",missingness_fixture(rows,groups))
    make_dashboard(out,summaries,hrows,pred,diagnostics,hd)
    records=[dict(path=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(out.iterdir())]
    write_json(out/"artifact_manifest.json",{"track":LABEL,"python":platform.python_version(),"numpy":np.__version__,"scipy":scipy.__version__,"files":records})
