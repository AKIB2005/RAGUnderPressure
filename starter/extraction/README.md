# Extract text from the NCERT PDFs

Use the Python environment and dataset from the Starter Pack tutorial. Run commands in the folder containing `scripts/`. This guide covers the extractor, its inputs and what to preserve when changing it.

## Try one chapter

```sh
python scripts/extract_pages.py --document-id kebo108 --output generated/chapter-08.jsonl
```

This checks the public metadata and reads only the selected PDF. For the supplied Chapter 8 file, expect 19 passages. Inspect the first and last rows alongside the PDF, then extract all 32 chapters.

```sh
python scripts/extract_pages.py
```

## Inputs and command options

Run `python scripts/extract_pages.py --help` for usage. All five options are optional.

| Option | Default | Purpose |
| --- | --- | --- |
| `--dataset-root` | `NCERT_RAG_DATA/` | Folder containing both class directories. If you move it, keep its name consistent with the first component of each manifest path. |
| `--manifest` | [data/manifest.json](../../data/manifest.json) | Public chapter metadata, file paths, page counts and SHA-256 checksums. The inventory inside the download has a different format. |
| `--pages` | [data/pages.jsonl](../../data/pages.jsonl) | Complete official page registry for the manifest, even for a single chapter. |
| `--document-id` | All chapters | Exact manifest code, such as `kebo108`. |
| `--output` | `generated/passages.jsonl` | Destination for UTF-8 JSONL. Parent directories are created automatically. |

Use a different output for each experiment. **A successful run replaces the destination**, including when you select only one chapter. Keep output outside the PDF folder and away from inputs. If a run fails, check the error before using an older output file.

## What the extractor does

1. It validates the public manifest and registry. For each selected PDF it checks the file location, checksum, readability and physical page count.
2. PyMuPDF visits pages in PDF order. The extractor converts the first page's index of 0 to physical position 1. It strips outer whitespace from the text layer.
3. For nonempty text it copies the published [Page ID](../../docs/page-ids.md) for that document and position. For an empty page it prints `No extractable text` with the Page ID and continues without renumbering.
4. It writes one object per text-bearing page in manifest and physical page order. With the supplied files, the full run inspects 480 pages and writes 480 passages.

## Output and customization

Here is a single record with invented text.

```json
{"passage_id":"passage-ncert-bio-v1-C11-BIO-CH08-kebo108-P0001-001","document_id":"kebo108","physical_page_number":1,"text":"Illustrative page text.","source_page_ids":["ncert-bio-v1-C11-BIO-CH08-kebo108-P0001"]}
```

The extractor always supplies these five fields. `passage_id` identifies the output record. The combination of `document_id` and `physical_page_number` locates the source. The baseline's `source_page_ids` contains one registry ID for the page that supplied `text`.

**Changing chunk boundaries?** Start with the JSONL file. Keep each source ID with its text while splitting or overlapping chunks. If cleaning removes all content from one side of a page boundary, keep only the contributing page's ID. Give each chunk a unique ID and [validate the new file](../../docs/retrieval-contract.md).

**Changing how text is read?** In your own copy, inspect `extract_documents` in [pdf.py](../../src/rag_under_pressure/extraction/pdf.py). Preserve its source checks and page lookup. Compare the same pages before and after each change, especially pages with columns, tables or diagrams.

The baseline performs no OCR. An image-only page can yield no passage. Even a nonempty page can lose figure labels, table structure or mathematical notation, or return text in the wrong order. Check the actual PDF before relying on the extracted text.
