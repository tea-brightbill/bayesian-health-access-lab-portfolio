from html import escape
from collections import defaultdict
import math

def svg(title,body,height=265):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 {height}" role="img" aria-label="{escape(title)} — SYNTHETIC_DEMO"><title>{escape(title)} — SYNTHETIC_DEMO</title><rect width="720" height="{height}" fill="#fff"/><text x="18" y="25" font-family="Arial" font-size="12" fill="#506571">SYNTHETIC_DEMO · {escape(title)}</text><g font-family="Arial" font-size="12" fill="#243b4b">{body}</g></svg>'
def forest(title,rows,lo,hi,unit,ref=None):
    left=175; width=405; height=80+42*len(rows)
    sx=lambda v:left+(v-lo)/(hi-lo)*width
    body=""
    for i in range(5):
        v=lo+(hi-lo)*i/4;x=sx(v)
        body+=f'<line x1="{x:.2f}" x2="{x:.2f}" y1="39" y2="{height-40}" stroke="#e3ebef"/><text x="{x:.2f}" y="{height-22}" text-anchor="middle">{v:.2f}</text>'
    if ref is not None and lo<=ref<=hi:body+=f'<line x1="{sx(ref):.2f}" x2="{sx(ref):.2f}" y1="39" y2="{height-40}" stroke="#80909b" stroke-dasharray="4 3"/>'
    for i,r in enumerate(rows):
        y=51+42*i; c="#087e82" if not r.get("weighted") else "#b66d21"
        a,m,b=r["lower"],r["median"],r["upper"]
        body+=f'<text x="12" y="{y+4}">{escape(r["label"])}</text><line x1="{sx(a):.3f}" x2="{sx(b):.3f}" y1="{y}" y2="{y}" stroke="{c}" stroke-width="3"/><circle cx="{sx(m):.3f}" cy="{y}" r="5" fill="{c}"/><text x="591" y="{y+4}">{m:.3f}</text>'
        if "raw" in r:body+=f'<circle cx="{sx(r["raw"]):.3f}" cy="{y}" r="5" fill="white" stroke="#536776" stroke-width="2"/>'
    body+=f'<text x="377" y="{height-5}" text-anchor="middle">{escape(unit)}</text>'
    return svg(title,body,height)

