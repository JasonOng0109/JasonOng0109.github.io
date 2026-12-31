"""Prepare the logo files that Jason downloaded for the site. Run: python3 logos_prep.py <folder with his downloads>

The files are his. This script only crops, flattens onto white, scales and renames them. It draws nothing.
Every logo sits on a white tile on the site, so a white background is correct in both themes.
"""
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageChops

SRC = Path(sys.argv[1])
OUT = Path(__file__).parent / "static" / "img" / "logos"
(OUT / "skills").mkdir(parents=True, exist_ok=True)

# target name -> (his file, option). Options: "checker" removes a baked-in grey and white checker pattern,
# "left" keeps the left half (the file shows the mark twice, on white and on black).
FILES = {
    "nus": ("logo.png", None), "hkust-gz": ("images.png", None), "danone": ("images.jpeg", None),
    "skills/python": ("python-logo-only.png", None), "skills/postgresql": ("images-2.png", "checker"), "skills/r": ("images-3.jpeg", None),
    "skills/java": ("images-3.png", None), "skills/pytorch": ("Pytorch_logo.png", None), "skills/tensorflow": ("Tensorflow_logo.svg.webp", None),
    "skills/keras": ("Keras_logo.svg.webp", None), "skills/opencv": ("OpenCV_logo_black_.png.webp", None), "skills/mlflow": ("images-4.png", None),
    "skills/optuna": ("images-2.jpeg", None), "skills/nltk": ("images-5.png", None), "skills/databricks": ("images-6.png", None),
    "skills/spark": ("images-7.png", None), "skills/hadoop": ("Hadoop_logo.svg.webp", None), "skills/docker": ("Docker_Logo.png", None),
    "skills/git": ("Git_icon.svg.webp", None), "skills/linux": ("images-4.jpeg", None), "skills/claude": ("Claude_AI_symbol.svg.webp", None),
    "skills/codex": ("codex-logo.webp", "checker"),
    "skills/github": ("github-logo-git-hub-icon-with-text-on-white-and-black-background-free-vector.jpg", "left"),
}
MAX = 420   # longest side in pixels; the tiles show the logos at about a third of that

for name, (src, opt) in FILES.items():
    im = Image.open(SRC / src).convert("RGBA")
    flat = Image.new("RGBA", im.size, (255, 255, 255, 255))
    flat.alpha_composite(im)
    im = flat.convert("RGB")
    if opt == "left":
        im = im.crop((0, 0, im.width // 2, im.height))
    if opt == "checker":   # light, colourless pixels are the checker pattern: make them white
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b = px[x, y]
                if min(r, g, b) >= 222 and max(r, g, b) - min(r, g, b) <= 10:
                    px[x, y] = (255, 255, 255)
    diff = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).convert("L").point(lambda v: 255 if v > 14 else 0)
    im = im.crop(diff.getbbox())
    if max(im.size) > MAX:
        k = MAX / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im.save(OUT / f"{name}.webp", "WEBP", quality=94, method=6)
    print(f"{name}.webp", im.size, (OUT / f"{name}.webp").stat().st_size)

shutil.copy(SRC / "LightGBM_logo_black_text.svg", OUT / "skills" / "lightgbm.svg")   # a vector file, used as it is
print("skills/lightgbm.svg")
