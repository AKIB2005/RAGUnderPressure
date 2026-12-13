# Evaluate retrieval with Page Recall@K

Page Recall asks **how much of the labeled page set did the first K passages cover?** You can try the evaluator without PDFs, an installed PDF reader or a working retriever.

## 1. Run the synthetic example

From the folder containing `scripts/`, run

```sh
python scripts/evaluate_retrieval.py --questions examples/evaluation/questions.jsonl --qrels examples/evaluation/qrels.jsonl --passages examples/evaluation/passages.jsonl --results examples/evaluation/results.jsonl --benchmark-version synthetic-v1 --json-output generated/evaluation-report.json
```

This prints the scores and saves a JSON report. Omit `--json-output generated/evaluation-report.json` for terminal output only.

```text
Answerable questions evaluated: 4
Unanswerable questions excluded: 1
Missing retrieval results: 1
Page Recall@1: 0.3750
Page Recall@3: 0.5000
Page Recall@5: 0.5000
Page Recall@10: 0.5000
```

These scores come from **fixed synthetic rankings**. They check how scoring works. They say nothing about the performance of a real search system.

## 2. Trace the inputs

| Flag | What the evaluator reads |
| --- | --- |
| [`--questions`](../examples/evaluation/questions.jsonl) | Unique question IDs and question text. This defines which questions are evaluated, even if a result is missing. |
| [`--qrels`](../examples/evaluation/qrels.jsonl) | One gold relevance record per question. It gives a boolean `answerable` and a list of distinct `relevant_page_ids`. |
| [`--passages`](../examples/evaluation/passages.jsonl) | Each passage ID and the official `source_page_ids` attached to its text. |
| [`--results`](../examples/evaluation/results.jsonl) | Ranked passage IDs for each returned question. |
| `--benchmark-version` | Required label for this set, here `synthetic-v1`. It does not select or download files. |

Generate rankings using only question text and your passage collection. **Never use qrels to generate rankings.** The evaluator joins questions, labels and results by `question_id`, then looks up the listed passage IDs. File order across these inputs does not matter. Order **inside** each ranking matters.

## 3. Work through Method B

**K counts passages.** The four default cutoffs use the first 1, 3, 5 and 10 ranked passages. If a ranking is shorter, use all available passages.

1. For each answerable question, take the first K passage IDs in order.
2. Look up their source Page IDs and collect each distinct page once.
3. Count how many of those pages occur in the question's gold list.
4. Divide that count by the total number of gold pages for this question.
5. Average the resulting fractions across all answerable questions. Each question has equal weight.

### Why the first question improves at rank 3

For `synthetic-q1`, the gold pages are 1 and 2 of the same PDF. The table abbreviates the full Page IDs for readability.

| Rank | Passage | Pages cited | Unique pages so far | Recall at this rank |
| ---: | --- | --- | --- | ---: |
| 1 | `synthetic-p1` | 1 | 1 | 1/2 = 0.5 |
| 2 | `synthetic-p1-overlap` | 1 | 1 | 1/2 = 0.5 |
| 3 | `synthetic-p2-p3` | 2, 3 | 1, 2, 3 | 2/2 = 1.0 |

The second passage uses a rank but adds no page. The third recovers page 2. Page 3 gives no extra credit. This is why overlapping chunks can change the score even when they preserve all the original text.

For `synthetic-q2`, the first passage cites both gold pages, so Recall@1 is 1. The third question has an empty list and the fourth has no result row. Both earn zero. The fifth is unsupported and excluded.

- At 1, the average is `(0.5 + 1 + 0 + 0) / 4 = 0.375`.
- At 3, the average is `(1 + 1 + 0 + 0) / 4 = 0.500`. No later passage adds a gold page, so 5 and 10 give the same result.

## 4. Read the JSON report

Open `generated/evaluation-report.json`. The top-level `corpus_version`, `benchmark_version` and `k_values` identify the run. The `overall_page_recall` object should contain

```json
{"1":0.375,"3":0.5,"5":0.5,"10":0.5}
```

Inspect `per_question` for individual scores. An empty ranking has `retrieval_result_present` set to `true`. A missing row has it set to `false`. The `missing_retrieval_results` count includes every absent row, even for unsupported questions. Unsupported questions have `null` scores and no gold pages.

## 5. Score your own results

1. Rank [these synthetic questions](../examples/evaluation/questions.jsonl) against [these passages](../examples/evaluation/passages.jsonl). Write `generated/results.jsonl` using the [retrieval contract](retrieval-contract.md).
2. Repeat step 1's command with `--results generated/results.jsonl`. Use a new report filename to preserve earlier runs. If you change the passage collection, change `--passages` and produce new rankings against that exact file.

### Run the NCERT Biology benchmark

Rank the [60 text-v1 questions](../benchmarks/text/v1/questions.jsonl) against your actual passages. Save fresh results in `generated/results.jsonl`. Do not supply metadata or qrels to the retriever. Run these commands from the repository root, using the same passage file you ranked.

```sh
python scripts/validate_retrieval.py --passages generated/passages.jsonl --results generated/results.jsonl
python scripts/evaluate_retrieval.py --questions benchmarks/text/v1/questions.jsonl --qrels benchmarks/text/v1/qrels.jsonl --passages generated/passages.jsonl --results generated/results.jsonl --benchmark-version text-v1 --json-output generated/text-v1-report.json
```

Expect 50 answerable questions and 10 excluded questions. For a complete run, check that `missing_retrieval_results` is zero. Use the [benchmark metadata](../benchmarks/README.md) after scoring to compare performance across chapters or difficulty levels.

Use `--k 1 2 3` to explore the worked example at rank 2. Cutoffs must be distinct positive integers. The optional `--manifest` and `--pages` flags locate the public metadata if moved. Unknown question, passage or page IDs are errors. Check that all four files belong to the same experiment.

## What the metric leaves out

Only the flat `relevant_page_ids` list counts. Retrieving one of two independently sufficient gold pages earns 0.5 even if either page fully answers the question. Separate joint and visual evidence annotations add no credit by themselves.

A retrieved chunk can cite the correct page but omit the sentence that answers the question. Inspect the text and its provenance before drawing conclusions about answer quality. Page Recall measures page coverage. It is for learning and showcasing retrieval performance and has **no effect on OpenCode contribution points**.