def make_dashboard(out,summary,hierarchy,pred,diagnostics,hd):
    base={m:[r for r in summary if r["metric"]==m] for m in {r["metric"] for r in summary}}
    figures={}
    for m,unit,ref in (("PD","percentage points",0),("PR","probability ratio",1),("conditional_OR","conditional odds ratio",1)):
        rs=[dict(r,label={"U":"U · ordinary","W":"W · weighted","U_tight":"U · tighter prior","U_wide":"U · wider prior"}[r["model"]],weighted=r["model"]=="W") for r in base[m]]
        lo=min([r["lower"] for r in rs]+[ref]); hi=max([r["upper"] for r in rs]+[ref]); pad=max((hi-lo)*.08,.001)
        figures[m]=forest(f"{m} | fixed synthetic target" if m!="conditional_OR" else "Conditional exposure OR",rs,lo-pad,hi+pad,unit,ref)
    probability=[]
    for r in summary:
        if r["model"] in ("U","W") and r["metric"].startswith("probability"):
            probability.append(dict(r,label=f'{r["model"]} · x={r["metric"][-1]}',weighted=r["model"]=="W"))
    figures["probabilities"]=forest("Standardized probabilities",probability,0,1,"probability")
    figures["hierarchy"]=forest("Partial pooling | filled posterior, open raw",[dict(r,label=f'{r["group"]} · n={r["n"]}') for r in hierarchy],0,1,"probability")
    # Predictive distribution counts; not a calibration experiment.
    obs=pred[0]["observed_count"]; maxv=max(r["frequency"] for r in pred)
    body=""
    for i in range(5):
        x=65+i*145;body+=f'<line x1="{x}" x2="{x}" y1="44" y2="220" stroke="#e3ebef"/><text x="{x}" y="239" text-anchor="middle">{i*60}</text>'
    for label,color in (("prior","#8995a0"),("U_posterior","#087e82")):
        points=" ".join(f'{65+580*r["count"]/240:.2f},{220-160*r["frequency"]/maxv:.2f}' for r in pred if r["distribution"]==label)
        body+=f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2"/>'
    x=65+580*obs/240;body+=f'<line x1="{x}" x2="{x}" y1="44" y2="220" stroke="#b66d21" stroke-dasharray="5 3"/><text x="66" y="42">Gray: prior · teal: U posterior · dashed: observed {obs}</text><text x="355" y="256" text-anchor="middle">Hypothetical successes out of 240 (frequency scaled jointly)</text>'
    figures["predictive"]=svg("Prior and U posterior predictive distribution",body)
    for name,content in figures.items():
        (out/f"{name}.svg").write_text(content+"\n",encoding="utf-8",newline="\n")
    diagrows="".join(f'<tr><td>{escape(k)}</td><td>{d[-1]["nodes"]}</td><td>{d[-1]["extent"]}</td><td>{d[-1]["edge_mass"]:.3g}</td><td>{max(q["max_quantile_delta"] for q in d[-1]["comparison"]):.4f}</td></tr>' for k,d in diagnostics.items())
    metrics="".join(f'<tr><td>{r["model"]}</td><td>{r["metric"]}</td><td>{r["unit"]}</td><td>{r["median"]:.6f}</td><td>{r["lower"]:.6f}</td><td>{r["upper"]:.6f}</td><td>{r["interval"]}</td></tr>' for r in summary)
    sections="".join(f'<article>{figures[k]}<p>{escape(v)}</p></article>' for k,v in [
        ("probabilities","50/50 fixed artificial target; U ordinary credible and W pseudo-credible intervals."),
        ("PD","Difference x=1 minus x=0; percentage points. Tighter and wider slope priors are U sensitivity runs."),
        ("PR","Ratio x=1 / x=0; baseline and prior sensitivity."),
        ("conditional_OR","Conditional odds ratio, distinct from marginal probability ratio."),
        ("hierarchy","Fictional groups; fixed concentration 8, common mean integrated. Open dots are observed artificial raw rates."),
        ("predictive","2,000 draws per distribution; U ordinary model only. Single example, not calibration.")])
    html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Synthetic Bayesian Health Access Lab</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#f3f6f8;color:#182f3d;font:16px/1.5 system-ui,sans-serif}}header{{background:#123849;color:#fff;padding:34px clamp(18px,5vw,66px)}}header p{{color:#cce2e5;margin:8px 0;max-width:850px}}h1{{font-size:clamp(26px,4vw,42px);margin:4px 0}}main{{max-width:1250px;margin:auto;padding:24px}}nav{{display:flex;gap:18px;flex-wrap:wrap}}nav a{{color:#006f75}}.tag{{font-size:13px;font-weight:700;letter-spacing:.05em;color:#fce4ae}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,440px),1fr));gap:16px}}article{{background:white;padding:15px;border:1px solid #d6e2e7;border-radius:12px;min-width:0}}svg{{width:100%;height:auto}}article p{{font-size:14px;color:#3d5360;margin:7px}}h2{{margin:30px 0 12px}}table{{border-collapse:collapse;width:100%;font-size:13px;background:white}}th,td{{padding:8px;border-bottom:1px solid #e0e9ec;text-align:left}}th{{background:#e1eef0}}.scroll{{overflow:auto}}footer{{margin-top:24px;color:#425b65;font-size:14px}}:focus-visible{{outline:3px solid #b66d21}}</style></head><body>
    <header><div class="tag">SYNTHETIC_DEMO · PRIVATE REVIEW CANDIDATE</div><h1>Bayesian health access lab</h1><p>Artificial binary outcomes · deterministic posterior integration · ordinary and weighted pseudo-posterior methods. No empirical findings or design-calibration claim.</p></header><main><nav aria-label="Sections"><a href="#results">Posterior summaries</a><a href="#numerics">Numerical checks</a><a href="#table">Exact output table</a></nav>
    <h2 id="results">Synthetic results</h2><div class="grid">{sections}</div>
    <h2 id="numerics">Grid refinement diagnostics</h2><div class="scroll"><table><thead><tr><th>Model</th><th>Final nodes per axis</th><th>Extent ±</th><th>Boundary mass</th><th>Max quantile change (mixed units; see diagnostics JSON)</th></tr></thead><tbody>{diagrows}</tbody></table></div><p>Hierarchical grid: {hd[-1]["nodes"]} nodes; maximum successive summary delta {hd[-1]["max_delta"]:.6g}. These are numerical quadrature checks, not MCMC diagnostics or sampling calibration.</p>
    <h2 id="table">Exact synthetic posterior output (display rounded)</h2><div class="scroll"><table><thead><tr><th>Model</th><th>Metric</th><th>Unit</th><th>Median</th><th>Lower</th><th>Upper</th><th>Interval type</th></tr></thead><tbody>{metrics}</tbody></table></div><footer>All inputs fabricated. No respondent records, geographic labels, clinical claims, MRP, MAR/MNAR or coverage certification. W intervals are weighted pseudo-posterior intervals; not design-calibrated. No public release authorized.</footer></main></body></html>'''
    (out/"dashboard.html").write_text(html+"\n",encoding="utf-8",newline="\n")
