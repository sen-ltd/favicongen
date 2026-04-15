"""Command-line entry point for favicongen.

Exit codes (documented in README):

    0  success
    1  input error (file missing, unrecognized format, PNG too small)
    2  config error (bad hex color, bad output dir)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from favicongen.generator import GenerateConfig, generate


def _validate_hex(value: str) -> str:
    s = value.lstrip("#")
    if len(s) not in (3, 6):
        raise argparse.ArgumentTypeError(
            f"expected #rgb or #rrggbb, got {value!r}"
        )
    try:
        int(s, 16)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"not a valid hex color: {value!r}"
        ) from None
    if not value.startswith("#"):
        return "#" + s
    return value


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="favicongen",
        description=(
            "Generate a complete modern favicon set (ICO, PNGs, "
            "apple-touch-icon, maskable icon, webmanifest, HTML snippet) "
            "from a single SVG or PNG source."
        ),
    )
    p.add_argument("input", type=Path, help="source image (SVG or PNG >= 512x512)")
    p.add_argument(
        "--out",
        type=Path,
        default=Path("./favicons"),
        help="output directory (default: ./favicons)",
    )
    p.add_argument(
        "--name",
        default=None,
        help="PWA full name for site.webmanifest (default: input filename stem)",
    )
    p.add_argument(
        "--short-name",
        default=None,
        help="PWA short name for site.webmanifest (default: --name)",
    )
    p.add_argument(
        "--theme-color",
        type=_validate_hex,
        default="#000000",
        help="PWA theme color (default: #000000)",
    )
    p.add_argument(
        "--background",
        type=_validate_hex,
        default="#ffffff",
        help="PWA background color and maskable icon margin (default: #ffffff)",
    )
    p.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="print every generated file with its byte count",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="describe what would be generated without writing files",
    )
    return p


def _format_size(n: int) -> str:
    if n < 1024:
        return f"{n} bytes"
    kb = n / 1024
    if kb < 1024:
        return f"{kb:.1f} KB"
    return f"{kb / 1024:.1f} MB"


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    name = args.name or args.input.stem
    short_name = args.short_name or name

    cfg = GenerateConfig(
        input_path=args.input,
        output_dir=args.out,
        name=name,
        short_name=short_name,
        theme_color=args.theme_color,
        background=args.background,
        dry_run=args.dry_run,
    )

    try:
        result = generate(cfg)
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    verb = "Would generate" if args.dry_run else "Generated"
    print(f"{verb} {len(result.files)} files in {args.out}/")

    if args.verbose or args.dry_run:
        name_width = max(len(f.path.name) for f in result.files)
        for f in result.files:
            suffix = ""
            if f.path.name == "favicon.ico":
                suffix = " (16, 32, 48)"
            print(
                f"  {f.path.name:<{name_width}}  "
                f"{f.size_bytes:>7} bytes{suffix}"
            )
        total = sum(f.size_bytes for f in result.files)
        print(f"Total: {_format_size(total)}")
        if not args.dry_run:
            print(
                "\nDrop favicons.html into your <head> and you're done."
            )
    return 0
