# DHG 502 Final Project

This repository contains the material for the report *Steering a Neutral
Course: Machine Reading and the Irish Jesuit Mission in Occupied Hong Kong,
1941–1945*: the report itself, the four OCR and scoring scripts, the manual
gold transcriptions, and the place where the source PDF and generated outputs
go.

## Contents

- `DHG502_Final_Report.docx` — the submitted report, including Table 1 and
  Figures 1–8.
- `AI-USE.md` — the AI use statement.
- `scripts/` — four Python scripts:
  - `ocr_qwen3_vl_4b.py` — transcribes all 59 pages with Qwen3-VL-4B.
  - `score_qwen3_vl_4b.py` — scores the Qwen output against the gold set.
  - `ocr_deepseek_ocr.py` — transcribes all 59 pages with DeepSeek-OCR.
  - `score_deepseek_ocr.py` — scores the DeepSeek output against the gold set.
- `data/gold/` — eleven manually transcribed reference pages (p.1, p.2, p.3,
  p.11, p.20, p.31, p.45, p.49, p.57, p.58, p.59) and the transcription
  guidelines.
- `data/source/` — the source PDF is not included; see the note in that
  folder. The source is HKMS100-1-6 at the Hong Kong Public Records Office.
- `outputs/` — created by the scripts: page images, text files, JSONL logs,
  and score CSVs.

Each script has a docstring with its arguments. Running the two OCR scripts
and then the two score scripts reproduces Table 1.
