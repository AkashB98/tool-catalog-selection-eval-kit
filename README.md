# tool-catalog-selection-eval-kit

**As agent tool catalogs grow, can a selector still find the RIGHT tool? A two-stage, stdlib-only eval: stage 1 measures retrieval recall@k as the catalog grows 10 → 50 → 200; stage 2 measures selection accuracy on the shortlist. Pure Python stdlib, offline, synthetic data only.**

Agent frameworks are moving from "stuff every tool into the prompt" to retrieval over large catalogs — Google's Gemini Tool Retrieval preview (launched 2026-11-26) lets a model pick from a large tool catalog instead of carrying every schema in context, and MCP servers keep adding tools. That makes tool *selection* a measurable reliability problem separate from tool *use*: before an agent can call the right tool, something has to surface it. This kit measures that surfacing step — honestly, with lexical stand-in selectors, not an LLM (see Honest limits).

## What it proves

- **Selection fails before retrieval does:** on this fixture set, stage-1 recall@5/@10 stays at 1.00 even at 200 tools for every selector, while stage-2 top-1 accuracy already drops at 50 tools for the name-only selector — the right tool is *in* the shortlist, it just isn't picked first. Near-name distractors, not catalog size alone, do the damage here.
- **Schema quality predicts failure — for the selector that can't read descriptions:** tools flagged by the in-repo schema lint as members of an ambiguous name pair fail at 0.67 for exact-name selection vs 0.00 for non-ambiguous tools. Description-aware selectors (token-overlap, BM25) rescue those same cases in the clean condition — and BM25 loses that rescue when descriptions are degraded.
- **A harness real model picks can reuse:** a recorded-JSONL adapter scores a file of real model picks (`query → picked tool`) with the same top-1 / wrong-tool metrics, so the fixture harness and a live-model run are directly comparable later.

## The two stages (by design — read this before citing the numbers)

An earlier framing — "stuff-all-tools vs retrieve-then-select" context degradation — was cut in review: with stdlib selectors that degradation is an LLM context effect, and claiming to measure it here would be dishonest. So the kit measures only what lexical selectors can actually show:

1. **Stage 1 — retrieval:** recall@5 and recall@10 — does the correct tool make the selector's shortlist as the catalog grows 10 → 50 → 200?
2. **Stage 2 — selection:** top-1 accuracy (and its complement, wrong-tool rate) — does the selector pick the correct tool *first* from its own ranking?

Scope is strictly catalog size + planted near-name distractors + description quality. Nothing else is claimed.

## Fixtures

- **Catalogs:** a fictional SaaS toolset, "Helios" — no real vendor APIs. 10 queries, each with exactly one correct tool (e.g. `send_email`, `create_calendar_event`, `refund_payment`).
- **Sizes:** 10 = the 10 correct tools only. 50 = correct tools + 20 planted distractors + filler. 200 = same core, more filler (`helios_tool_NNN`, generic descriptions).
- **Planted distractor clusters:** near-name tools that share name tokens and description vocabulary with a correct tool — `send_email` vs `send_email_draft` vs `send_email_template` vs `archive_email`; also `upload_file`/`download_file`/`upload_folder`, `create_invoice`/`pay_invoice`, `refund_payment`/`charge_payment`/`refund_request`, and more. Distractors precede core tools in catalog order, and ranking is a stable score sort — so an exact score tie resolves in catalog order. That tie hazard is stated, not hidden.
- **Degraded-descriptions variant:** every description replaced by a vague one-word label (e.g. `Email.`), simulating the one-word schema descriptions real catalogs ship with.

## Selectors (all stdlib, all stand-ins — not LLMs)

| Selector | Signal |
|---|---|
| `exact_name` | Count of tool-name tokens present in the query. Names only — never reads descriptions. |
| `token_overlap` | Jaccard overlap between query tokens and name + description tokens. |
| `bm25` | BM25 (k1=1.5, b=0.75) over name + description, implemented in-repo. |

Plus the **recorded-JSONL adapter** (`harness.score_recorded` / `cli --recorded <file>`): rows of `{"query", "picked_tool", "correct_tool"}` scored for top-1 accuracy and wrong-tool rate. A 3-row sample ships in `data/sample_recorded.jsonl` (score: top-1 0.6667).

## The lint differentiator

`lint.py` is a minimal schema lint (kept deliberately small — the eval is the product): missing description, vague description (<3 words), missing params, and ambiguous name pairs (one name's tokens a subset of another's, or a shared two-token prefix; numbered filler siblings excluded). The harness then reports, per selector × catalog size, the selection-failure rate for queries whose correct tool is lint-flagged ambiguous vs not — testing whether a low lint signal predicts selection failure, the same hypothesis behind the sibling `tool-schema-linter` story.

## Results (real numbers from `python3 run_evals.py`)

10 queries per cell. Stage 1 was flat — recall@5 = recall@10 = **1.00 in every cell**, clean and degraded, all sizes, all selectors. The action is entirely in stage 2:

**Clean descriptions — top-1 accuracy (wrong-tool rate = 1 − top-1)**

