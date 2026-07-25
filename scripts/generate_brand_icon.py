"""Render the brand icons for the Nolte Kitchen Lights BLE integration.

Motif: an under-cabinet LED bar casting a warm cone of light onto a worktop.
Drawn at 4x and downsampled so the result is cleanly antialiased. The artwork is
full bleed, so the icons are square and contain no empty edges - the requirement
for https://github.com/home-assistant/brands.

Two variants are rendered. The default one carries dark housing and worktop for
light backgrounds; the `dark_` variant lightens them so the icon keeps its
contrast on the dark Home Assistant theme.

Usage (requires Pillow):

    python3 scripts/generate_brand_icon.py custom_components/nolte_kitchen_lights_ble/brand
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

DESIGN = 512
S = 4  # supersampling factor
N = DESIGN * S

CONE_POLY = [(116, 104), (396, 104), (488, 446), (24, 446)]
CONE_TOP, CONE_BOTTOM = 104, 446


@dataclass(frozen=True)
class Palette:
    """Colours of one icon variant."""

    prefix: str
    body: tuple[int, int, int]  # fixture housing + worktop
    emitter: tuple[int, int, int]  # lit face of the LED bar
    light: tuple[int, int, int]  # beam and pool of light
    beam_alpha: int


VARIANTS = (
    Palette(prefix="", body=(59, 70, 80), emitter=(255, 214, 150), light=(255, 178, 74), beam_alpha=175),
    Palette(
        prefix="dark_",
        body=(148, 162, 175),
        emitter=(255, 224, 173),
        light=(255, 186, 92),
        beam_alpha=190,
    ),
)


def s(*values: float) -> tuple[int, ...]:
    return tuple(round(v * S) for v in values)


def rounded(draw: ImageDraw.ImageDraw, box, radius, fill, corners=None) -> None:
    draw.rounded_rectangle(s(*box), radius=round(radius * S), fill=fill, corners=corners)


def beam_ramp(peak: int) -> Image.Image:
    """Vertical alpha gradient: brightest at the emitter, gone at the worktop."""
    ramp = Image.new("L", (1, N))
    top, bottom = round(CONE_TOP * S), round(CONE_BOTTOM * S)
    for y in range(N):
        if y <= top:
            a = peak
        elif y >= bottom:
            a = 0
        else:
            t = (y - top) / (bottom - top)
            a = round(peak * (1 - t) ** 2.1)
        ramp.putpixel((0, y), a)
    return ramp.resize((N, N))


def render(palette: Palette) -> Image.Image:
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    light = Image.new("RGBA", (N, N), (*palette.light, 255))

    # --- cone of light: alpha ramp masked by a trapezoid ------------------
    mask = Image.new("L", (N, N), 0)
    ImageDraw.Draw(mask).polygon([s(*p) for p in CONE_POLY], fill=255)

    ramp = beam_ramp(palette.beam_alpha)
    cone_alpha = Image.new("L", (N, N), 0)
    cone_alpha.paste(ramp, (0, 0), mask)
    cone_alpha = cone_alpha.filter(ImageFilter.GaussianBlur(1.2 * S))

    # brighter rims along the beam edges, so it reads as light and not as a solid
    rims = Image.new("L", (N, N), 0)
    rim_draw = ImageDraw.Draw(rims)
    for a, b in ((CONE_POLY[0], CONE_POLY[3]), (CONE_POLY[1], CONE_POLY[2])):
        rim_draw.line([s(*a), s(*b)], fill=255, width=round(7 * S))
    rims = rims.filter(ImageFilter.GaussianBlur(2.5 * S))
    rims.paste(Image.new("L", (N, N), 0), (0, 0), ImageChops.invert(mask))
    rims = ImageChops.multiply(rims, ramp.point(lambda v: min(255, round(v * 1.45))))
    cone_alpha = ImageChops.lighter(cone_alpha, rims)

    img.paste(light, (0, 0), cone_alpha)

    # --- pool of light on the worktop -------------------------------------
    pool = Image.new("L", (N, N), 0)
    ImageDraw.Draw(pool).ellipse(s(52, 420, 460, 474), fill=205)
    img.paste(light, (0, 0), pool.filter(ImageFilter.GaussianBlur(8 * S)))

    # --- solid parts -------------------------------------------------------
    draw = ImageDraw.Draw(img)
    body = (*palette.body, 255)
    # worktop: full width, flush with the bottom edge
    rounded(draw, (0, 446, 512, 512), 16, body, corners=(True, True, False, False))
    rounded(draw, (116, 78, 396, 110), 12, (*palette.emitter, 255))  # emitter face
    # fixture housing: flush with the top edge
    rounded(draw, (100, 0, 412, 86), 16, body, corners=(False, False, True, True))

    return img


def main(out_dir: Path) -> None:
    for palette in VARIANTS:
        art = render(palette)
        for size in (512, 256):
            suffix = "@2x" if size == 512 else ""
            path = out_dir / f"{palette.prefix}icon{suffix}.png"
            icon = art.resize((size, size), Image.LANCZOS)
            icon.save(path, optimize=True)
            print(f"wrote {path} ({size}x{size}) bbox={icon.getbbox()}")


if __name__ == "__main__":
    target = Path(sys.argv[1])
    target.mkdir(parents=True, exist_ok=True)
    main(target)
