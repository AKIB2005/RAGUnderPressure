# Retrieval file formats and validation

A retriever reads questions and passages, then returns passage IDs in order of relevance. The validator checks that the files fit together. It does not choose a ranking algorithm or judge relevance.

Use **UTF-8 JSONL**. Write one JSON object per line, without an outer array, blank lines or commas between records. Escape line breaks inside a string as `\n`.

## Passages

This example from the [practice collection](../examples/retrieval/passages-valid.jsonl) cites two pages.

```json
{"passage_id":"sample-002","document_id":"kebo101","text":"Synthetic bridge spanning two adjacent source pages.","source_page_ids":["ncert-bio-v1-C11-BIO-CH01-kebo101-P0001","ncert-bio-v1-C11-BIO-CH01-kebo101-P0002"]}
```

| Field | Required | Rule |
| --- | --- | --- |
| `passage_id` | Yes | Nonblank string, unique across this collection. |
| `document_id` | Yes | A code in the [manifest](../data/manifest.json). |
| `text` | Yes | String with at least one non-whitespace character. No minimum chunk size. |
| `source_page_ids` | Yes | Array of one or two distinct [official Page IDs](page-ids.md) from this document. |
| `physical_page_number` | No | If present, an integer equal to the first cited page's physical position. Omit it if unused. |

Extra fields are allowed. A two-page passage must cite adjacent pages in ascending order. Multiple passages may overlap or cite the same page. Cite a page only when it contributed content. The validator checks the references. You still need to verify the origin of the text.

**Invalid passage.** The next row skips physical page 2. Split the content into separate passages with accurate citations. Adding a third ID would also be invalid.

```json
{"passage_id":"gap","document_id":"kebo101","text":"Invented example.","source_page_ids":["ncert-bio-v1-C11-BIO-CH01-kebo101-P0001","ncert-bio-v1-C11-BIO-CH01-kebo101-P0003"]}
```

## Questions and ranked results

A [practice question](../examples/retrieval/queries.jsonl) contains exactly two fields.

```json
{"question_id":"dev-001","question":"Which synthetic passage mentions leaf cells?"}
```

Rank with the question text. Copy its ID to the result. Keep answer labels and annotation metadata out of retrieval. Both result fields are required.

```jsonl
{"question_id":"dev-001","passage_ids":["sample-002","sample-001"]}
{"question_id":"dev-002","passage_ids":[]}
```

- `question_id` must be a nonblank string and occur at most once in the results file.
- `passage_ids` must be an array of existing passage IDs, best match first. The validator preserves your order. Different passages citing one page still hold separate ranks.
- Return `[]` if nothing matched. A passage may appear in different questions' rankings.

**Invalid ranking.** The same passage appears twice for one question.

```json
{"question_id":"dev-001","passage_ids":["sample-001","sample-001"]}
```

## Run the checks

From the folder containing `scripts/`, try the self-contained example first.

```sh
python scripts/validate_retrieval.py --passages examples/retrieval/passages-valid.jsonl --results examples/retrieval/results-valid.jsonl
```

Expect `Valid passages: 3` and `Valid ranked results: 2`. To see an error on purpose, run either example below. The first cites three pages. The second repeats the same ID at rank 2.

```sh
python scripts/validate_retrieval.py --passages examples/retrieval/passages-invalid.jsonl
python scripts/validate_retrieval.py --passages examples/retrieval/passages-valid.jsonl --results examples/retrieval/results-invalid.jsonl
```

After [extraction](../starter/extraction/README.md), check your own passages. Run the second command once your retriever has written results for **that same collection**.

```sh
python scripts/validate_retrieval.py --passages generated/passages.jsonl
python scripts/validate_retrieval.py --passages generated/passages.jsonl --results generated/results.jsonl
```

Change both paths if you use different files. The optional `--manifest` and `--pages` flags select copies of the official metadata. The validator needs no PDFs.

The validator has no question file to compare against. The [evaluator](evaluation-guide.md) checks that result questions exist, handles missing rankings and looks up each passage's source pages. The `dev-` practice queries have no gold labels. Use the matching synthetic evaluation files to try scoring.
