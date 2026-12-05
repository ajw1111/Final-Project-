#!/usr/bin/env python3
"""
score_qwen3_vl_4b.py

Scores the Qwen3-VL-4B transcription against the manual gold set and
reproduces the Qwen3-VL columns of Table 1 (CER and WER).

Usage
-----
    python score_qwen3_vl_4b.py \
        --ocr ../data/ocr/qwen3_vl_4b \
        --gold ../data/gold \
        --out ../data/ocr/qwen3_vl_4b/scores.csv

The gold directory can use any file names that contain a page number,
for example p001.txt, page_001.txt, or 001.txt.

By default the same three pages are left out of the aggregate as in the
report: p.11 (near-blank), p.31 (Qwen degenerate output), p.59 (blank).
Pass --exclude "" to keep all pages.

Normalisation is deliberately simple and visible in normalize(): Unicode
NFKC, curly quotes and dashes folded to ASCII, whitespace collapsed. Change
it here if your gold standard uses a different convention.

Qwen3-VL sometimes returns a page in all caps (p.31 in the report is one
example). That is a formatting difference, not a transcription failure.
Pass --casefold if you want to ignore case when scoring.
"""

from __future__ import annotations

import argparse
import csv
import re
import unicodedata
from pathlib import Path


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = (
        text.replace("\u2019", "'")
        .replace("\u2018", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2013", "-")
        .replace("\u2014", "-")
        .replace("\u2026", "...")
    )
    text = re.sub(r"\s+", " ", text).strip()
    return text


def levenshtein(a, b) -> int:
    """Edit distance between two strings or two lists of words."""
    if len(a) < len(b):
        a, b = b, a
    previous = list(range(len(b) + 1))
    for i, item_a in enumerate(a, 1):
        current = [i]
        for j, item_b in enumerate(b, 1):
            insert = previous[j] + 1
            delete = current[j - 1] + 1
            substitute = previous[j - 1] + (item_a != item_b)
            current.append(min(insert, delete, substitute))
        previous = current
    return previous[-1]


def gold_pages(gold_dir: Path) -> dict[int, Path]:
    pages: dict[int, Path] = {}
    for path in sorted(gold_dir.glob("*.txt")):
        numbers = re.findall(r"\d+", path.stem)
        if numbers:
            pages[int(numbers[-1])] = path
    return pages


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ocr", required=True, type=Path, help="Output directory of the OCR script.")
    ap.add_argument("--gold", required=True, type=Path, help="Directory of manual gold transcriptions.")
    ap.add_argument("--out", required=True, type=Path, help="Where to write the CSV.")
    ap.add_argument("--exclude", default="11,31,59", help="Pages left out of the aggregate, comma separated.")
    ap.add_argument("--casefold", action="store_true",
                    help="Lowercase both texts before scoring, so case differences do not count.")
    args = ap.parse_args()

    excluded = {int(x) for x in args.exclude.split(",") if x.strip()}
    gold = gold_pages(args.gold)
    if not gold:
        raise SystemExit(f"No .txt files found in {args.gold}")

    rows = []
    for page, gold_path in sorted(gold.items()):
        ocr_path = args.ocr / "text" / f"page_{page:03d}.txt"
        if not ocr_path.exists():
            print(f"p.{page:02d}  missing OCR output, skipped")
            continue

        reference = normalize(gold_path.read_text(encoding="utf-8"))
        hypothesis = normalize(ocr_path.read_text(encoding="utf-8"))
        if args.casefold:
            reference = reference.lower()
            hypothesis = hypothesis.lower()

        ref_chars = len(reference)
        hyp_chars = len(hypothesis)
        ref_words = reference.split()
        hyp_words = hypothesis.split()

        cer = 100.0 * levenshtein(reference, hypothesis) / max(1, ref_chars)
        wer = 100.0 * levenshtein(ref_words, hyp_words) / max(1, len(ref_words))
        included = page not in excluded

        rows.append({
            "page": page,
            "ref_chars": ref_chars,
            "hyp_chars": hyp_chars,
            "cer_pct": round(cer, 2),
            "wer_pct": round(wer, 2),
            "included": included,
        })
        flag = "" if included else "  (excluded)"
        print(f"p.{page:02d}  CER {cer:8.2f}%  WER {wer:8.2f}%{flag}")

    if not rows:
        raise SystemExit("No pages scored.")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    used = [r for r in rows if r["included"]]
    if used:
        mean_cer = sum(r["cer_pct"] for r in used) / len(used)
        mean_wer = sum(r["wer_pct"] for r in used) / len(used)
        print(f"\nAggregate over {len(used)} pages: CER {mean_cer:.2f}%  WER {mean_wer:.2f}%")
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
