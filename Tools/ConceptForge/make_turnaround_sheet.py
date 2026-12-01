#!/usr/bin/env python3
"""Arrange the four separately generated orthographic views into one sheet."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw


VIEW_ORDER = ("front", "rear", "side", "top")


def contain(image: Image.Image, size: tuple[int, int], background: tuple[int, int, int]) -> Image.Image:
    copy = image.convert("RGB").copy()
    copy.thumbnail(size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", size, background)
    x = (size[0] - copy.width) // 2
    y = (size[1] - copy.height) // 2
    canvas.paste(copy, (x, y))
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--output", type=Path, default=Path("turnaround_sheet.png"))
    args = parser.parse_args()

    files: dict[str, Path] = {}
    for view in VIEW_ORDER:
        matches = sorted(args.directory.glob(f"*{view}*.png"))
        if not matches:
            raise FileNotFoundError(f"No {view} view PNG found in {args.directory}")
        files[view] = matches[-1]

    cell_size = (1024, 1024)
    gutter = 24
    background = (29, 31, 34)
    sheet = Image.new("RGB", (cell_size[0] * 2 + gutter * 3, cell_size[1] * 2 + gutter * 3), background)
    draw = ImageDraw.Draw(sheet)
    for index, view in enumerate(VIEW_ORDER):
        column = index % 2
        row = index // 2
        x = gutter + column * (cell_size[0] + gutter)
        y = gutter + row * (cell_size[1] + gutter)
        cell = contain(Image.open(files[view]), cell_size, (45, 47, 51))
        sheet.paste(cell, (x, y))
        draw.text((x + 24, y + 18), view.upper(), fill=(214, 220, 226))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.output)
    print(args.output)


if __name__ == "__main__":
    main()
