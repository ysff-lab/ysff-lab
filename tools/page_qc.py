#!/usr/bin/env python3
"""page_qc — quick quality gate for coloring-book line-art pages.

Checks the defects that most often ruin a generated page before it goes
to a vision-model critic:

- resolution high enough for 8.5x11 print
- mostly white background, no grey wash / shading
- ink coverage in a sane range (not blank, not a solid black blob)
- artwork not cropped by the page border

Usage:
    python tools/page_qc.py page.png [more.png ...]
    python tools/page_qc.py --json page.png

Exit code 0 = all pages pass, 1 = at least one page fails.
Requires Pillow: pip install pillow
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image

# Thresholds tuned on bold-and-easy pages generated locally (RTX 3070).
MIN_WIDTH = 1200          # ~140 DPI at 8.5in; upscale step normally gives more
WHITE = 240               # pixel >= WHITE counts as background
BLACK = 80                # pixel <= BLACK counts as ink
MIN_WHITE_RATIO = 0.55    # background must dominate
MAX_GREY_RATIO = 0.08     # mid-grey = shading / dirty lines
MIN_INK_RATIO = 0.01      # below this the page is effectively blank
MAX_INK_RATIO = 0.35      # above this it is a solid-fill blob
BORDER_MARGIN = 8         # px frame checked for cropped artwork
MAX_BORDER_INK = 0.02     # ink allowed inside that frame


def check_page(path: Path) -> dict:
    with Image.open(path) as img:
        grey = img.convert("L")
    width, height = grey.size
    pixels = list(grey.getdata())
    total = len(pixels)
    white = sum(1 for p in pixels if p >= WHITE) / total
    ink = sum(1 for p in pixels if p <= BLACK) / total
    grey_ratio = 1.0 - white - ink

    border = (
        list(grey.crop((0, 0, width, BORDER_MARGIN)).getdata())
        + list(grey.crop((0, height - BORDER_MARGIN, width, height)).getdata())
        + list(grey.crop((0, 0, BORDER_MARGIN, height)).getdata())
        + list(grey.crop((width - BORDER_MARGIN, 0, width, height)).getdata())
    )
    border_ink = sum(1 for p in border if p <= BLACK) / len(border)

    problems = []
    if width < MIN_WIDTH:
        problems.append(f"low resolution: {width}px wide (< {MIN_WIDTH})")
    if white < MIN_WHITE_RATIO:
        problems.append(f"background not white enough: {white:.0%}")
    if grey_ratio > MAX_GREY_RATIO:
        problems.append(f"grey shading detected: {grey_ratio:.0%}")
    if ink < MIN_INK_RATIO:
        problems.append(f"page nearly blank: ink {ink:.1%}")
    if ink > MAX_INK_RATIO:
        problems.append(f"too much solid black: ink {ink:.0%}")
    if border_ink > MAX_BORDER_INK:
        problems.append(f"artwork cropped by border: {border_ink:.0%} border ink")

    return {
        "file": str(path),
        "size": [width, height],
        "white_ratio": round(white, 4),
        "ink_ratio": round(ink, 4),
        "grey_ratio": round(grey_ratio, 4),
        "border_ink_ratio": round(border_ink, 4),
        "pass": not problems,
        "problems": problems,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pages", nargs="+", type=Path)
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args(argv)

    results = [check_page(p) for p in args.pages]
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            status = "PASS" if r["pass"] else "FAIL"
            print(f"{status} {r['file']}  ink {r['ink_ratio']:.1%}  "
                  f"white {r['white_ratio']:.0%}  grey {r['grey_ratio']:.1%}")
            for problem in r["problems"]:
                print(f"     - {problem}")
    return 0 if all(r["pass"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
