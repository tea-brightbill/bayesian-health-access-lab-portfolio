"""Independent synthetic-reference and output audit. No external data input."""
import csv,json,hashlib,math,pathlib,sys
from collections import Counter
import numpy as np
from scipy.integrate import quad
from scipy.special import expit
from scipy.stats import beta
from scipy.optimize import brentq
from html.parser import HTMLParser
import xml.etree.ElementTree as ET
from demo.synthetic_data import generate
from demo.validation import validate
from demo.modeling import cells
from demo.standardization import targets
from demo.diagnostics import weighted_summary
from demo.refinement import SlabGrid,summarize,independent_cdf
from demo.hierarchy import integrate

def audit(out):
    out=pathlib.Path(out); checks={}
    def check(name,v):
        checks[name]=bool(v)
        if not v:raise AssertionError(name)
    rows,g=generate();validate(rows,g)
    check("generator_exact_repeat", (rows,g)==generate())
    check("roster_240_8",len(rows)==240 and len(g)==8)
    check("balanced_16_cells",len(Counter((r["stratum"],r["exposure"],r["group"]) for r in rows))==16)
    for fixture,mut in [("missing",lambda v:v.update(outcome=None)),("foreign_track",lambda v:v.update(track="EXTERNAL")),("bad_weight",lambda v:v.update(weight=-1)),("duplicate_id",lambda v:v.update(artificial_id=rows[1]["artificial_id"]))]:
        r=[dict(x) for x in rows];mut(r[0])
        try:validate(r,g);ok=False
        except ValueError:ok=True
        check("reject_"+fixture,ok)
    for mode in (False,True):
        n,y=cells(rows,mode);scale=sum(x["weight"] for x in rows)/240 if mode else 1
        for x in (0,1):
            for j,group in enumerate("AB"):
                sel=[r for r in rows if r["group"]==group and r["exposure"]==x]
                vals=[r["weight"]/scale if mode else 1 for r in sel]
                check(f"cell_{mode}_{x}_{group}",abs(n[x,j]-sum(vals))<1e-12 and abs(y[x,j]-sum(w*r["outcome"] for w,r in zip(vals,sel)))<1e-12)
    const=[dict(r,weight=1) for r in rows]
    check("unit_weight_U_W",all(np.array_equal(a,b) for a,b in zip(cells(const,True),cells(const,False))))
    check("weight_scale_invariance",all(np.allclose(a,b,atol=1e-12,rtol=0) for a,b in zip(cells(rows,True),cells([dict(r,weight=7*r["weight"]) for r in rows],True))))
    # conjugate beta-binomial: independently compute density and moments
    a,b=7,9; density=lambda x:math.exp((a-1)*math.log(x)+(b-1)*math.log1p(-x))
    norm=quad(density,0,1)[0]; mean=quad(lambda x:x*density(x),0,1)[0]/norm
    var=quad(lambda x:(x-mean)**2*density(x),0,1)[0]/norm
    check("beta_conjugate_mean",abs(mean-a/(a+b))<1e-12 and abs(beta.mean(a,b)-mean)<1e-12)
    check("beta_conjugate_variance",abs(var-a*b/((a+b)**2*(a+b+1)))<1e-12)
    # intercept-only logistic: grid vs independent adaptive integration.
    z=np.linspace(-8,8,2001);lp=lambda t: -0.5*(t/1.5)**2+11*t-20*np.logaddexp(0,t)
    w=np.exp(lp(z)-max(lp(z))); s=weighted_summary(z,w)
    shift=float(max(lp(z))); f=lambda t:math.exp(float(lp(t))-shift)
    norm=quad(f,-8,8,epsabs=1e-12)[0]; m=quad(lambda t:t*f(t),-8,8,epsabs=1e-12)[0]/norm
    q=[brentq(lambda v:quad(f,-8,v,epsabs=1e-12)[0]/norm-p,-8,8) for p in (.025,.5,.975)]
    check("intercept_only_mean",abs(s[0]-m)<.005)
    check("intercept_only_quantiles",max(abs(x-y) for x,y in zip([s[2],s[1],s[3]],q))<.04)
    for i,(a,b,c) in enumerate([(-1,.4,.1),(.3,-.8,-.4),(0,0,0)]):
        p0=sum(1/(1+math.exp(-(a+c*g))) for g in (0,1))/2
        p1=sum(1/(1+math.exp(-(a+b+c*g))) for g in (0,1))/2
        check(f"independent_target_{i}",np.allclose(targets(a,b,c),(p0,p1,p1-p0,p1/p0),rtol=0,atol=1e-12))
    # Independently verify slab midpoint scheme vs exact sorted full 41 grid, not merely high-resolution convergence.
    from demo.modeling import grid
    n,y=cells(rows,True);slab=SlabGrid(n,y,1,41,6)
    got,_,_,_=summarize(slab);ref,w,z,e=grid(rows,True,1,41,6)
    check("slab_full_equivalence",max(abs(a-b) for k in ref for a,b in zip(ref[k],got[k]))<1e-8)
    check("independent_CDF_fixture",max(d["abs_error"] for d in independent_cdf(slab,[got["PR"][2],got["PR"][1],got["PR"][3]]))<1e-8)
    del w
    def data(name):return list(csv.DictReader((out/name).open(encoding="utf-8",newline="")))
    r=data("posterior_summary.csv");h=data("hierarchical_summary.csv");pr=data("predictive.csv")
    check("32_posterior_rows",len(r)==32 and len({(x["model"],x["metric"]) for x in r})==32)
    check("8_hierarchy_rows",len(h)==8)
    check("482_predictive_bins",len(pr)==482)
    check("all_artificial_labels",all(x["track"]=="SYNTHETIC_DEMO" for nm in ("synthetic_rows.csv","synthetic_groups.csv","posterior_summary.csv","hierarchical_summary.csv","predictive.csv","sufficient_statistics.csv") for x in data(nm)))
    check("source_regeneration",data("synthetic_rows.csv")==[{k:str(v) for k,v in x.items()} for x in rows])
    check("intervals_ordered_finite",all(float(x["lower"])<=float(x["median"])<=float(x["upper"]) and all(math.isfinite(float(x[k])) for k in ("mean","median","lower","upper")) for x in r+h))
    check("probabilities_valid",all(0<=float(x["lower"])<=float(x["upper"])<=1 for x in r if x["unit"]=="probability"))
    check("positive_ratios",all(float(x["lower"])>0 for x in r if x["unit"]=="ratio"))
    check("pd_units",all(x["unit"]=="percentage points" and -100<=float(x["lower"])<=float(x["upper"])<=100 for x in r if x["metric"]=="PD"))
    check("interval_types",all(x["interval"]==("95% pseudo-credible" if x["model"]=="W" else "95% credible") for x in r))
    q={ (x["model"],x["metric"]):x for x in r}
    check("conditional_or_log_quantile_consistency",all(abs(math.log(float(q[m,"conditional_OR"][v]))-float(q[m,"exposure_log_or"][v]))<.04 for m in ("U","W","U_tight","U_wide") for v in ("median","lower","upper")))
    check("predictive_totals",all(sum(int(x["frequency"]) for x in pr if x["distribution"]==label)==2000 for label in ("prior","U_posterior")))
    check("hierarchy_reference",max(abs(float(x["mean"])-float(x["reference_mean"])) for x in h)<.005)
    check("hierarchy_conditional_mean",all(abs((x["y"]+8*.4)/(x["n"]+8)-beta.mean(x["y"]+8*.4,x["n"]-x["y"]+8*.6))<1e-12 for x in g))
    d=json.loads((out/"numerical_diagnostics.json").read_text())
    check("all_grid_thresholds",all(all(c["passed"] for c in v[-1]["comparison"]) and v[-1]["edge_mass"]<=1e-7 for v in d["logistic"].values()))
    check("weighted_CDF_check",max(c["abs_error"] for c in d["logistic"]["W"][-1]["independent_PR_CDF"])<=1e-8)
    check("hierarchy_threshold",d["hierarchy"][-1]["max_delta"]<=.005)
    m=json.loads((out/"missingness_fixture.json").read_text())
    check("missing_fixture",m["fixture_rows"]==240 and m["explicit_complete_case_denominator"]==239 and m["full_model_rejected"])
    manifest=json.loads((out/"artifact_manifest.json").read_text())
    check("manifest_inventory",set(x["path"] for x in manifest["files"])=={p.name for p in out.iterdir() if p.name!="artifact_manifest.json"})
    check("manifest_hashes",all(hashlib.sha256((out/x["path"]).read_bytes()).hexdigest()==x["sha256"] and (out/x["path"]).stat().st_size==x["bytes"] for x in manifest["files"]))
    html=(out/"dashboard.html").read_text(encoding="utf-8")
    check("dashboard_no_remote_resources",not any(s in html for s in ('<script','src="http','href="http','url(http')))
    check("dashboard_labels","SYNTHETIC_DEMO" in html and "not design-calibrated" in html)
    check("dashboard_table_numeric_binding",all(f'<td>{x["model"]}</td><td>{x["metric"]}</td><td>{x["unit"]}</td><td>{float(x["median"]):.6f}</td><td>{float(x["lower"]):.6f}</td><td>{float(x["upper"]):.6f}</td><td>{x["interval"]}</td>' in html for x in r))
    svgs=list(out.glob("*.svg"));check("six_figures",len(svgs)==6)
    check("svg_parse_labels",all("SYNTHETIC_DEMO" in ET.parse(p).getroot().attrib["aria-label"] for p in svgs))
    check("svg_embedded_exact",all(p.read_text(encoding="utf-8").strip() in html for p in svgs))
    # Independent forest median coordinate and interval endpoint verification.
    for metric,ref_value in (("PD",0),("PR",1),("conditional_OR",1)):
        rr=[x for x in r if x["metric"]==metric]
        low=min([float(x["lower"]) for x in rr]+[ref_value]);hi=max([float(x["upper"]) for x in rr]+[ref_value]);pad=max((hi-low)*.08,.001);low-=pad;hi+=pad
        root=ET.parse(out/f"{metric}.svg").getroot();ns={"s":"http://www.w3.org/2000/svg"}
        circles=root.findall(".//s:circle",ns);lines=[l for l in root.findall(".//s:line",ns) if l.get("stroke-width")=="3"]
        scale=lambda v:175+405*(v-low)/(hi-low)
        check(f"forest_{metric}_binding",len(circles)==len(lines)==len(rr) and all(abs(float(c.get("cx"))-scale(float(x["median"])))<=.00051 and abs(float(l.get("x1"))-scale(float(x["lower"])))<=.00051 and abs(float(l.get("x2"))-scale(float(x["upper"])))<=.00051 for c,l,x in zip(circles,lines,rr)))
    return checks
if __name__=="__main__":
    out=pathlib.Path(sys.argv[1]);dest=pathlib.Path(sys.argv[2])
    checks=audit(out);dest.write_text(json.dumps({"classification":"SYNTHETIC_DEMO","checks":checks,"passed":sum(checks.values()),"total":len(checks)},indent=2)+"\n",encoding="utf-8")
    print(f"{sum(checks.values())}/{len(checks)} PASS")
