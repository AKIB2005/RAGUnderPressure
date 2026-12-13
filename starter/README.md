# RAG Under Pressure · Contributor Starter Pack

**First run:** Try the validator and evaluator with invented examples. Then extract a chapter, process the full collection and connect your own search code. All paths below start at the folder containing `scripts/`.

## 1. What you will build

A *passage* is a piece of text you can search. A *retriever* takes a question and puts the most useful passages first. **You write the retriever.** The Starter Pack supplies three tools around it.

| Tool | What it does |
| --- | --- |
| Text extractor | Reads each PDF's text layer and attaches the original source Page ID to each passage. |
| Retrieval validator | Checks your passage file alone or together with ranked results. |
| Page Recall evaluator | Measures how many labeled source pages appear in the first K retrieved passages. |

```text
NCERT PDFs → extractor → passages.jsonl → validate passages
                              ↓
Questions ───────────→ your retriever → ranked passage IDs
                                                ↓
                     passages + results → validate results
                                                ↓
              questions + gold labels → evaluator → report
```

**JSONL** means one complete JSON object per line in a UTF-8 text file. Do not wrap the file in an array, put commas between rows or add blank lines.

## 2. What you need

- Python **3.12.10**, including `venv` for a separate environment and `pip` for installing packages.
- A terminal such as PowerShell on Windows or bash/zsh on Linux and macOS. Run one command at a time.
- Internet access for downloads. The starter utilities run locally on a CPU. You need no GPU, model download or API key.
- Use Git to clone the project and GitHub to submit your report.

## 3. Open the Starter Pack

The Starter Pack is part of the project. Clone the repository or your fork, then open a terminal in the project root. If you already have the project, use your existing copy.

Run `Get-ChildItem` in PowerShell or `ls` in bash/zsh. You should see `README.md`, `data/`, `docs/`, `examples/`, `scripts/`, `src/` and `starter/` together. Run all commands here, even when reading this guide inside `starter/`.

## 4. Prepare Python

**Windows PowerShell**

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux or macOS**

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
```

Check for `Python 3.12.10` before creating the environment. Create it once and repeat the activation command in each new terminal. If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` in place of `python` in the remaining commands.

**All platforms** — the next check needs only Python. You can also jump to step 11 without installing packages or downloading PDFs.

```sh
python scripts/validate_retrieval.py --passages examples/retrieval/passages-valid.jsonl --results examples/retrieval/results-valid.jsonl
```

Expect `Valid passages: 3` and `Valid ranked results: 2`. To read PDFs, install the single pinned dependency and check that the active Python can import it.

```sh
python -m pip install -r starter/requirements.txt
python -m pip check
python -c "import pymupdf; print(pymupdf.__version__)"
```

In a clean environment, expect `No broken requirements found.` and `1.28.2`.

## 5. Download the NCERT Biology PDFs

Open the project dataset on Google Drive.

<https://drive.google.com/drive/folders/1sBtIGsp5S-QEmpFrGldIeYEYgLQHDP06?usp=sharing>

1. Download the whole `NCERT_RAG_DATA` folder, including both classes and the original manifest. The PDFs are separate from the Starter Pack.
2. Extract the download. Move the folder containing `Class_11` and `Class_12` next to `scripts/`. Avoid nesting two folders called `NCERT_RAG_DATA`.
3. Check the layout below. Only two of the 32 PDFs are shown. Keep the names and original PDF bytes unchanged.

```text
RAGunderPressure/
├── scripts/
├── data/
│   ├── manifest.json
│   └── pages.jsonl
└── NCERT_RAG_DATA/
    ├── manifest.json
    ├── Class_11/Biology/Cell- The Unit of Life.pdf
    └── Class_12/Biology/Sexual Reproduction in Flowering Plants.pdf
```

The extractor reads paths and checksums from `data/manifest.json` and official Page IDs from `data/pages.jsonl`. Leave the downloaded manifest inside the dataset folder. Keep PDFs and generated textbook text out of Git.

## 6. Extract a chapter, then the collection

Test the folder layout with Class 11, Chapter 8. The document ID comes from the public manifest.

