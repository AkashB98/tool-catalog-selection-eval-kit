#!/usr/bin/env python3
"""Demo: two-stage selection eval across catalog sizes, clean vs degraded."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from tool_catalog_selection_eval_kit.selectors import all_selectors
from tool_catalog_selection_eval_kit.harness import evaluate_selector
from tool_catalog_selection_eval_kit.lint import lint_catalog
from tool_catalog_selection_eval_kit.catalog import build_catalog
def main():
    for degraded in (False, True):
        label="degraded descriptions" if degraded else "clean descriptions"
        for size in (10,50,200):
            for s in all_selectors():
                r=evaluate_selector(s, size, degraded)
                print(f"{label} size={size} selector={s.name}: recall@5={r['recall_at_5']} recall@10={r['recall_at_10']} top1={r['top1_accuracy']} wrong={r['wrong_tool_rate']}")
    lint=lint_catalog(build_catalog(50))
    print(f"\nLint @50: score={lint['lint_score']} ambiguous_pairs={len(lint['ambiguous_pairs'])} e.g. {lint['ambiguous_pairs'][:3]}")
    print("Takeaway: stage 1 asks whether the right tool reaches the shortlist; stage 2 asks whether it is picked from that shortlist.")
    return 0
if __name__=="__main__": raise SystemExit(main())