| Selector | 10 tools | 50 tools | 200 tools |
|---|---|---|---|
| exact_name | 1.00 | **0.80** | **0.80** |
| token_overlap | 1.00 | 1.00 | 1.00 |
| bm25 | 1.00 | 1.00 | 1.00 |

**Degraded descriptions — top-1 accuracy**

| Selector | 10 tools | 50 tools | 200 tools |
|---|---|---|---|
| exact_name | 1.00 | 0.80 | 0.80 |
| token_overlap | 1.00 | 1.00 | 1.00 |
| bm25 | 1.00 | **0.90** | **0.90** |

**Lint correlation (clean, catalog 50 and 200, lint score 0.95 / 0.9875, 5 ambiguous pairs at size 50):**

| Selector | Failure rate, correct tool ambiguous (3 queries) | Failure rate, non-ambiguous (7 queries) |
|---|---|---|
| exact_name | **0.67** | 0.00 |
| token_overlap | 0.00 | 0.00 |
| bm25 | 0.00 | 0.00 |

Read honestly: exact_name's failures at 50/200 are exactly the score ties against planted near-name distractors (`send_email` losing to a draft/template variant, `create_calendar_event` to a reminder variant) — every one of them a lint-flagged ambiguous tool. Description-aware selectors break those ties correctly while descriptions are informative; degrade the descriptions and BM25 starts losing them too (0.90). Recall never dropping says lexical shortlisting is easy at these sizes with these fixtures — it does **not** say a 200-tool LLM prompt behaves the same way.

Golden evals: 7 deterministic checks (cell completeness, recall monotonicity, BM25 perfect at size 10, degraded ≤ clean for BM25 at 200, lint finds the planted ambiguity, correlation computed, wrong-rate complements accuracy) — all passing, identical across reruns.

## How this differs from sibling kits

- **`tool-schema-linter`** — static linting of tool schemas; it never runs a selection. This kit *contains* a minimal lint, but only as an independent variable: the product is the selection eval, and the lint exists to test whether its flags predict selection failure.
- **`tool-contract-checker`** — schema version diffing: what changed between two versions of a contract. Nothing here diffs versions; catalogs here differ by size, distractors, and description quality, and the output is selection metrics, not a changelog.
- **`agent-readability-audit-kit`** — scores how readable agent-facing material is; it does not score tool descriptions or run retrieval/selection. No overlap: this kit never scores readability.

## POC framing

This is a proof of concept for tool-selection evaluation, built and evaluated entirely on synthetic catalogs:

- **What it is:** a deterministic, offline two-stage eval harness (recall@k, then top-1) over planted-distractor catalogs at three sizes and two description conditions, with a lint-correlation analysis and an adapter for scoring real recorded picks.
- **What it is not:** a benchmark of any real model, MCP server, or the Gemini Tool Retrieval preview itself — none of those are run or measured here. It is a harness shape and a fixture design you can point at a real catalog and real model picks (via the JSONL adapter) as the next step.

## Honest limits

- **Stdlib selectors are stand-ins, not LLMs — plainly:** exact-name, token-overlap, and BM25 show what lexical signal alone does. An LLM selector reads semantics these cannot, and its failure modes (including genuine context degradation at 200 tools) are *not* measured here and are not claimed.
- **Synthetic, planted, small:** 10 queries, one fictional toolset, hand-planted distractors. Perfect scores for token-overlap validate the harness logic on this fixture; they say nothing about messy real catalogs with hundreds of genuinely confusable tools.
- **Recall@k is over the selector's own ranking:** stage 2 picks from the same ranking stage 1 is measured on — that coupling is the design (retrieve-then-select in one ranker), not an independent retriever + reranker pipeline.
- **Tie-breaking is catalog order:** stated above and in `catalog.py`. A production ranker would add a tie-break policy; here the tie hazard is part of what is being exposed.
- No network, no LLM calls, no real tool is ever invoked.

## Run it

```bash
python3 demo.py            # full grid: selector x size x condition + lint summary
python3 run_evals.py       # writes eval_report.json, prints grid + lint correlation + golden checks
python3 -m unittest discover -s tests -v   # 19 tests, stdlib unittest
python3 -m tool_catalog_selection_eval_kit.cli --size 200            # per-selector metrics as JSON
python3 -m tool_catalog_selection_eval_kit.cli --recorded data/sample_recorded.jsonl   # score recorded picks
```

No dependencies beyond Python 3.10+ standard library. All data is synthetic; plug in your own catalog in the same shape (`name` / `description` / `params`) and your own recorded picks in the JSONL shape to eval on your own cases.

## Layout

```
tool_catalog_selection_eval_kit/  catalog, selectors, lint, harness, evals, cli
data/sample_recorded.jsonl        3-row sample for the recorded-picks adapter
tests/test_kit.py                 unittest suite (19 tests)
demo.py  run_evals.py             demo + eval entry points
eval_report.json                  generated by run_evals.py (git-ignored)
```

## License

MIT — see `LICENSE`.
