"""Round 2 tab icons: Chi's original Arena mark, unchanged in shape, transparent, full 16 px width.

r1  original ink mark (alpha gradient kept), area-downsampled from the 512 px source per size
r2  same shape flattened to one solid colour #0D0E10 (alpha normalised by its local maximum, cut at 0.5)
r3  r2 as a traced SVG (prefers-color-scheme: near-white in dark mode), PNG fallbacks = r2
r4  r2 with the outline reinforced for the 16 and 32 px files only (every shape grown by a uniform stroke; the gaps
    between shapes keep their original width)
usage: python3 tools/make_favicons_original.py <source mark png, 512 px, one ink colour + alpha> <outdir>   (nothing in assets/brand is replaced)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

INK, NEAR_WHITE = (13, 14, 16), (242, 241, 236)
SIZES = [16, 32, 48, 64, 180, 512]
BX0, BX1, BY0, BY1 = 17, 495, 153, 359  # mark bounding box in the 512 source (478 x 206)
UP = 4  # hi-res factor for the flat shape
GAP_SRC = 7.0  # facade gaps in the source are 6-7 px wide


def load(src):
    a = np.asarray(Image.open(src).convert("RGBA"))[..., 3].astype(np.float64) / 255
    return a


def flatten(a):
    """solid shape: alpha divided by its local maximum (the fade envelope), cut at 0.5; specks < 20 px dropped.
    Returns the normalised field (for tracing) and a hi-res binary (UP x)."""
    env = ndi.maximum_filter(a, size=9)
    norm = np.where(env > 0.02, a / np.maximum(env, 1e-6), 0)
    lab, n = ndi.label(norm >= 0.5)
    sizes = ndi.sum(np.ones_like(norm), lab, range(1, n + 1))
    for i, s in enumerate(sizes, 1):
        if s < 20:
            norm[lab == i] = 0
    hi = np.asarray(Image.fromarray((norm * 255).astype(np.uint8)).resize((512 * UP, 512 * UP), Image.BICUBIC)).astype(float) / 255
    return norm, hi >= 0.5


def place(N, width=None):
    """source-pixel box mapped onto an N x N canvas: mark spans `width` px (default N), top edge on a whole pixel"""
    w = width or N
    s = w / (BX1 - BX0)
    H = (BY1 - BY0) * s
    t = round((N - H) / 2)
    l = (N - w) / 2
    x0 = BX0 - l / s
    y0 = BY0 - t / s
    return (x0, y0, x0 + N / s, y0 + N / s), s, H, t


def down(alpha01, N, box, scale=1):
    """area (box filter) downsample of an alpha map; box in source px; scale = resolution of alpha01 over the source"""
    P = 128 * scale  # padding so boxes may reach past the source edge
    im = Image.fromarray(np.pad((np.clip(alpha01, 0, 1) * 255 + .5).astype(np.uint8), P), "L")
    b = tuple(v * scale + P for v in box)
    return np.asarray(im.resize((N, N), Image.BOX, box=b)).astype(float) / 255


def rgba(alpha, col):
    out = np.zeros(alpha.shape + (4,), np.uint8)
    out[..., :3] = col
    out[..., 3] = (np.clip(alpha, 0, 1) * 255 + .5).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def on_white(img):
    bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
    bg.alpha_composite(img)
    return bg.convert("RGB")


def reinforce(hi, N, stroke_px):
    """grow every shape by stroke_px output pixels; where two shapes would meet, keep a gap of the original width"""
    w_inner = N - 2 * stroke_px  # the mark is drawn narrower so the stroke stays inside the canvas
    box, s, H, t = place(N, w_inner)
    # work grid: 16 work px per output px
    R = N * 16
    P = 128 * UP
    im = Image.fromarray(np.pad(hi.astype(np.uint8) * 255, P), "L")
    work = np.asarray(im.resize((R, R), Image.BOX, box=tuple(v * UP + P for v in box))).astype(float) / 255 >= 0.5
    lab, n = ndi.label(work)
    d_px = stroke_px * 16
    gap = GAP_SRC * s * 16  # original gap width on the work grid
    dists = np.stack([ndi.distance_transform_edt(lab != i) for i in range(1, n + 1)])
    ds = np.sort(dists, axis=0)
    near, second = ds[0], (ds[1] if n > 1 else np.full_like(ds[0], 1e9))
    grown = (near <= d_px) & ((second - near) >= gap)
    grown |= work
    out = np.asarray(Image.fromarray(grown.astype(np.uint8) * 255, "L").resize((N, N), Image.BOX)).astype(float) / 255
    return out


def trace_svg(norm, out_svg):
    """vector trace of the flat shape: level-0.5 contours of the normalised field (4x bicubic), Douglas-Peucker 0.2 px"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    f = np.asarray(Image.fromarray((norm * 255).astype(np.uint8)).resize((512 * UP, 512 * UP), Image.BICUBIC)).astype(float) / 255
    cs = plt.contour(f, levels=[0.5])
    segs = cs.allsegs[0]
    plt.close("all")

    def dp(pts, eps):
        if len(pts) < 3:
            return pts
        a, b = pts[0], pts[-1]
        ab = b - a
        L = np.hypot(*ab)
        d = (np.abs(np.cross(ab, pts - a)) / L) if L > 0 else np.hypot(*(pts - a).T)
        i = int(np.argmax(d))
        if d[i] > eps:
            return np.vstack([dp(pts[:i + 1], eps)[:-1], dp(pts[i:], eps)])
        return np.vstack([a, b])

    paths, npts = [], 0
    for sgm in segs:
        p = (sgm + 0.5) / UP - 0.5 + 0.5  # pixel centres -> source coords (pixel i covers [i, i+1])
        if len(p) < 4:
            continue
        q = dp(p, 0.2)
        npts += len(q)
        paths.append("M" + "L".join(f"{x:.2f},{y:.2f}" for x, y in q) + "Z")
    d = "".join(paths)
    side = BX1 - BX0
    cy = (BY0 + BY1) / 2
    vb = f"{BX0} {cy - side / 2:g} {side} {side}"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"><style>path{{fill:#0D0E10}}'
           f'@media (prefers-color-scheme:dark){{path{{fill:#F2F1EC}}}}</style><path fill-rule="evenodd" d="{d}"/></svg>')
    Path(out_svg).write_text(svg)
    return d, vb, len(paths), npts


