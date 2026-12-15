"""Printed words from a real typeface (Blender's own Inter), as smooth ink coverage for the texture bake."""

import functools
import os

import numpy as np

CAPITAL = 96                # raster height of a capital, pixels: far above any bake
CONDENSE = 0.86             # panel lettering is narrow
TRACKING = 0.10             # extra space between letters, in capital heights


@functools.lru_cache(maxsize=2)
def _typeface(name):
    import blf
    import bpy
    font = blf.load(os.path.join(bpy.utils.system_resource("DATAFILES"), "fonts", name))
    if font < 0:
        raise RuntimeError(f"Blender has no font '{name}'")
    return font


def _font(text):
    return 0 if text.isascii() else _typeface("Noto Sans CJK Regular.woff2")


@functools.lru_cache(maxsize=512)
def _raster(text):
    """(coverage image [row from the foot, column], pad): the word at CAPITAL pixels, with `pad` empty pixels round it."""
    import blf
    import imbuf

    font, pad = _font(text), 16
    blf.size(font, 100.0)
    size = 100.0 * CAPITAL / blf.dimensions(font, "H")[1]
    blf.size(font, size)
    blf.color(font, 1.0, 1.0, 1.0, 1.0)
    space = TRACKING * CAPITAL
    advance = [blf.dimensions(font, "H" + c + "H")[0] - blf.dimensions(font, "HH")[0] + space for c in text]
    width, height = int(sum(advance) - space) + 2 * pad, CAPITAL + 2 * pad
    image = imbuf.new((width, height))
    with blf.bind_imbuf(font, image):
        x = float(pad)
        for char, step in zip(text, advance):
            blf.position(font, x, pad, 0)
            blf.draw_buffer(font, char)
            x += step
    with image.with_buffer() as buffer:
        pixels = np.array(buffer, dtype=np.uint8).reshape(height, width, -1)
    image.free()
    ink = pixels[:, :, 0].astype(np.float32) / 255.0
    if ink.max() < 0.5 and text.strip():
        raise RuntimeError(f"No ink for '{text}'")
    return ink, pad


def coverage(u, v, text, height, softness=0.0006):
    """Ink (0..1) at metres (u, v) from the middle of `text`, whose capitals are `height` tall. softness: the size of
    a texel, so small words bake smooth."""
    ink, pad = _raster(text)
    scale = CAPITAL / height
    rows, columns = ink.shape
    out = np.zeros(len(u), dtype=np.float32)
    taps = (-0.375, -0.125, 0.125, 0.375)
    for du in taps:
        for dv in taps:
            x = np.floor((u + du * softness) * scale / CONDENSE + columns / 2).astype(np.int64)
            y = np.floor((v + dv * softness) * scale + rows / 2).astype(np.int64)
            ok = (x >= 0) & (x < columns) & (y >= 0) & (y < rows)
            out[ok] += ink[y[ok], x[ok]]
    return out / len(taps) ** 2
