"""Cut an AI-generated horizontal sprite sheet into equal-size frames.

Usage:
  python tools/cut_sprites.py <sheet.png> <name> [--cat tor|hela] [--frames N] [--height H] [--gap G]
  python tools/cut_sprites.py --all
Writes assets/sprites/<name>/NN.png and _preview.png.
"""
import argparse
import os
import sys
from collections import deque

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "sprites")
ALPHA_SOLID = 128
MIN_GAP = 8          # empty columns that separate frames
COL_NOISE_PX = 3     # columns with this many solid pixels or fewer count as empty
MIN_FRAME_W_FRAC = 0.25   # frame narrower than this * median width is a sliver
SPECK_FRAC = 0.003   # components smaller than this fraction of solid area are dropped
PAD = 4

ANIMS = [("A1_idle", "idle", 6), ("A2_walk", "walk", 8), ("A3_sleep", "sleep", 4),
         ("A4_stretch", "stretch", 6), ("A5_liedown", "liedown", 5), ("A6_dragged", "dragged", 5),
         ("A7_groom", "groom", 6), ("A8_run", "run", 6), ("A9_pounce", "pounce", 6),
         ("A10_scratch", "scratch", 5), ("A11_play", "play", 5), ("A12_hiss", "hiss", 4),
         ("A13_box", "box", 5)]
# cat -> (source folder with the A*.png sheets, poses fallback sheet)
CATS = {
    "tor": ("assets/source/anim", "assets/source/style/T1b_pixel.png"),
    "hela": ("assets/source/hela", "assets/source/hela/H0_master.png"),
}
SHARED = [("B1_ball", "ball", 4), ("F1_cloud", "cloud", 4)]   # -> assets/sprites/<name>
POSE_NAMES = ["sit_front", "walk", "sleep", "stretch"]


def binarise(img):
    a = np.array(img.convert("RGBA"))
    solid = a[..., 3] >= ALPHA_SOLID
    a[..., 3] = np.where(solid, 255, 0)
    a[~solid] = 0
    return a


def components(mask):
    """Label 8-connected components. Returns (labels, count)."""
    h, w = mask.shape
    labels = np.zeros((h, w), np.int32)
    n = 0
    for y, x in zip(*np.nonzero(mask)):
        if labels[y, x]:
            continue
        n += 1
        labels[y, x] = n
        q = deque([(y, x)])
        while q:
            cy, cx = q.popleft()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not labels[ny, nx]:
                        labels[ny, nx] = n
                        q.append((ny, nx))
    return labels, n


def split_columns(solid, gap):
    # a column belongs to a frame only if it has more than a few solid pixels, so stray
    # specks in the gap between poses do not glue two frames together
    cols = solid.sum(axis=0) > COL_NOISE_PX
    spans, start, empty = [], None, 0
    for x, c in enumerate(cols):
        if c:
            if start is None:
                start = x
            empty = 0
            end = x
        else:
            if start is not None:
                empty += 1
                if empty >= gap:
                    spans.append([start, end])
                    start = None
    if start is not None:
        spans.append([start, end])
    # merge slivers into nearest neighbour
    while len(spans) > 1:
        widths = [e - s + 1 for s, e in spans]
        med = float(np.median(widths))
        i = int(np.argmin(widths))
        if widths[i] >= MIN_FRAME_W_FRAC * med:
            break
        if i == 0:
            j = 1
        elif i == len(spans) - 1:
            j = i - 1
        else:
            gl = spans[i][0] - spans[i - 1][1]
            gr = spans[i + 1][0] - spans[i][1]
            j = i - 1 if gl <= gr else i + 1
        a, b = sorted((i, j))
        spans[a] = [spans[a][0], spans[b][1]]
        del spans[b]
    return spans


def clean_frame(sub):
    """Drop tiny detached specks, keep everything else."""
    solid = sub[..., 3] > 0
    total = solid.sum()
    if total == 0:
        return sub
    labels, n = components(solid)
    sizes = np.bincount(labels.ravel(), minlength=n + 1)
    for k in range(1, n + 1):
        if sizes[k] < SPECK_FRAC * total:
            sub[labels == k] = 0
    return sub


