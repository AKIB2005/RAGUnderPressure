# NCERT Biology text benchmark · text-v1

Use the three files in [text/v1/](text/v1/) with the `ncert-bio-v1` corpus. For a quick check before running your own retriever, try the [synthetic evaluation files](../examples/evaluation/).

The benchmark covers all 32 chapters. Of 60 questions, 50 are answerable and 10 are unsupported by the corpus. There are 76 scored Page ID assignments across the answerable questions. Seventeen questions have alternative scored pages.

## Keep ranking and evaluation separate

Each file uses UTF-8 JSONL, one object per line. Match records by `question_id`, regardless of file order.

| File | Fields | Purpose |
| --- | --- | --- |
| [questions.jsonl](text/v1/questions.jsonl) | `question_id`, `question` only | Query input. Rank with the text and copy the ID into the result. |
| [metadata.jsonl](text/v1/metadata.jsonl) | `question_id`, `class`, `chapter_number`, `difficulty` | Analyze results by topic or difficulty after ranking. |
| [qrels.jsonl](text/v1/qrels.jsonl) | `question_id`, `answerable`, `relevant_page_ids`, optional evidence annotations | Gold labels for scoring completed rankings. |

Give your retriever only the questions and your passage collection. Keep metadata, labels and annotations out of ranking. Do not build a lookup from question IDs to answer locations. Once you have saved your [ranked results](../docs/retrieval-contract.md), follow the [evaluation guide](../docs/evaluation-guide.md) to score them.

## Annotation policy

An answerable question needs at least one distinct [official Page ID](../docs/page-ids.md). Each scored page must provide sufficient extracted text on its own, allowing a short inference from stated premises. A topical mention alone is insufficient. For an unsupported question, set `answerable` to `false` and `relevant_page_ids` to `[]`.

- **Alternatives.** When several pages independently suffice, each appears once in `relevant_page_ids`. The benchmark records `evidence_requirement` as `alternatives` and one singleton list per scored page in `acceptable_alternative_evidence_sets`.
- **Joint evidence.** Each group in `combined_evidence_sets` describes two or more pages that support the answer together. Their inclusion here adds no scored pages and does not change the passage size limit.
- **Visual evidence.** `visual_evidence_page_ids` records support in artwork. These annotations alone add no scored pages.

Method B uses only `relevant_page_ids` for scoring. Recovering one of two independent alternatives earns half credit. Page Recall does not determine OpenCode contribution points.
