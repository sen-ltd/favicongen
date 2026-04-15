from __future__ import annotations

import pytest
from PIL import Image

from favicongen.masks import CANVAS_SIZE, SAFE_ZONE_SIZE, build_maskable


def test_build_maskable_dimensions() -> None:
    src = Image.new("RGBA", (512, 512), (255, 0, 0, 255))
    out = build_maskable(src)
    assert out.size == (CANVAS_SIZE, CANVAS_SIZE)


def test_safe_zone_is_smaller_than_canvas() -> None:
    # Safe zone must leave margin on both sides.
    assert SAFE_ZONE_SIZE < CANVAS_SIZE
    margin = (CANVAS_SIZE - SAFE_ZONE_SIZE) // 2
    assert margin > 0


def test_background_fills_corners() -> None:
    src = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
    out = build_maskable(src, background="#00ff00")
    # Top-left corner pixel must be background, never the source.
    assert out.getpixel((0, 0)) == (0, 255, 0, 255)


def test_source_centered_in_canvas() -> None:
    src = Image.new("RGBA", (200, 200), (255, 0, 0, 255))
    out = build_maskable(src, background="#0000ff")
    # Center pixel comes from the (scaled-up) source, so red.
    cx = CANVAS_SIZE // 2
    assert out.getpixel((cx, cx))[0] > 200  # red dominant


def test_build_maskable_rejects_bad_hex() -> None:
    src = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
    with pytest.raises(ValueError):
        build_maskable(src, background="not-a-color")


def test_build_maskable_zero_size_rejected() -> None:
    src = Image.new("RGBA", (0, 0))
    with pytest.raises(ValueError):
        build_maskable(src)
