import math
from collections import Counter
from .config import LABEL,GROUP_SIZES

def validate(rows,groups):
    if len(rows)!=240 or len({r["artificial_id"] for r in rows})!=240: raise ValueError("roster")
    if any(r["track"]!=LABEL or r["exposure"] not in (0,1) or r["outcome"] not in (0,1) or r["group"] not in ("A","B") or r["stratum"] not in range(1,5) or r["weight"] is None or not math.isfinite(r["weight"]) or r["weight"]<=0 or r["cluster"] not in [f"S{r['stratum']}C{i}" for i in range(1,7)] for r in rows): raise ValueError("schema")
    if Counter((r["stratum"],r["exposure"],r["group"]) for r in rows)!=Counter({(s,x,g):15 for s in range(1,5) for x in (0,1) for g in ("A","B")}): raise ValueError("balance")
    if len(Counter(r["cluster"] for r in rows))!=24 or set(Counter(r["cluster"] for r in rows).values())!={10}: raise ValueError("clusters")
    if [g["n"] for g in groups]!=GROUP_SIZES or len({g["group"] for g in groups})!=8 or any(g["track"]!=LABEL or not 0<=g["y"]<=g["n"] for g in groups): raise ValueError("hierarchy")