def main():
    src, out = sys.argv[1], Path(sys.argv[2])
    a = load(src)
    norm, hi = flatten(a)
    meta = {}
    for k in ("r1", "r2", "r3", "r4"):
        (out / k).mkdir(parents=True, exist_ok=True)
    for N in SIZES:
        box, s, H, t = place(N)
        if N == 512:  # the source itself (mark 478 px wide), no upscaling
            box, s, H, t = (0, 0, 512, 512), 1, BY1 - BY0, BY0
        a1 = down(a, N, box)
        a2 = down(hi.astype(float), N, box, UP)
        rgba(a1, INK).save(out / "r1" / f"icon-{N}.png", optimize=True)
        rgba(a2, INK).save(out / "r2" / f"icon-{N}.png", optimize=True)
        rgba(a2, INK).save(out / "r3" / f"icon-{N}.png", optimize=True)  # r3's PNG fallbacks = r2 in black
        rgba(a2, NEAR_WHITE).save(out / "r3" / f"icon-{N}-light.png", optimize=True)  # preview of the dark-mode look
        if N in (16, 32):
            sp = {16: 0.5, 32: 0.75}[N]
            a4 = reinforce(hi, N, sp)
            rgba(a4, INK).save(out / "r4" / f"icon-{N}.png", optimize=True)
            a4b = reinforce(hi, N, sp / 2)  # half-weight variant, for comparison
            rgba(a4b, INK).save(out / "r4" / f"icon-{N}-half.png", optimize=True)
        else:
            rgba(a2, INK).save(out / "r4" / f"icon-{N}.png", optimize=True)
        meta[N] = {"mark height px": round(H, 1), "top row": t, "rows touched": int(((a2 > 0.02).any(1)).sum())}
    for k in ("r1", "r2", "r3", "r4"):  # apple-touch must be opaque: mark on white
        on_white(Image.open(out / k / "icon-180.png")).save(out / k / "apple-touch-icon.png", optimize=True)
    d, vb, npath, npts = trace_svg(norm, out / "r3" / "favicon.svg")
    light = (out / "r3" / "favicon.svg").read_text().replace("path{fill:#0D0E10}", "path{fill:#F2F1EC}")
    (out / "r3" / "preview-dark.svg").write_text(light)  # forced near-white copy for the dark-tab mock
    (out / "r3" / "preview-light.svg").write_text((out / "r3" / "favicon.svg").read_text().replace("@media (prefers-color-scheme:dark){path{fill:#F2F1EC}}", ""))
    meta["trace"] = {"viewBox": vb, "contours": npath, "points": npts}
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
