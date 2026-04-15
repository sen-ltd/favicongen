from __future__ import annotations

import pytest

from favicongen.renderer import (
    downscale_png,
    load_png,
    render_at_size,
    render_svg,
)


@pytest.mark.parametrize("size", [16, 32, 48, 96, 192, 512])
def test_render_svg_produces_exact_square(svg_bytes: bytes, size: int) -> None:
    img = render_svg(svg_bytes, size)
    assert img.size == (size, size)
    assert img.mode == "RGBA"


def test_render_svg_rejects_zero_size(svg_bytes: bytes) -> None:
    with pytest.raises(ValueError):
        render_svg(svg_bytes, 0)


def test_load_png_accepts_512(png_bytes_512: bytes) -> None:
    img = load_png(png_bytes_512)
    assert img.size == (512, 512)


def test_load_png_rejects_small(png_bytes_small: bytes) -> None:
    with pytest.raises(ValueError, match="at least 512"):
        load_png(png_bytes_small)


@pytest.mark.parametrize("size", [16, 32, 64, 128, 256])
def test_downscale_png_hits_target(png_bytes_512: bytes, size: int) -> None:
    src = load_png(png_bytes_512)
    out = downscale_png(src, size)
    assert out.size == (size, size)


def test_render_at_size_svg_dispatch(svg_bytes: bytes) -> None:
    img = render_at_size(svg_bytes, "svg", 64)
    assert img.size == (64, 64)


def test_render_at_size_png_dispatch(png_bytes_512: bytes) -> None:
    img = render_at_size(png_bytes_512, "png", 96)
    assert img.size == (96, 96)


def test_render_at_size_rejects_unknown() -> None:
    with pytest.raises(ValueError):
        render_at_size(b"x", "bmp", 32)
