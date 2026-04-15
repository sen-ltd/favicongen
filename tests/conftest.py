"""Shared fixtures: tiny SVG + PNG generated in-memory at test time.

We deliberately avoid committing binary fixture images — the tests
should run from a clean checkout with only source code present. Pillow
can synthesize a 512×512 solid-color PNG in microseconds, and SVG is
just a text file.
"""

from __future__ import annotations

import io
from pathlib import Path

import pytest
from PIL import Image

MINIMAL_SVG = b"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
  <rect width="100" height="100" fill="#4682b4"/>
  <circle cx="50" cy="50" r="30" fill="#ffffff"/>
</svg>
"""


@pytest.fixture
def svg_bytes() -> bytes:
    return MINIMAL_SVG


@pytest.fixture
def png_bytes_512() -> bytes:
    img = Image.new("RGBA", (512, 512), (70, 130, 180, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture
def png_bytes_small() -> bytes:
    img = Image.new("RGBA", (64, 64), (70, 130, 180, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture
def svg_file(tmp_path: Path, svg_bytes: bytes) -> Path:
    p = tmp_path / "logo.svg"
    p.write_bytes(svg_bytes)
    return p


@pytest.fixture
def png_file(tmp_path: Path, png_bytes_512: bytes) -> Path:
    p = tmp_path / "logo.png"
    p.write_bytes(png_bytes_512)
    return p


@pytest.fixture
def small_png_file(tmp_path: Path, png_bytes_small: bytes) -> Path:
    p = tmp_path / "tiny.png"
    p.write_bytes(png_bytes_small)
    return p