```sh
python scripts/extract_pages.py --document-id kebo108 --output generated/chapter-08.jsonl
```

Expect **1 document, 19 pages and 19 passages**. Open `generated/chapter-08.jsonl` in a text editor. A row looks like this, with invented text here.

```json
{"passage_id":"passage-ncert-bio-v1-C11-BIO-CH08-kebo108-P0001-001","document_id":"kebo108","physical_page_number":1,"text":"An illustrative passage.","source_page_ids":["ncert-bio-v1-C11-BIO-CH08-kebo108-P0001"]}
```

| Field | How to use it |
| --- | --- |
| `passage_id` | Unique name for this searchable chunk. Return this string in rankings. |
| `document_id` | Identifies the chapter PDF in the public manifest. |
| `physical_page_number` | One-based position in the file. The extractor includes this extra field. |
| `text` | Content your retriever searches. |
| `source_page_ids` | Official IDs of pages that supplied the content. The evaluator reads these from the passage. |

Now run the full extractor.

```sh
python scripts/extract_pages.py
```

With the supplied files and pinned reader, expect the following summary and an output path ending in `generated/passages.jsonl`.

```text
Documents processed: 32
Physical PDF pages inspected: 480
Pages with extractable text: 480
Pages without extractable text: 0
Passages written: 480
Extraction failures: 0
```

Rerunning **replaces** the chosen output. Use `--output` to keep experiments separate, especially when extracting just one chapter. The baseline writes one passage per page with text. It skips and reports pages without text, performs no OCR and may miss labels in diagrams or mix up reading order.

## 7. Experiment with chunks

A chunk is a passage you choose to index. Start with the page-sized baseline. Try cleaning line breaks, checking extraction order against the PDF, splitting sentences or paragraphs, adjusting chunk size or overlapping neighboring chunks. Save experiments in a separate file such as `generated/chunks.jsonl`.

Give each chunk a new unique passage ID. Keep **one or two official Page IDs** for the pages that actually contributed content. Two pages must be adjacent, in source order and in the same PDF. Overlapping chunks can share Page IDs. There is no minimum length beyond nonblank text. See `starter/extraction/README.md` and `docs/page-ids.md` for details.

## 8. Connect your retriever

In your own repository, create a file such as `retrieve.py` beside `scripts/`. Give it a passage collection and a question. Decide how to rank passages using the question text. Copy the question ID into the output so the evaluator can match it later.

For a small practice set, pair `examples/retrieval/queries.jsonl` with `examples/retrieval/passages-valid.jsonl`. Here is one query.

```json
{"question_id":"dev-001","question":"Which synthetic passage mentions leaf cells?"}
```

Your code should return an ordered list of passage IDs for each query. Step 10 shows the file format. **Never rank using gold labels, answer locations or question IDs.** The practice queries test the interface and have no gold labels.

## 9. Check passages before ranking

```sh
python scripts/validate_retrieval.py --passages generated/passages.jsonl
```

Expect `Valid passages: 480` for the full baseline. For custom chunks, change the path after `--passages`. The validator checks required fields, unique IDs and page references. Compare samples with the original PDF yourself to confirm the text came from the cited pages.

If you see `ERROR:`, fix the named record and rerun. For example, an unknown document ID needs the manifest's code. An unknown Page ID needs a registry lookup. Drop blank chunks, give duplicate passages separate IDs and split any chunk citing three pages or two nonadjacent pages. See `docs/retrieval-contract.md` for examples.

## 10. Check ranked results

Save one row per query. These illustrative rows use the practice set's IDs.

```jsonl
{"question_id":"dev-001","passage_ids":["sample-002","sample-001"]}
{"question_id":"dev-002","passage_ids":[]}
```

The first ID is ranked highest. Every ID must exist in your passage file. Never repeat a passage ID in one ranking. Distinct chunks from the same page are fine. An empty list means your retriever returned nothing.

Step 4 checked the bundled practice files together. Once **your code** has ranked the extracted collection and written `generated/results.jsonl`, run

