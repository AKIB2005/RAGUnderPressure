"""Validate benchmark and ranked passages, then report Method B Page Recall."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.rag_under_pressure.evaluation.recall import (  # noqa: E402
    EvaluationError,
    evaluate_recall,
    validate_benchmark,
)
from src.rag_under_pressure.output import check_output  # noqa: E402
from src.rag_under_pressure.retrieval.schema import (  # noqa: E402
    ContractError,
    load_jsonl,
    load_official_metadata,
    validate_passages,
    validate_rankings,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--questions", type=Path, required=True, help="Benchmark question JSONL")
    parser.add_argument("--qrels", type=Path, required=True, help="Gold relevance JSONL")
    parser.add_argument("--passages", type=Path, required=True, help="Contributor passage JSONL")
    parser.add_argument("--results", type=Path, required=True, help="Ranked retrieval result JSONL")
    parser.add_argument("--manifest", type=Path, default=ROOT / "data" / "manifest.json")
    parser.add_argument("--pages", type=Path, default=ROOT / "data" / "pages.jsonl")
    parser.add_argument("--benchmark-version", required=True, help="Explicit benchmark version label")
    parser.add_argument("--k", type=int, nargs="+", default=[1, 3, 5, 10], help="Distinct positive passage cutoffs")
    parser.add_argument("--json-output", type=Path, help="Optional JSON report path, preferably under generated/")
    args = parser.parse_args(argv)
    if args.json_output is not None:
        inputs = (args.questions, args.qrels, args.passages, args.results, args.manifest, args.pages)
        try:
            args.json_output = check_output(ROOT, args.json_output, *inputs)
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
    try:
        documents, pages = load_official_metadata(args.manifest, args.pages)
        questions = load_jsonl(args.questions)
        qrels = validate_benchmark(questions, load_jsonl(args.qrels), pages)
        passages = validate_passages(load_jsonl(args.passages), documents, pages)
        rankings = validate_rankings(load_jsonl(args.results), passages)
        report = evaluate_recall(
            questions, qrels, passages, rankings,
            ks=tuple(args.k), benchmark_version=args.benchmark_version,
        )
        if args.json_output is not None:
            args.json_output.parent.mkdir(parents=True, exist_ok=True)
            args.json_output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (ContractError, EvaluationError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Corpus version: {report['corpus_version']}")
    print(f"Benchmark version: {report['benchmark_version']}")
    print(f"Answerable questions evaluated: {report['answerable_questions']}")
    print(f"Unanswerable questions excluded: {report['unanswerable_questions_excluded']}")
    print(f"Missing retrieval results: {report['missing_retrieval_results']}")
    for k, score in report["overall_page_recall"].items():
        print(f"Page Recall@{k}: {score:.4f}")
    print("Per-question Page Recall:")
    for item in report["per_question"]:
        scores = (
            "excluded (unanswerable)" if not item["answerable"] else
            ", ".join(f"@{k}={score:.4f}" for k, score in item["page_recall"].items())
        )
        print(f"  {item['question_id']}: {scores}")
    if args.json_output is not None:
        print(f"JSON report: {args.json_output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
