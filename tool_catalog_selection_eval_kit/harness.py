"""Two-stage harness + recorded JSONL adapter."""
import json
from .catalog import build_catalog, queries
from .lint import lint_catalog
def evaluate_selector(selector, size, degraded=False):
    catalog=build_catalog(size, degraded=degraded); qs=queries()
    r5=r10=top1=0
    failures=[]
    for q in qs:
        ranked=selector.rank(q["query"], catalog)
        correct=q["correct_tool"]
        if correct in ranked[:5]: r5+=1
        if correct in ranked[:10]: r10+=1
        if ranked and ranked[0]==correct: top1+=1
        else: failures.append({"query": q["query"], "correct_tool": correct, "picked": ranked[0] if ranked else None})
    n=len(qs)
    return {"selector": selector.name, "catalog_size": size, "degraded": degraded,
            "recall_at_5": round(r5/n,4), "recall_at_10": round(r10/n,4),
            "top1_accuracy": round(top1/n,4), "wrong_tool_rate": round(1-top1/n,4),
            "n_queries": n, "failures": failures}
def run_all(selectors):
    results=[]
    for degraded in (False, True):
        for size in (10,50,200):
            for s in selectors: results.append(evaluate_selector(s, size, degraded))
    return results
def lint_failure_correlation(selectors):
    """Does low lint / ambiguity of the correct tool predict selection failure?"""
    out={}
    for size in (50,200):
        catalog=build_catalog(size); lint=lint_catalog(catalog)
        ambiguous=set(lint["ambiguous_tools"])
        for s in selectors:
            res=evaluate_selector(s, size)
            failed={f["correct_tool"] for f in res["failures"]}
            qs=queries()
            amb=[q for q in qs if q["correct_tool"] in ambiguous]
            non=[q for q in qs if q["correct_tool"] not in ambiguous]
            def rate(group): return round(sum(1 for q in group if q["correct_tool"] in failed)/len(group),4) if group else None
            out[f"{s.name}@{size}"]={"lint_score": lint["lint_score"], "ambiguous_failure_rate": rate(amb), "nonambiguous_failure_rate": rate(non), "n_ambiguous_queries": len(amb)}
    return out
def score_recorded(path):
    """Score JSONL rows {query, picked_tool, correct_tool} with the same metrics."""
    with open(path) as fh: rows=[json.loads(l) for l in fh if l.strip()]
    if not rows: return {"n":0,"top1_accuracy":0.0,"wrong_tool_rate":1.0}
    correct=sum(1 for r in rows if r.get("picked_tool")==r.get("correct_tool"))
    return {"n": len(rows), "top1_accuracy": round(correct/len(rows),4), "wrong_tool_rate": round(1-correct/len(rows),4)}
