from __future__ import annotations

import json

from favicongen.manifest import (
    ManifestConfig,
    build_html_snippet,
    build_webmanifest,
)


def test_webmanifest_parses_as_json() -> None:
    cfg = ManifestConfig(name="Example", short_name="Ex")
    data = json.loads(build_webmanifest(cfg))
    assert data["name"] == "Example"
    assert data["short_name"] == "Ex"
    assert data["display"] == "standalone"


def test_webmanifest_has_maskable_icon() -> None:
    cfg = ManifestConfig(name="X", short_name="X")
    data = json.loads(build_webmanifest(cfg))
    purposes = [ic.get("purpose") for ic in data["icons"]]
    assert "maskable" in purposes


def test_webmanifest_icon_sizes_listed() -> None:
    cfg = ManifestConfig(name="X", short_name="X")
    data = json.loads(build_webmanifest(cfg))
    sizes = {ic["sizes"] for ic in data["icons"]}
    assert "192x192" in sizes
    assert "512x512" in sizes


def test_html_snippet_has_all_link_tags() -> None:
    cfg = ManifestConfig(name="X", short_name="X", theme_color="#123456")
    html = build_html_snippet(cfg)
    for frag in (
        'rel="icon"',
        "favicon.ico",
        "favicon-16x16.png",
        "favicon-32x32.png",
        "favicon-192x192.png",
        "apple-touch-icon",
        'rel="manifest"',
        "#123456",
    ):
        assert frag in html, f"missing: {frag}"


def test_theme_color_reflected_in_manifest() -> None:
    cfg = ManifestConfig(name="X", short_name="X", theme_color="#abcdef")
    data = json.loads(build_webmanifest(cfg))
    assert data["theme_color"] == "#abcdef"
