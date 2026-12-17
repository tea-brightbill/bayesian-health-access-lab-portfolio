from .validation import validate

def missingness_fixture(rows,groups):
    fixture=[dict(r) for r in rows];fixture[0]["outcome"]=None
    rejected=False
    try: validate(fixture,groups)
    except ValueError: rejected=True
    if not rejected: raise RuntimeError("HOLD_MISSINGNESS_GUARD")
    return {"track":"SYNTHETIC_DEMO","fixture_rows":len(fixture),"missing_outcomes":1,"explicit_complete_case_denominator":sum(r["outcome"] is not None for r in fixture),"full_model_rejected":True,"no_MAR_MNAR_claim":True}