def cut(path, name, expected=None, height=None, gap=MIN_GAP, cat=None):
    img = Image.open(path)
    a = binarise(img)
    solid = a[..., 3] > 0
    spans = split_columns(solid, gap)
    if expected:   # poses that nearly touch: retry with narrower gaps until the count fits
        for g in (4, 2, 1):
            if len(spans) >= expected or g >= gap:
                break
            spans = split_columns(solid, g)
            if len(spans) >= expected:
                print(f"  ({name}: frames almost touch, split with a {g}-column gap)")
    frames = []
    for s, e in spans:
        sub = clean_frame(a[:, s:e + 1].copy())
        ys, xs = np.nonzero(sub[..., 3])
        if len(ys) == 0:
            continue
        frames.append(sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    n = len(frames)
    if expected is not None and n != expected:
        print("!" * 60)
        print(f"!!! WARNING {name}: found {n} frames, expected {expected}")
        print("!" * 60)
    else:
        print(f"{name}: found {n} frames" + (f" (expected {expected}) OK" if expected else ""))
    if not frames:
        return 0
    if height:  # scale so the tallest frame is `height` px (NEAREST)
        f = height / max(fr.shape[0] for fr in frames)
        frames = [np.array(Image.fromarray(fr).resize(
            (max(1, round(fr.shape[1] * f)), max(1, round(fr.shape[0] * f))), Image.NEAREST)) for fr in frames]
    W = max(f.shape[1] for f in frames) + 2 * PAD
    H = max(f.shape[0] for f in frames) + 2 * PAD
    d = os.path.join(OUT, cat, name) if cat else os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    for old in os.listdir(d):
        if old.endswith(".png"):
            os.remove(os.path.join(d, old))
    outs = []
    for i, fr in enumerate(frames):
        canvas = np.zeros((H, W, 4), np.uint8)
        h, w = fr.shape[:2]
        x0 = (W - w) // 2
        canvas[H - PAD - h:H - PAD, x0:x0 + w] = fr
        im = Image.fromarray(canvas, "RGBA")
        im.save(os.path.join(d, f"{i:02d}.png"))
        outs.append(im)
    strip = Image.new("RGBA", (W * n, H), (90, 90, 110, 255))
    for i, im in enumerate(outs):
        strip.alpha_composite(im, (i * W, 0))
    strip.save(os.path.join(d, "_preview.png"))
    print(f"  -> {d}  frame size {W}x{H}")
    if name == "poses" and n == 4:
        for i, pn in enumerate(POSE_NAMES):
            outs[i].save(os.path.join(d, f"{pn}.png"))
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet", nargs="?")
    ap.add_argument("name", nargs="?")
    ap.add_argument("--frames", type=int)
    ap.add_argument("--height", type=int, help="rescale tallest frame to this height (NEAREST)")
    ap.add_argument("--gap", type=int, default=MIN_GAP)
    ap.add_argument("--cat", help="cat folder under assets/sprites (tor, hela); omit for shared sprites")
    ap.add_argument("--all", action="store_true")
    o = ap.parse_args()
    if o.all:
        for cat, (src, poses) in CATS.items():
            for fname, name, n in ANIMS:
                p = os.path.join(ROOT, src, fname + ".png")
                if not os.path.exists(p):
                    print(f"skip {cat}/{name}: missing {p}")
                    continue
                cut(p, name, n, o.height, o.gap, cat)
            p = os.path.join(ROOT, poses)
            if os.path.exists(p):
                cut(p, "poses", 4, o.height, o.gap, cat)
            else:
                print(f"skip {cat}/poses: missing {p}")
        for fname, name, n in SHARED:
            for d in ("assets/source/anim", "assets/source/ball", "assets/source/style"):
                p = os.path.join(ROOT, d, fname + ".png")
                if os.path.exists(p):
                    cut(p, name, n, o.height, o.gap)
                    break
            else:
                print(f"skip {name}: {fname}.png not found")
    elif o.sheet and o.name:
        cut(o.sheet, o.name, o.frames, o.height, o.gap, o.cat)
    else:
        ap.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
