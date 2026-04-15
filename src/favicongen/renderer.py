"""Render SVG or PNG input to a PIL Image at a given target size.

Key design point: SVG is rendered *directly at the target size* for each
requested output. Rasterizing the SVG once at 512×512 and then downscaling
to 16×16 with Lanczos looks noticeably worse than letting the vector
rasterizer produce a 16×16 pixel grid from the original paths — the
latter places stem widths on pixel boundaries.

PNG input is decoded once and then downscaled per target size using
Pillow's ``Image.LANCZOS`` resampling filter, which is the highest quality
option for photographic-style images.
"""

from __future__ import annotations

import io

from PIL import Image

# ``cairosvg`` is the canonical SVG rasterizer we ship. We explored
# ``resvg-py`` (tiny Rust binary, no C deps) but musl-libc wheels were
# not available for every target at the time we built this, so we take
# the reliability of cairosvg over the ~50 MB of extra image weight.
import cairosvg  # type: ignore[import-untyped]


def render_svg(svg_bytes: bytes, size: int) -> Image.Image:
    """Rasterize SVG to a square PIL Image of ``size × size`` pixels.

    The SVG is handed to cairosvg with ``output_width``/``output_height``
    set to the target size so the vector paths are hinted against the
    destination pixel grid.
    """
    if size <= 0:
        raise ValueError(f"size must be positive, got {size}")

    png_bytes = cairosvg.svg2png(
        bytestring=svg_bytes,
        output_width=size,
        output_height=size,
    )
    if png_bytes is None:
        raise RuntimeError("cairosvg returned no output")
    img = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    if img.size != (size, size):
        # cairosvg can occasionally produce an off-by-one on non-square
        # viewBoxes. Normalize so callers never have to worry about it.
        img = img.resize((size, size), Image.LANCZOS)
    return img


def load_png(png_bytes: bytes, min_size: int = 512) -> Image.Image:
    """Decode a PNG input, enforce minimum dimensions, return RGBA image.

    Raises ``ValueError`` if the source is smaller than ``min_size`` on
    either axis — scaling up a tiny PNG is the #1 cause of blurry
    favicons and we refuse to participate.
    """
    img = Image.open(io.BytesIO(png_bytes))
    img.load()
    if img.width < min_size or img.height < min_size:
        raise ValueError(
            f"PNG input must be at least {min_size}x{min_size}, "
            f"got {img.width}x{img.height}. Provide a larger source "
            f"or use an SVG."
        )
    return img.convert("RGBA")


def downscale_png(img: Image.Image, size: int) -> Image.Image:
    """Return a square ``size × size`` downscale of ``img`` via Lanczos.

    The source is center-cropped to a square first so that non-square
    logos don't stretch.
    """
    if size <= 0:
        raise ValueError(f"size must be positive, got {size}")

    # Center-crop to square.
    w, h = img.size
    if w != h:
        side = min(w, h)
        left = (w - side) // 2
        top = (h - side) // 2
        img = img.crop((left, top, left + side, top + side))

    return img.resize((size, size), Image.LANCZOS)


def render_at_size(
    source_bytes: bytes,
    source_format: str,
    size: int,
    *,
    cached_png: Image.Image | None = None,
) -> Image.Image:
    """Dispatch: render either SVG or PNG input at the requested size.

    ``cached_png`` lets the generator decode the PNG input once and then
    reuse the decoded image for every target size — we don't want to
    re-parse PNG bytes ten times in a row.
    """
    if source_format == "svg":
        return render_svg(source_bytes, size)
    if source_format == "png":
        img = cached_png if cached_png is not None else load_png(source_bytes)
        return downscale_png(img, size)
    raise ValueError(f"unknown source format: {source_format}")
