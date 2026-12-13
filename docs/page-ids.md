# Canonical Page IDs

A **Page ID** is the project's permanent name for one physical page in one chapter PDF of `ncert-bio-v1`. It lets two contributors compare results even if one splits a page into ten passages and the other keeps it whole.

## Find the right page

Suppose you open *Cell: The Unit of Life*. In the [manifest](../data/manifest.json), its document ID is `kebo108`. The first record for that document in the [page registry](../data/pages.jsonl) is

```json
{"page_id":"ncert-bio-v1-C11-BIO-CH08-kebo108-P0001","document_id":"kebo108","physical_page_number":1}
```

| Part | Meaning |
| --- | --- |
| `ncert-bio-v1` | Corpus version |
| `C11-BIO-CH08` | Class 11, Biology, Chapter 8 |
| `kebo108` | Document ID joining the registry to the manifest |
| `P0001` | First page in this PDF file |

Count from **1 at the start of each PDF**. A PDF library may start indexing at 0. A printed page number may continue from an earlier chapter. Neither value replaces the physical position. Blank and image-only pages still occupy their positions in the registry.

## Preserve provenance when chunking

1. Identify the exact PDF using the manifest. Look up each contributing page by its pair of `document_id` and `physical_page_number`.
2. Copy the published `page_id` into the passage's `source_page_ids`. Never construct one from a filename or a printed number. A changed PDF may put different material at the same position.
3. Give every chunk a unique `passage_id`. Two overlapping chunks from page 1 both cite page 1. A chunk spanning pages 1 and 2 cites both IDs in ascending order if both contributed text.
4. Cite **one or two adjacent physical pages from one document**. Split a chunk that would cross three pages or a chapter boundary. There is no minimum passage length beyond nonblank text.

The [validator](retrieval-contract.md) checks the identifiers and their relationships. Compare sample passages with the PDF to verify that the cited pages actually supply the content. A valid citation alone cannot establish that a passage answers a question.

If a registry entry appears missing, check the PDF version and report the mismatch. Leave the official files unchanged.
