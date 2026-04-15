"""Maskable icon safe-zone padding.

The W3C maskable icon spec reserves an 80% diameter circle in the center
of the icon as the "safe zone": Android may clip everything outside it
to match the device theme (circle, squircle, rounded square, etc.). The
canonical recommendation is to keep all meaningful content inside a
centered 410×410 box within a 512×512 canvas.

We implement that by scaling the source icon down so it fits inside the
safe zone, centering it on a ``background``-colored canvas, and padding
the rest. That guarantees nothing important gets clipped regardless of
which mask shape the OS picks.
"""

from __future__ import annotations

from PIL import Image

CANVAS_SIZE = 512
SAFE_ZONE_SIZE = 410


def _parse_hex(color: str) -> tuple[int, int, int, int]:
    """Parse ``#rrggbb`` or ``#rgb`` into an RGBA 4-tuple (alpha = 255)."""
    s = color.lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        raise ValueError(f"invalid hex color: {color!r}")
    try:
        r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    except ValueError as exc:
        raise ValueError(f"invalid hex color: {color!r}") from exc
    return (r, g, b, 255)


def build_maskable(source: Image.Image, background: str = "#ffffff") -> Image.Image:
    """Produce a 512×512 maskable icon with a 410×410 safe zone.

    ``source`` is any RGBA image; it will be letterboxed to fit inside
    the safe zone. ``background`` fills the margin so the icon can still
    be displayed full-bleed on non-masking surfaces.
    """
    bg_rgba = _parse_hex(background)
    canvas = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), bg_rgba)

    # Fit source into SAFE_ZONE_SIZE square without distortion.
    src = source.convert("RGBA")
    w, h = src.size
    if w == 0 or h == 0:
        raise ValueError("source image has zero dimension")

    scale = SAFE_ZONE_SIZE / max(w, h)
    new_w = max(1, int(round(w * scale)))
    new_h = max(1, int(round(h * scale)))
    resized = src.resize((new_w, new_h), Image.LANCZOS)

    offset_x = (CANVAS_SIZE - new_w) // 2
    offset_y = (CANVAS_SIZE - new_h) // 2

    canvas.alpha_composite(resized, dest=(offset_x, offset_y))
    return canvas
