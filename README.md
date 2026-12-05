# Machine Reading a Wartime Manuscript

This repository reproduces the OCR comparison and the figures in the report
*Steering a Neutral Course: Machine Reading and the Irish Jesuit Mission in
Occupied Hong Kong, 1941–1945*.

## What is here

```
DHG502_Final_Report.docx      the submitted report
AI-USE.md                     AI use statement
README.md                     this file
scripts/
  ocr_qwen3_vl_4b.py          Qwen3-VL OCR, all 59 pages
  score_qwen3_vl_4b.py        Qwen CER/WER against the gold set
  ocr_deepseek_ocr.py         DeepSeek-OCR OCR, all 59 pages
  score_deepseek_ocr.py       DeepSeek CER/WER against the gold set
data/
  gold/                       eleven manually transcribed reference pages
  source/                     place the scanned PDF here (not included)
outputs/                      created by the scripts
```

## Requirements

- macOS on Apple Silicon (the models run through MLX).
- Python 3.11 or later.
- `pip install mlx-vlm pymupdf pillow`
- About 6 GB for the two 4-bit models; they download on first run.

## Data

The source is a 59-page typescript held at the Hong Kong Public Records
Office, Hong Kong Manuscript Series, **HKMS100-1-6**. It is not included here
because it remains in copyright. Request a copy from the HKPRO and save it as
`data/source/manuscript.pdf`.

The archive scan is stored sideways. Use `--rotate 90` to restore portrait
orientation. If you already have an upright copy, use `--rotate 0`.

The eleven gold pages are in `data/gold/`: p.1, p.2, p.3, p.11, p.20, p.31,
p.45, p.49, p.57, p.58 and p.59. `annotation_guidelines.md` records the
transcription protocol.

## Reproduce the OCR

Qwen3-VL-4B:

```bash
python scripts/ocr_qwen3_vl_4b.py \
  --pdf data/source/manuscript.pdf \
  --out outputs/ocr/qwen3_vl_4b \
  --pages 1-59 --rotate 90 --resume
```

DeepSeek-OCR:

```bash
python scripts/ocr_deepseek_ocr.py \
  --pdf data/source/manuscript.pdf \
  --out outputs/ocr/deepseek_ocr \
  --pages 1-59 --rotate 90 --resume
```

Each run writes:

```
outputs/ocr/<model>/
  pages/page_001.png ...    980 x 1613 greyscale PNGs
  text/page_001.txt ...     one transcription per page
  pages.jsonl               one JSON record per page
  manifest.json             model, prompt, scale, rotation, max tokens
```

## Reproduce Table 1

Qwen:

```bash
python scripts/score_qwen3_vl_4b.py \
  --ocr outputs/ocr/qwen3_vl_4b \
  --gold data/gold \
  --out outputs/ocr/qwen3_vl_4b/scores.csv
```

DeepSeek:

```bash
python scripts/score_deepseek_ocr.py \
  --ocr outputs/ocr/deepseek_ocr \
  --gold data/gold \
  --out outputs/ocr/deepseek_ocr/scores.csv
```

The default is case-sensitive and excludes p.11, p.31 and p.59, matching the
"8 valid pages" row in Table 1. Expected aggregate:

```
Qwen3-VL      CER 1.74%   WER 3.35%
DeepSeek-OCR  CER 4.21%   WER 8.93%
```

On p.31 Qwen returns the page in all caps. The case-sensitive scores are
76.61% CER and 99.40% WER; with `--casefold`, 2.51% and 4.59%. The report
uses the case-sensitive values in Table 1 and explains the difference in
section 4.1.

## Figures

The report contains Figures 1–8.

- Figure 1: ink density, computed from the rendered pages.
- Figure 2: plot of the two `scores.csv` files.
- Figures 3, 4, 6 and 7: crops of `outputs/ocr/*/pages/` and the
  corresponding text files, showing what each model read.
- Figure 5: error taxonomy.
- Figure 8: diagram of the Job analogy.

The page-crop figures were assembled by hand from the rendered pages and
the model outputs. The numbers they illustrate come from the same files that
the scripts produce.

## AI use

See `AI-USE.md`.

## Notes

- The gold set is small (11 pages). The results are a microhistorical case
  study, not a general OCR benchmark.
- The repository does not include the full transcription of the manuscript.
- The report is the authoritative interpretation; the scripts reproduce the
  numbers in Table 1.
