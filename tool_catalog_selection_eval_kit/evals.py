"""Golden evals: deterministic checks over the harness."""
from .selectors import all_selectors
from .harness import run_all, lint_failure_correlation
from .lint import lint_catalog
from .catalog import build_catalog
def evaluate():
    sels=all_selectors(); results=run_all(sels)
    corr=lint_failure_correlation(sels)
    checks=[]
    def chk(name, ok, detail): checks.append({"name": name, "passed": bool(ok), "detail": detail})
    by={(r["selector"],r["catalog_size"],r["degraded"]): r for r in results}
    chk("catalog_sizes_present", all((s.name,sz,d) in by for s in sels for sz in (10,50,200) for d in (False,True)), "18 selector x size x condition cells")
    chk("recall_at_10_ge_recall_at_5", all(r["recall_at_10"]>=r["recall_at_5"] for r in results), "monotonic recall")
    chk("small_catalog_perfect_bm25", by[("bm25",10,False)]["top1_accuracy"]==1.0, f"bm25@10 top1={by[('bm25',10,False)]['top1_accuracy']}")
    chk("degraded_not_better_than_clean_bm25_200", by[("bm25",200,True)]["top1_accuracy"]<=by[("bm25",200,False)]["top1_accuracy"], "degraded <= clean at 200 for BM25")
    chk("lint_detects_ambiguity_at_50", len(lint_catalog(build_catalog(50))["ambiguous_pairs"])>0, "planted distractor pairs found")
    chk("lint_correlation_computed", len(corr)==6, f"{len(corr)} correlation cells")
    chk("wrong_tool_rate_complements_accuracy", all(abs(r["wrong_tool_rate"]-(1-r["top1_accuracy"]))<1e-9 for r in results), "rates sum to 1")
    passed=all(c["passed"] for c in checks)
    return {"results": results, "lint_correlation": corr, "checks": checks, "n_checks": len(checks), "all_passed": passed}
