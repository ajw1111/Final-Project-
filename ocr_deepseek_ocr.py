#!/usr/bin/env python3
"""
ocr_deepseek_ocr.py

Full-page OCR of the 59-page Bourke typescript with DeepSeek-OCR (4-bit, MLX).
This is the DeepSeek-OCR half of Table 1.

What it does
------------
1. Renders every page of the PDF as a greyscale PNG at 1.6x (980 x 1613).
2. Rotates each page 90 degrees clockwise, because the archive scan is stored
   sideways. If you use the already-upright PDF, pass --rotate 0.
3. Loads DeepSeek-OCR once and transcribes page by page with the prompt
   "Free OCR."
4. Writes one text file per page, a JSONL log, and a manifest.

Usage
-----
    python ocr_deepseek_ocr.py \
        --pdf "../sources/Dedication--To Guardian Angels who worked over 1941-1945.pdf" \
        --out "../data/ocr/deepseek_ocr" \
        --rotate 90

    # already-upright PDF, resume an interrupted run
    python ocr_deepseek_ocr.py --pdf ../sources/upright.pdf --out ../data/ocr/deepseek_ocr --rotate 0 --resume

The load call looks fussy, but it is the one that works for this MLX port:
DeepSeek-OCR ships a custom processor (DeepseekOCRProcessor), and the loader
needs the same arguments as `python -m mlx_vlm.generate`.

Reliability note: model output can vary between runs. This script saves the
raw output; scoring is done separately by score_deepseek_ocr.py. Use
--casefold there if case differences should not count.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import pymupdf
from PIL import Image

MODEL = "mlx-community/DeepSeek-OCR-4bit"
PROMPT = "Free OCR."


def parse_pages(spec: str, count: int) -> list[int]:
    """Turn '1-59' or '1,2,3,11' into a list of 1-based page numbers."""
    pages: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            pages.extend(range(int(a), int(b) + 1))
        else:
            pages.append(int(part))
    return [p for p in pages if 1 <= p <= count]


def render_pages(pdf: Path, pages_dir: Path, pages: list[int], scale: float, rotate: int) -> None:
    """Render selected pages to greyscale PNG, rotating clockwise."""
    pages_dir.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(pdf)
    try:
        for n in pages:
            out = pages_dir / f"page_{n:03d}.png"
            if out.exists():
                continue
            page = doc[n - 1]
            pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), colorspace=pymupdf.csGRAY)
            img = Image.frombytes("L", (pix.width, pix.height), pix.samples)
            if rotate:
                img = img.rotate(-rotate, expand=True)  # PIL: negative = clockwise
            img.save(out)
            print(f"  rendered p.{n:02d} -> {out.name} ({img.width}x{img.height})")
    finally:
        doc.close()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", required=True, type=Path, help="Path to the scanned PDF.")
    ap.add_argument("--out", required=True, type=Path, help="Output directory.")
    ap.add_argument("--pages", default="1-59", help="Pages to run, e.g. '1-59' or '1,2,3'.")
    ap.add_argument("--scale", type=float, default=1.6, help="Render scale (1.6 gives 980x1613).")
    ap.add_argument("--rotate", type=int, default=90, choices=[0, 90, 180, 270],
                    help="Clockwise rotation after rendering. 90 for the archive scan, 0 for the upright PDF.")
    ap.add_argument("--max-tokens", type=int, default=2000, help="Maximum output tokens per page.")
    ap.add_argument("--resume", action="store_true", help="Skip pages whose text file already exists.")
    args = ap.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    pages_dir = args.out / "pages"
    text_dir = args.out / "text"
    text_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = args.out / "pages.jsonl"

    doc = pymupdf.open(args.pdf)
    total = doc.page_count
    doc.close()
    pages = parse_pages(args.pages, total)

    print(f"Model: {MODEL}")
    print(f"PDF:   {args.pdf}  ({total} pages)")
    print(f"Run:   {len(pages)} pages -> {args.out}")

    render_pages(args.pdf, pages_dir, pages, args.scale, args.rotate)

    # Import here so --help works without MLX installed.
    from mlx_vlm import generate, load
    from mlx_vlm.prompt_utils import apply_chat_template

    print("Loading model ...")
    t0 = time.time()
    model, processor = load(
        MODEL,
        None,
        revision=None,
        trust_remote_code=False,
        quantize_activations=False,
        expert_cache_gb=None,
        max_kv_size=None,
    )
    config = model.config
    print(f"Loaded in {time.time() - t0:.1f}s")

    formatted = apply_chat_template(processor, config, PROMPT, num_images=1)

    for i, n in enumerate(pages, 1):
        text_path = text_dir / f"page_{n:03d}.txt"
        if args.resume and text_path.exists():
            print(f"[{i}/{len(pages)}] p.{n:02d} skip (exists)")
            continue

        image_path = pages_dir / f"page_{n:03d}.png"
        if not image_path.exists():
            raise FileNotFoundError(image_path)

        t0 = time.time()
        result = generate(
            model,
            processor,
            formatted,
            image=str(image_path),
            max_tokens=args.max_tokens,
            temperature=0.0,
            verbose=False,
        )
        text = result.text
        elapsed = time.time() - t0

        text_path.write_text(text, encoding="utf-8")
        record = {
            "page": n,
            "model": MODEL,
            "prompt": PROMPT,
            "image": str(image_path),
            "text": text,
            "chars": len(text),
            "elapsed_s": round(elapsed, 2),
        }
        with jsonl_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")

        print(f"[{i}/{len(pages)}] p.{n:02d} {len(text):>6} chars  {elapsed:6.1f}s")

    manifest = {
        "model": MODEL,
        "prompt": PROMPT,
        "pdf": str(args.pdf),
        "scale": args.scale,
        "rotate": args.rotate,
        "max_tokens": args.max_tokens,
        "pages": pages,
        "decoding": "greedy, temperature 0",
    }
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Done. Text in {text_dir}")


if __name__ == "__main__":
    main()
