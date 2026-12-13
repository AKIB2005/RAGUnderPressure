# NCERT Biology dataset

[Download the project dataset from Google Drive](https://drive.google.com/drive/folders/1sBtIGsp5S-QEmpFrGldIeYEYgLQHDP06?usp=sharing)

The `ncert-bio-v1` collection has 19 Class 11 chapters (252 physical pages) and 13 Class 12 chapters (228 physical pages). The repository supplies the two public metadata files. The PDFs and original dataset manifest come from Drive.

## Put the folder in the right place

Download the complete `NCERT_RAG_DATA` folder, including its manifest. Unpack the download and move the folder containing both class directories beside `scripts/`. If the download adds a wrapper folder, use the inner folder. Keep the original filenames. This example shows one PDF per class.

```text
project/
├── scripts/
├── data/
│   ├── manifest.json
│   └── pages.jsonl
└── NCERT_RAG_DATA/
    ├── manifest.json
    ├── Class_11/Biology/Cell- The Unit of Life.pdf
    └── Class_12/Biology/Sexual Reproduction in Flowering Plants.pdf
```

## Which file should I use?

| File | Purpose |
| --- | --- |
| `NCERT_RAG_DATA/manifest.json` | Original inventory supplied with the PDFs. Leave it in place for repository verification. |
| [data/manifest.json](manifest.json) | One entry per chapter. Check the document ID, class, chapter, title, source URL, expected relative path, physical page count and SHA-256 checksum. |
| [data/pages.jsonl](pages.jsonl) | One [canonical Page ID](../docs/page-ids.md) per physical page, including pages without text. Match on document ID and physical page number. |

The extractor uses the two files under `data/`. Never replace the public manifest with the downloaded inventory. The checksum identifies the exact PDF bytes. A different edition or a re-saved file can fail even with the correct filename.

## Check your copy

Follow the [Starter Pack setup](../starter/README.md) and try the single-chapter extraction. A missing file error gives the expected path. For a checksum mismatch, restore the original download.

To check all chapters, run the extractor and validator from the project root with your Python environment active.

```sh
python scripts/extract_pages.py
python scripts/validate_retrieval.py --passages generated/passages.jsonl
```

The extractor checks the file checksums and page counts. Expect 32 documents, 480 physical pages and 480 valid passages with the supplied files.

Keep the original PDFs and extracted passages local. Generated passages can reproduce textbook content and depend on your chunking choices. Save them under `generated/` and share your code and settings instead.