```sh
python scripts/validate_retrieval.py --passages generated/passages.jsonl --results generated/results.jsonl
```

Use the same passage file you ranked. The example IDs beginning with `sample-` will fail against the extracted collection. If you haven't written your retriever yet, continue with the supplied evaluation example.

## 11. Run the synthetic evaluation

Use all four files from `examples/evaluation/` together. This set has its own IDs.

| File | Purpose |
| --- | --- |
| `questions.jsonl` | The questions and their IDs. |
| `passages.jsonl` | Invented passages with official source Page IDs. |
| `results.jsonl` | Fixed rankings linking each returned question ID to passage IDs. |
| `qrels.jsonl` | Gold labels listing which questions are answerable and which Page IDs count. Use only after ranking. |

```sh
python scripts/evaluate_retrieval.py --questions examples/evaluation/questions.jsonl --qrels examples/evaluation/qrels.jsonl --passages examples/evaluation/passages.jsonl --results examples/evaluation/results.jsonl --benchmark-version synthetic-v1
```

| Metric | Expected |
| --- | ---: |
| Page Recall@1 | 0.3750 |
| Page Recall@3 | 0.5000 |
| Page Recall@5 | 0.5000 |
| Page Recall@10 | 0.5000 |

The evaluator takes the first K passages, looks up their source pages and measures the fraction of labeled pages found. It averages over four answerable questions and excludes one unsupported question. **These are synthetic test scores. They do not measure a real retriever or answer accuracy.** See `docs/evaluation-guide.md` for the arithmetic.

## 12. Evaluate your own output

For a practice run, rank `examples/evaluation/passages.jsonl` for the questions in `examples/evaluation/questions.jsonl`. Save the rankings as `generated/practice-results.jsonl`. In step 11, change only `--results` to that path.

For the [60-question Biology benchmark](../benchmarks/README.md), give your retriever `benchmarks/text/v1/questions.jsonl` and `generated/passages.jsonl`. Write fresh rankings to `generated/results.jsonl` and validate them as in step 10. Keep `metadata.jsonl` and `qrels.jsonl` out of retrieval.

Once the rankings are saved, run

```sh
python scripts/evaluate_retrieval.py --questions benchmarks/text/v1/questions.jsonl --qrels benchmarks/text/v1/qrels.jsonl --passages generated/passages.jsonl --results generated/results.jsonl --benchmark-version text-v1 --json-output generated/text-v1-report.json
```

Open `generated/text-v1-report.json` and compare `overall_page_recall` with `per_question`. The evaluator scores 50 answerable questions and excludes 10 unsupported ones. Your numbers depend on your own rankings.

## 13. Troubleshooting

| Symptom | Likely cause and fix |
| --- | --- |
| Python cannot open `scripts/…` | Wrong working directory. Open the folder containing `scripts/`, `data/` and `examples/`. |
| Wrong Python version | Check the interpreter before creating the environment. Create a fresh environment using Python 3.12.10. |
| `ModuleNotFoundError: No module named 'pymupdf'` | The active Python lacks the PDF reader. Activate the environment and repeat step 4. |
| Missing PDF | Check the exact path in the error and restore the file from the dataset download. |
| Every chapter is missing | Check for an extra directory between `NCERT_RAG_DATA/` and the two class folders. |
| SHA-256 differs | The file has changed or is from another edition. Restore the original bytes. Keep the public manifest unchanged. |
| Invalid Page ID | Look up the physical PDF position in `data/pages.jsonl`. Printed numbers may differ. |
| Duplicate passage ID | Assign every chunk its own ID, including overlapping ones. Regenerate rankings afterward. |
| Unknown ranked passage ID | The rankings and passage file disagree. Check for mixed examples or stale results. |
| Empty extracted text | Check the reported page in a PDF viewer. Image-only content needs separate handling. Never invent text or shift later Page IDs. |
| Missing retrieval results | Compare question IDs. Write one record per query, including `[]` for no hits. Missing and empty answerable results both score zero. |
| Zero Recall | Confirm that questions, results and labels belong together. After ranking, inspect which pages the top passages cite. |
