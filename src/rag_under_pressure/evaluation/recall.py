"""Calculate Method B Page Recall over ranked passages.

K selects passages before their source Page IDs are collected. Gold labels are
used only here, after retrieval results have been produced.
"""

from __future__ import annotations

from ..retrieval.schema import CORPUS_VERSION, ContractError, validate_rankings


class EvaluationError(ValueError):
    """Benchmark labels or evaluation inputs are inconsistent."""


def validate_benchmark(
    questions: list[dict], qrels: list[dict], official_pages: dict[str, dict]
) -> dict[str, dict]:
    """Validate one gold relevance record for every unique benchmark question."""
    if not isinstance(questions, list) or not questions:
        raise EvaluationError("Benchmark questions must be a nonempty list.")
    question_ids: set[str] = set()
    for index, question in enumerate(questions, start=1):
        if not isinstance(question, dict):
            raise EvaluationError(f"Question record {index} must be an object.")
        question_id = question.get("question_id")
        text = question.get("question")
        if not isinstance(question_id, str) or not question_id.strip():
            raise EvaluationError(f"Question record {index} has an invalid question_id.")
        if question_id in question_ids:
            raise EvaluationError(f"Duplicate benchmark question_id {question_id!r}.")
        if not isinstance(text, str) or not text.strip():
            raise EvaluationError(f"Question {question_id!r} has empty question text.")
        question_ids.add(question_id)

    if not isinstance(qrels, list):
        raise EvaluationError("Gold relevance labels must be a list.")
    by_question: dict[str, dict] = {}
    for index, relevance in enumerate(qrels, start=1):
        if not isinstance(relevance, dict):
            raise EvaluationError(f"Gold relevance record {index} must be an object.")
        question_id = relevance.get("question_id")
        if not isinstance(question_id, str) or question_id not in question_ids:
            raise EvaluationError(f"Gold relevance record {index} has unknown question_id {question_id!r}.")
        if question_id in by_question:
            raise EvaluationError(f"Duplicate gold relevance record for question_id {question_id!r}.")
        answerable = relevance.get("answerable")
        gold = relevance.get("relevant_page_ids")
        if type(answerable) is not bool:
            raise EvaluationError(f"Gold relevance record for {question_id!r} needs boolean answerable.")
        if not isinstance(gold, list):
            raise EvaluationError(f"Gold relevance record for {question_id!r} needs a relevant_page_ids list.")
        seen_gold: set[str] = set()
        for page_id in gold:
            if not isinstance(page_id, str) or page_id not in official_pages:
                raise EvaluationError(f"Question {question_id!r} has unknown official Page ID {page_id!r}.")
            if page_id in seen_gold:
                raise EvaluationError(f"Question {question_id!r} repeats gold Page ID {page_id!r}.")
            seen_gold.add(page_id)
        if answerable and not gold:
            raise EvaluationError(f"Answerable question {question_id!r} needs at least one gold Page ID.")
        if not answerable and gold:
            raise EvaluationError(f"Unanswerable question {question_id!r} must have no gold Page IDs.")
        by_question[question_id] = relevance

    missing = question_ids - by_question.keys()
    if missing:
        raise EvaluationError(f"Missing gold relevance record for question_id {sorted(missing)[0]!r}.")
    if not any(item["answerable"] for item in by_question.values()):
        raise EvaluationError("Benchmark needs at least one answerable question for Page Recall.")
    return by_question


def evaluate_recall(
    questions: list[dict],
    qrels_by_id: dict[str, dict],
    passages_by_id: dict[str, dict],
    rankings: list[dict],
    *,
    ks: tuple[int, ...] = (1, 3, 5, 10),
    benchmark_version: str = "synthetic-v1",
) -> dict:
    """Score all answerable questions; absent rankings receive zero recall."""
    k_values = list(ks)
    if not k_values or any(type(k) is not int or k < 1 for k in k_values) or len(set(k_values)) != len(k_values):
        raise EvaluationError("K values must be distinct positive integers.")
    if not isinstance(benchmark_version, str) or not benchmark_version.strip():
        raise EvaluationError("benchmark_version must be a nonempty string.")
    question_ids = [question["question_id"] for question in questions]
    if set(question_ids) != set(qrels_by_id):
        raise EvaluationError("Gold relevance records must match the benchmark questions exactly.")
    try:
        validate_rankings(rankings, passages_by_id)
    except ContractError as exc:
        raise EvaluationError(str(exc)) from exc
    by_question = {result["question_id"]: result for result in rankings}
    unknown_results = by_question.keys() - set(question_ids)
    if unknown_results:
        raise EvaluationError(f"Ranked result has unknown benchmark question_id {sorted(unknown_results)[0]!r}.")

    answerable_count = 0
    unanswerable_count = 0
    missing_count = 0
    totals = {str(k): 0.0 for k in k_values}
    per_question: list[dict] = []
    for question_id in question_ids:
        gold_record = qrels_by_id[question_id]
        present = question_id in by_question
        if not present:
            missing_count += 1
        if not gold_record["answerable"]:
            unanswerable_count += 1
            per_question.append({
                "question_id": question_id,
                "answerable": False,
                "retrieval_result_present": present,
                "page_recall": {str(k): None for k in k_values},
            })
            continue

        answerable_count += 1
        gold_pages = set(gold_record["relevant_page_ids"])
        ranked_ids = by_question[question_id]["passage_ids"] if present else []
        recall_at_k: dict[str, float] = {}
        for k in k_values:
            # Slice passages first. Repeated source pages do not change K.
            covered_pages = {
                page_id
                for passage_id in ranked_ids[:k]
                for page_id in passages_by_id[passage_id]["source_page_ids"]
            }
            score = len(gold_pages & covered_pages) / len(gold_pages)
            recall_at_k[str(k)] = score
            totals[str(k)] += score
        per_question.append({
            "question_id": question_id,
            "answerable": True,
            "retrieval_result_present": present,
            "page_recall": recall_at_k,
        })

    if answerable_count == 0:
        raise EvaluationError("Benchmark needs at least one answerable question for Page Recall.")
    return {
        "corpus_version": CORPUS_VERSION,
        "benchmark_version": benchmark_version,
        "k_values": k_values,
        "answerable_questions": answerable_count,
        "unanswerable_questions_excluded": unanswerable_count,
        "missing_retrieval_results": missing_count,
        "overall_page_recall": {key: value / answerable_count for key, value in totals.items()},
        "per_question": per_question,
    }
