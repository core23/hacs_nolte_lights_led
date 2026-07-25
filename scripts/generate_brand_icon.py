"""Render the brand icon for the Nolte Kitchen Lights BLE integration.

Motif: an under-cabinet LED bar casting a warm cone of light onto a worktop.
Drawn at 4x and downsampled so the result is cleanly antialiased. The artwork is
full bleed, so the icons are square and contain no empty edges - the requirement
for https://github.com/home-assistant/brands.

Usage (requires Pillow):

    python3 scripts/generate_brand_icon.py custom_components/nolte_kitchen_lights_ble/brand
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

DESIGN = 512
S = 4  # supersampling factor
N = DESIGN * S

DARK = (59, 70, 80, 255)  # #3B4650 - fixture + worktop
LED = (255, 214, 150, 255)  # #FFD696 - emitter face
CONE = (255, 178, 74)  # #FFB24A - light


def s(*values: float) -> tuple[int, ...]:
    return tuple(round(v * S) for v in values)


def rounded(draw: ImageDraw.ImageDraw, box, radius, fill, corners=None) -> None:
    draw.rounded_rectangle(s(*box), radius=round(radius * S), fill=fill, corners=corners)


def main(out_dir: Path) -> None:
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))

    # --- cone of light: vertical alpha ramp masked by a trapezoid ---------
    cone_poly = [(116, 104), (396, 104), (488, 446), (24, 446)]
    mask = Image.new("L", (N, N), 0)
    ImageDraw.Draw(mask).polygon([s(*p) for p in cone_poly], fill=255)

    ramp = Image.new("L", (1, N))
    top, bottom = round(104 * S), round(446 * S)
    for y in range(N):
        if y <= top:
            a = 175
        elif y >= bottom:
            a = 0
        else:
            t = (y - top) / (bottom - top)
            a = round(175 * (1 - t) ** 2.1)
        ramp.putpixel((0, y), a)
    ramp = ramp.resize((N, N))

    cone_alpha = Image.new("L", (N, N), 0)
    cone_alpha.paste(ramp, (0, 0), mask)
    cone_alpha = cone_alpha.filter(ImageFilter.GaussianBlur(1.2 * S))

    # brighter rims along the beam edges, so it reads as light and not as a solid
    rims = Image.new("L", (N, N), 0)
    rim_draw = ImageDraw.Draw(rims)
    for a, b in ((cone_poly[0], cone_poly[3]), (cone_poly[1], cone_poly[2])):
        rim_draw.line([s(*a), s(*b)], fill=255, width=round(7 * S))
    rims = rims.filter(ImageFilter.GaussianBlur(2.5 * S))
    rims.paste(Image.new("L", (N, N), 0), (0, 0), ImageChops.invert(mask))
    rims = ImageChops.multiply(rims, ramp.point(lambda v: min(255, round(v * 1.45))))
    cone_alpha = ImageChops.lighter(cone_alpha, rims)

    img.paste(Image.new("RGBA", (N, N), (*CONE, 255)), (0, 0), cone_alpha)

    # --- pool of light on the worktop ------------------------------------
    pool = Image.new("L", (N, N), 0)
    ImageDraw.Draw(pool).ellipse(s(52, 420, 460, 474), fill=205)
    pool = pool.filter(ImageFilter.GaussianBlur(8 * S))
    img.paste(Image.new("RGBA", (N, N), (*CONE, 255)), (0, 0), pool)

    # --- solid parts ------------------------------------------------------
    draw = ImageDraw.Draw(img)
    # worktop: full width, flush with the bottom edge
    rounded(draw, (0, 446, 512, 512), 16, DARK, corners=(True, True, False, False))
    rounded(draw, (116, 78, 396, 110), 12, LED)  # emitter face
    # fixture housing: flush with the top edge
    rounded(draw, (100, 0, 412, 86), 16, DARK, corners=(False, False, True, True))

    for size in (512, 256):
        icon = img.resize((size, size), Image.LANCZOS)
        name = "icon@2x.png" if size == 512 else "icon.png"
        icon.save(out_dir / name, optimize=True)
        print(f"wrote {out_dir / name} ({size}x{size}) bbox={icon.getbbox()}")


if __name__ == "__main__":
    target = Path(sys.argv[1])
    target.mkdir(parents=True, exist_ok=True)
    main(target)
