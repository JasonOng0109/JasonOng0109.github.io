"""Prepare the logo files that Jason downloaded for the site. Run: python3 logos_prep.py <folder with his downloads>

The files are his. This script crops, removes the page background, scales and renames them. It draws nothing.
School and employer logos are flattened onto white, because they sit on white tiles.
Tool logos get a transparent background, because they sit on glass tiles. Ten of them have black or very dark
lettering that cannot be read on the dark theme, so the script also writes a "-dark" copy with those dark parts made light.
"""
import colorsys
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops
from scipy import ndimage

SRC = Path(sys.argv[1])
OUT = Path(__file__).parent / "static" / "img" / "logos"
(OUT / "skills").mkdir(parents=True, exist_ok=True)
MAX = 420   # longest side in pixels; the tiles show the logos at about a third of that

# ---------------------------------------------------------------- schools and employer: on white
for name, src in {"nus": "logo.png", "hkust-gz": "images.png", "danone": "images.jpeg"}.items():
    im = Image.open(SRC / src).convert("RGBA")
    flat = Image.new("RGBA", im.size, (255, 255, 255, 255))
    flat.alpha_composite(im)
    im = flat.convert("RGB")
    diff = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).convert("L").point(lambda v: 255 if v > 14 else 0)
    im = im.crop(diff.getbbox())
    im.save(OUT / f"{name}.webp", "WEBP", quality=94, method=6)
    print(f"{name}.webp", im.size)

# ---------------------------------------------------------------- tools: transparent background
# name -> (his file, how the background is found, dark-theme copy)
#   "alpha"  the file is already transparent
#   "edge"   white (or a baked-in checker pattern) that touches the border is background; white inside the mark stays
#   "all"    every white area is background, also the holes inside letters
#   dark copy: "neutral" lightens only black and grey parts, "flip" turns every dark colour light, None needs no copy
TOOLS = {
    "python": ("python-logo-only.png", "alpha", None), "postgresql": ("images-2.png", "all", "flip"), "r": ("images-3.jpeg", "all", None),
    "java": ("images-3.png", "all", None), "pytorch": ("Pytorch_logo.png", "alpha", "neutral"), "tensorflow": ("Tensorflow_logo.svg.webp", "alpha", None),
    "keras": ("Keras_logo.svg.webp", "edge", None), "opencv": ("OpenCV_logo_black_.png.webp", "alpha", "neutral"), "mlflow": ("images-4.png", "all", "neutral"),
    "optuna": ("images-2.jpeg", "all", "flip"), "nltk": ("images-5.png", "all", "flip"), "databricks": ("images-6.png", "all", "neutral"),
    "spark": ("images-7.png", "all", "neutral"), "hadoop": ("Hadoop_logo.svg.webp", "alpha", None), "docker": ("Docker_Logo.png", "alpha", None),
    "git": ("Git_icon.svg.webp", "alpha", None), "linux": ("images-4.jpeg", "edge", None), "claude": ("Claude_AI_symbol.svg.webp", "alpha", None),
    "codex": ("codex-logo.webp", "edge", None),
    "github": ("github-logo-git-hub-icon-with-text-on-white-and-black-background-free-vector.jpg", "all", "neutral"),
}


def cut_out(im, how):
    """RGBA array with the page background made transparent and the edge pixels cleaned of white."""
    a = np.asarray(im.convert("RGBA")).astype(float)
    if how == "alpha":
        return a
    rgb = a[..., :3]
    light = (rgb.min(-1) >= 222) & (rgb.max(-1) - rgb.min(-1) <= 12)          # white, and the grey of a checker pattern
    if how == "edge":
        lab, _ = ndimage.label(light)
        border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
        bg = np.isin(lab, border[border > 0])
    else:
        bg = (rgb.min(-1) >= 238) & (rgb.max(-1) - rgb.min(-1) <= 12)
    band = ndimage.binary_dilation(bg, iterations=2) & ~bg                    # pixels where the mark blends into the background
    alpha = np.where(bg, 0.0, 1.0)
    cover = np.clip((255 - rgb).max(-1) / 255, 0.02, 1)                       # how much of an edge pixel is the mark
    alpha[band] = cover[band]
    rgb = np.where(band[..., None], np.clip((rgb - 255 * (1 - cover[..., None])) / cover[..., None], 0, 255), rgb)
    return np.dstack([rgb, alpha * 255])


def for_dark(a, how):
    """Copy for the dark theme: dark parts become light, hue and saturation stay."""
    out = a.copy()
    h, w, _ = a.shape
    for y in range(h):
        for x in range(w):
            r, g, b, al = a[y, x]
            if al == 0:
                continue
            hh, ll, ss = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if how == "neutral" and ((ss < 0.3 and ll < 0.5) or ll < 0.12):
                out[y, x, :3] = [255 * c for c in colorsys.hls_to_rgb(hh, 1 - ll, ss)]
            elif how == "flip" and ll < 0.5:
                out[y, x, :3] = [255 * c for c in colorsys.hls_to_rgb(hh, max(1 - ll, 0.68), ss)]
    return out


for name, (src, how, dark) in TOOLS.items():
    im = Image.open(SRC / src)
    if name == "github":
        im = im.crop((0, 0, im.width // 2, im.height))      # the file shows the mark twice, on white and on black
    im = Image.fromarray(cut_out(im, how).round().astype("uint8"), "RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox())
    if max(im.size) > MAX:
        k = MAX / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im.save(OUT / "skills" / f"{name}.webp", "WEBP", quality=94, method=6)
    if dark:
        Image.fromarray(for_dark(np.asarray(im).astype(float), dark).round().astype("uint8"), "RGBA").save(OUT / "skills" / f"{name}-dark.webp", "WEBP", quality=94, method=6)
    print(f"skills/{name}.webp", im.size, how, dark or "")

svg = (SRC / "LightGBM_logo_black_text.svg").read_text()
(OUT / "skills" / "lightgbm.svg").write_text(svg)                                            # a vector file, used as it is
(OUT / "skills" / "lightgbm-dark.svg").write_text(svg.replace("fill:#4B4B4D", "fill:#E8E8EA"))  # dark theme: light lettering
print("skills/lightgbm.svg and lightgbm-dark.svg")
