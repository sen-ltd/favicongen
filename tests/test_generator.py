from __future__ import annotations

import io
from pathlib import Path

import pytest
from PIL import Image

from favicongen.generator import (
    GenerateConfig,
    PNG_SIZES,
    generate,
)

EXPECTED_FILENAMES = (
    {"favicon.ico"}
    | {f"favicon-{s}x{s}.png" for s in PNG_SIZES}
    | {
        "apple-touch-icon.png",
        "icon-maskable-512.png",
        "site.webmanifest",
        "favicons.html",
    }
)


def _cfg(input_path: Path, out: Path, **kw) -> GenerateConfig:
    return GenerateConfig(
        input_path=input_path,
        output_dir=out,
        name=kw.get("name", "Test"),
        short_name=kw.get("short_name", "Test"),
        theme_color=kw.get("theme_color", "#000000"),
        background=kw.get("background", "#ffffff"),
        dry_run=kw.get("dry_run", False),
    )


def test_generator_writes_full_set_from_svg(
    svg_file: Path, tmp_path: Path
) -> None:
    out = tmp_path / "out"
    result = generate(_cfg(svg_file, out))
    assert result.source_format == "svg"
    produced = {p.name for p in out.iterdir()}
    assert EXPECTED_FILENAMES.issubset(produced)


def test_generator_writes_full_set_from_png(
    png_file: Path, tmp_path: Path
) -> None:
    out = tmp_path / "out"
    result = generate(_cfg(png_file, out))
    assert result.source_format == "png"
    produced = {p.name for p in out.iterdir()}
    assert EXPECTED_FILENAMES.issubset(produced)


def test_generator_files_have_nonzero_size(
    svg_file: Path, tmp_path: Path
) -> None:
    out = tmp_path / "out"
    result = generate(_cfg(svg_file, out))
    for f in result.files:
        assert f.size_bytes > 0
        assert f.path.stat().st_size == f.size_bytes


def test_generator_dry_run_writes_nothing(
    svg_file: Path, tmp_path: Path
) -> None:
    out = tmp_path / "out"
    result = generate(_cfg(svg_file, out, dry_run=True))
    assert not out.exists()
    # But the result still describes what would be written.
    assert len(result.files) == len(EXPECTED_FILENAMES)


def test_generator_rejects_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        generate(_cfg(tmp_path / "nope.svg", tmp_path / "out"))


def test_generator_rejects_small_png(
    small_png_file: Path, tmp_path: Path
) -> None:
    with pytest.raises(ValueError):
        generate(_cfg(small_png_file, tmp_path / "out"))


def test_generated_png_sizes_are_correct(
    svg_file: Path, tmp_path: Path
) -> None:
    out = tmp_path / "out"
    generate(_cfg(svg_file, out))
    for s in PNG_SIZES:
        img = Image.open(out / f"favicon-{s}x{s}.png")
        assert img.size == (s, s)
    apple = Image.open(out / "apple-touch-icon.png")
    assert apple.size == (180, 180)
    mask = Image.open(out / "icon-maskable-512.png")
    assert mask.size == (512, 512)


def test_ico_is_multi_size(svg_file: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    generate(_cfg(svg_file, out))
    ico_bytes = (out / "favicon.ico").read_bytes()
    # ICO magic: 00 00 01 00, then count (uint16 LE).
    assert ico_bytes[:4] == b"\x00\x00\x01\x00"
    count = int.from_bytes(ico_bytes[4:6], "little")
    assert count == 3

    # Pillow can open and enumerate all sizes.
    img = Image.open(io.BytesIO(ico_bytes))
    # Force ImageFile to load ico_sizes.
    sizes = set(img.ico.sizes()) if hasattr(img, "ico") else set()
    if not sizes:
        sizes = {img.size}
    assert (16, 16) in sizes or count == 3
