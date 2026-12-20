"""Erzeugt WebP-Varianten der Fotos für eisbad.ch.

Für jedes JPEG/PNG in src/static/assets/img/ entstehen in src/static/assets/img/webp/
Varianten mit 640, 1280 und 1920 px Breite (nie breiter als das Original).
build.py findet sie und liefert sie per <picture> aus. Fotos ohne Varianten
bleiben einfach JPEG.

Braucht Pillow. Aufruf (nach neuen oder geänderten Fotos):
    python tools/webp.py            nur fehlende Varianten erzeugen
    python tools/webp.py --all      alle neu erzeugen

Ausserdem entsteht das quadratische Autorbild rolf-portrait-sq.jpg (384 x 384 px)
aus rolf-portrait.jpg, falls es fehlt.
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

IMG = Path(__file__).resolve().parent.parent / "src" / "static" / "assets" / "img"
OUT = IMG / "webp"
WIDTHS = (640, 1280, 1920)
QUALITY = 78


def author_square():
    src, dst = IMG / "rolf-portrait.jpg", IMG / "rolf-portrait-sq.jpg"
    if dst.exists() or not src.exists():
        return
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    w, h = im.size
    side = min(w, h)
    top = int((h - side) * 0.25)          # wie object-position: 50% 25%
    im = im.crop(((w - side) // 2, top, (w - side) // 2 + side, top + side)).resize((384, 384), Image.LANCZOS)
    im.save(dst, "JPEG", quality=82, optimize=True, progressive=True)
    print("neu", dst.name)


def main():
    author_square()
    OUT.mkdir(exist_ok=True)
    every = "--all" in sys.argv
    for src in sorted(p for p in IMG.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png")):
        if src.stem.endswith("-900") or src.stem == "og-eisbad":
            continue                       # Altvariante bzw. Social-Vorschau: bleiben JPEG
        im = ImageOps.exif_transpose(Image.open(src))
        im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
        w = im.width
        widths = sorted({min(x, w) for x in WIDTHS})
        for tw in widths:
            dst = OUT / f"{src.stem}-{tw}.webp"
            if dst.exists() and not every:
                continue
            th = round(im.height * tw / w)
            (im if tw == w else im.resize((tw, th), Image.LANCZOS)).save(dst, "WEBP", quality=QUALITY, method=6)
            print(f"{dst.name:44} {dst.stat().st_size // 1024:4} KB  (Original {src.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
