"""Top-level generator: decide which files to produce, render, write.

``generate()`` is the one entry point the CLI calls. It takes a
``GenerateConfig``, does the rendering, and returns a list of
``GeneratedFile`` records describing what was produced. In ``--dry-run``
mode no bytes are written; the records still describe the planned
output so ``--verbose`` can print them.
"""

from __future__ import annotations

import io
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image

from favicongen.detector import detect_format
from favicongen.manifest import (
    ManifestConfig,
    build_html_snippet,
    build_webmanifest,
)
from favicongen.masks import build_maskable
from favicongen.renderer import load_png, render_at_size

PNG_SIZES: tuple[int, ...] = (16, 32, 48, 64, 96, 128, 192, 256, 512)
ICO_SIZES: tuple[int, ...] = (16, 32, 48)
APPLE_TOUCH_SIZE = 180
MASKABLE_SIZE = 512


@dataclass
class GenerateConfig:
    input_path: Path
    output_dir: Path
    name: str
    short_name: str
    theme_color: str = "#000000"
    background: str = "#ffffff"
    dry_run: bool = False


@dataclass
class GeneratedFile:
    path: Path
    size_bytes: int
    description: str = ""


@dataclass
class GenerateResult:
    files: list[GeneratedFile] = field(default_factory=list)
    source_format: str = ""


def _png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def _ico_bytes(images_by_size: dict[int, Image.Image]) -> bytes:
    """Build a multi-size ICO containing the given sizes.

    Pillow's ICO writer accepts a ``sizes=`` keyword that, given a
    large source image, emits each requested size internally. We pass
    it the largest image we have (48×48) and list all the sizes so
    Pillow can do its own resize — that gives us one self-contained
    ICO with 16, 32, and 48 pixel variants.
    """
    base = images_by_size[max(images_by_size)]
    buf = io.BytesIO()
    base.save(
        buf,
        format="ICO",
        sizes=[(s, s) for s in sorted(images_by_size)],
    )
    return buf.getvalue()


def generate(cfg: GenerateConfig) -> GenerateResult:
    """Render the full favicon set described by ``cfg``.

    Raises ``FileNotFoundError`` if the input doesn't exist and
    ``ValueError`` for unusable input (unrecognized format, too-small
    PNG, bad config values).
    """
    if not cfg.input_path.is_file():
        raise FileNotFoundError(f"input file not found: {cfg.input_path}")

    data = cfg.input_path.read_bytes()
    fmt = detect_format(data)

    # Decode PNG once so every target size reuses the same image.
    cached_png: Image.Image | None = None
    if fmt == "png":
        cached_png = load_png(data)

    # Render every PNG we'll need for the ICO and the named PNGs.
    # For SVG input, each call rasterizes at the target size — which is
    # the whole point of using a vector rasterizer.
    rendered: dict[int, Image.Image] = {}
    all_sizes = set(PNG_SIZES) | set(ICO_SIZES) | {APPLE_TOUCH_SIZE}
    for size in sorted(all_sizes):
        rendered[size] = render_at_size(
            data, fmt, size, cached_png=cached_png
        )

    # Build maskable from the largest-available source image (SVG: 512
    # rendered directly; PNG: 512 downscale from the original).
    maskable = build_maskable(rendered[512], background=cfg.background)

    # Assemble manifest + html.
    mcfg = ManifestConfig(
        name=cfg.name,
        short_name=cfg.short_name,
        theme_color=cfg.theme_color,
        background_color=cfg.background,
    )
    webmanifest_text = build_webmanifest(mcfg)
    html_text = build_html_snippet(mcfg)

    # Stage output bytes in memory so --dry-run can report sizes too.
    out_bytes: dict[str, bytes] = {}

    ico_sources = {s: rendered[s] for s in ICO_SIZES}
    out_bytes["favicon.ico"] = _ico_bytes(ico_sources)
    for size in PNG_SIZES:
        out_bytes[f"favicon-{size}x{size}.png"] = _png_bytes(rendered[size])
    out_bytes["apple-touch-icon.png"] = _png_bytes(rendered[APPLE_TOUCH_SIZE])
    out_bytes["icon-maskable-512.png"] = _png_bytes(maskable)
    out_bytes["site.webmanifest"] = webmanifest_text.encode("utf-8")
    out_bytes["favicons.html"] = html_text.encode("utf-8")

    result = GenerateResult(source_format=fmt)
    out_dir = cfg.output_dir

    if not cfg.dry_run:
        out_dir.mkdir(parents=True, exist_ok=True)

    # Output order is the order they'll be printed in --verbose.
    ordered_names = (
        ["favicon.ico"]
        + [f"favicon-{s}x{s}.png" for s in PNG_SIZES]
        + [
            "apple-touch-icon.png",
            "icon-maskable-512.png",
            "site.webmanifest",
            "favicons.html",
        ]
    )

    for name in ordered_names:
        blob = out_bytes[name]
        path = out_dir / name
        if not cfg.dry_run:
            path.write_bytes(blob)
        result.files.append(
            GeneratedFile(path=path, size_bytes=len(blob), description="")
        )

    return result
