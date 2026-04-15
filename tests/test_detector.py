from __future__ import annotations

import pytest

from favicongen.detector import detect_format


def test_detects_png_by_magic(png_bytes_512: bytes) -> None:
    assert detect_format(png_bytes_512) == "png"


def test_detects_svg_with_xml_decl(svg_bytes: bytes) -> None:
    assert detect_format(svg_bytes) == "svg"


def test_detects_svg_without_xml_decl() -> None:
    data = b'<svg xmlns="http://www.w3.org/2000/svg"><rect/></svg>'
    assert detect_format(data) == "svg"


def test_detects_svg_with_utf8_bom() -> None:
    data = b"\xef\xbb\xbf<svg></svg>"
    assert detect_format(data) == "svg"


def test_rejects_empty_input() -> None:
    with pytest.raises(ValueError):
        detect_format(b"")


def test_rejects_unknown_format() -> None:
    with pytest.raises(ValueError):
        detect_format(b"GIF89a\x00\x00")
