import json, pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from tool_catalog_selection_eval_kit.catalog import build_catalog, queries
from tool_catalog_selection_eval_kit.selectors import ExactNameSelector, TokenOverlapSelector, BM25Selector, all_selectors
from tool_catalog_selection_eval_kit.lint import lint_catalog, lint_tool, ambiguous_pairs
from tool_catalog_selection_eval_kit.harness import evaluate_selector, score_recorded
from tool_catalog_selection_eval_kit.evals import evaluate
ROOT = pathlib.Path(__file__).parent.parent
class CatalogTests(unittest.TestCase):
    def test_sizes(self):
        for sz in (10,50,200): self.assertEqual(len(build_catalog(sz)), sz)
    def test_invalid_size(self):
        with self.assertRaises(ValueError): build_catalog(99)
    def test_all_correct_tools_present(self):
        names={t["name"] for t in build_catalog(200)}
        for q in queries(): self.assertIn(q["correct_tool"], names)
    def test_distractors_only_at_50_plus(self):
        names10={t["name"] for t in build_catalog(10)}
        self.assertNotIn("send_email_draft", names10)
        self.assertIn("send_email_draft", {t["name"] for t in build_catalog(50)})
    def test_degraded_descriptions_are_short(self):
        for t in build_catalog(50, degraded=True): self.assertLessEqual(len(t["description"].split()), 2)
    def test_queries_have_unique_correct_tools(self):
        qs=queries(); self.assertEqual(len({q["correct_tool"] for q in qs}), len(qs))
class SelectorTests(unittest.TestCase):
    def test_rank_returns_full_catalog(self):
        cat=build_catalog(50)
        for s in all_selectors(): self.assertEqual(len(s.rank(queries()[0]["query"], cat)), 50)
    def test_bm25_small_catalog_top1(self):
        r=evaluate_selector(BM25Selector(), 10); self.assertEqual(r["top1_accuracy"], 1.0)
    def test_recall_monotonic(self):
        for s in all_selectors():
            r=evaluate_selector(s, 200); self.assertGreaterEqual(r["recall_at_10"], r["recall_at_5"])
    def test_exact_name_deterministic(self):
        cat=build_catalog(50); s=ExactNameSelector()
        self.assertEqual(s.rank("Send an email", cat), s.rank("Send an email", cat))
class LintTests(unittest.TestCase):
    def test_missing_description(self): self.assertIn("missing_description", lint_tool({"name":"x","description":"","params":["a"]}))
    def test_missing_params(self): self.assertIn("missing_params", lint_tool({"name":"x","description":"Does a useful thing here","params":[]}))
    def test_vague_description(self): self.assertIn("vague_description", lint_tool({"name":"x","description":"Email.","params":["a"]}))
    def test_ambiguous_pairs_found(self): self.assertTrue(ambiguous_pairs(build_catalog(50)))
    def test_lint_score_range(self):
        sc=lint_catalog(build_catalog(200))["lint_score"]; self.assertTrue(0<=sc<=1)
class HarnessTests(unittest.TestCase):
    def test_wrong_rate_complements(self):
        r=evaluate_selector(TokenOverlapSelector(), 50); self.assertAlmostEqual(r["wrong_tool_rate"], 1-r["top1_accuracy"])
    def test_recorded_adapter(self):
        out=score_recorded(ROOT/"data/sample_recorded.jsonl"); self.assertEqual(out["n"],3); self.assertAlmostEqual(out["top1_accuracy"], round(2/3,4))
    def test_golden_evals_pass(self):
        rep=evaluate(); self.assertTrue(rep["all_passed"], rep["checks"])
    def test_evals_deterministic(self):
        self.assertEqual(evaluate()["results"], evaluate()["results"])
if __name__=="__main__": unittest.main()
