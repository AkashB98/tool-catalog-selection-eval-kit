#!/usr/bin/env python3
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from tool_catalog_selection_eval_kit.evals import evaluate
def main():
    root=pathlib.Path(__file__).parent; report=evaluate()
    (root/"eval_report.json").write_text(json.dumps(report, indent=2))
    for r in report["results"]: print(r["selector"], r["catalog_size"], "degraded" if r["degraded"] else "clean", f"R@5={r['recall_at_5']} R@10={r['recall_at_10']} top1={r['top1_accuracy']}")
    print(json.dumps({"n_checks": report["n_checks"], "all_passed": report["all_passed"], "lint_correlation": report["lint_correlation"]}, indent=2))
    return 0 if report["all_passed"] else 1
if __name__=="__main__": raise SystemExit(main())
