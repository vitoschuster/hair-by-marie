"""Rebuild the hero images in public/hero/ from photos that are already in this repository.

Not part of the site build: the results are committed. Run it only when the hero photos change.
Everything runs on this machine; no photo is uploaded anywhere.

    uv venv .venv-hero --python 3.12 && . .venv-hero/bin/activate
    uv pip install "rembg[cpu]" pillow numpy
    python scripts/hero-cutout.py

What it does
  1. salon scene: public/salon/salon-hero-v2.jpg, softened a little (the client in front stays sharp), as WebP.
  2. client cut-out: public/instagram/06-3839764342870958423.jpg
     - mask from BiRefNet (rembg, model "birefnet-general"; the model file is downloaded once from the rembg releases)
     - the salon chair that shows between the hair tips is removed with a colour key: the chair is a light
       yellow-grey, the hair is orange, the sweater purple-grey
     - edge pixels get their foreground colour estimated, so no light fringe of the old background remains
     - cropped just above the line where the chair back crossed the hair
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from pymatting import estimate_foreground_ml
from rembg import new_session, remove

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "hero"
CLIENT = ROOT / "public" / "instagram" / "06-3839764342870958423.jpg"
SALON = ROOT / "public" / "salon" / "salon-hero-v2.jpg"
CROP_BOTTOM = 1056  # px in the 1080x1350 original


def salon_scene() -> None:
    scene = Image.open(SALON).convert("RGB").filter(ImageFilter.GaussianBlur(0.9))
    scene.save(OUT / "salon-1800.webp", "WEBP", quality=72, method=6)
    scene.resize((1100, 825), Image.LANCZOS).save(OUT / "salon-1100.webp", "WEBP", quality=72, method=6)


def client_cutout() -> None:
    image = Image.open(CLIENT).convert("RGB")
    width, height = image.size
    rgb = np.asarray(image).astype(np.float64) / 255
    mask = remove(image, session=new_session("birefnet-general"), only_mask=True)
    alpha = np.asarray(mask.convert("L")).astype(np.float64) / 255

    red, green, blue = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    yy, xx = np.mgrid[0:height, 0:width]
    zone = (yy > 940) & (xx > 330) & (xx < 905)
    chair = (
        np.clip((0.17 - (red - green)) / 0.08, 0, 1)
        * np.clip((green - blue - 0.02) / 0.04, 0, 1)
        * np.clip((red - 0.50) / 0.08, 0, 1)
    )
    chair = np.where(zone, chair, 0)
    chair = Image.fromarray((chair * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    alpha = alpha * (1 - np.asarray(chair).astype(np.float64) / 255)
    alpha[alpha < 0.04] = 0

    foreground = estimate_foreground_ml(rgb, alpha)
    cutout = Image.fromarray((np.dstack([np.clip(foreground, 0, 1), alpha]) * 255).astype(np.uint8), "RGBA")

    ys, xs = np.where(alpha > 0.02)
    box = (max(xs.min() - 6, 0), max(ys.min() - 6, 0), min(xs.max() + 6, width), CROP_BOTTOM)
    cutout = cutout.crop(box)
    cutout.save(OUT / f"client-cutout-{cutout.width}.webp", "WEBP", quality=84, method=6, alpha_quality=92)
    small = cutout.resize((520, round(cutout.height * 520 / cutout.width)), Image.LANCZOS)
    small.save(OUT / "client-cutout-520.webp", "WEBP", quality=82, method=6, alpha_quality=92)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    salon_scene()
    client_cutout()
