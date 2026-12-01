import argparse, json
from .selectors import all_selectors
from .harness import evaluate_selector, score_recorded
def main(argv=None):
    p=argparse.ArgumentParser(prog="tool-catalog-selection-eval-kit")
    p.add_argument("--size", type=int, default=50); p.add_argument("--degraded", action="store_true")
    p.add_argument("--recorded", default=None)
    a=p.parse_args(argv)
    if a.recorded: print(json.dumps(score_recorded(a.recorded), indent=2)); return 0
    for s in all_selectors(): print(json.dumps(evaluate_selector(s, a.size, a.degraded)))
    return 0
if __name__=="__main__": raise SystemExit(main())
