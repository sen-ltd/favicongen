"""webmanifest (PWA) and copy-paste HTML snippet generation.

The webmanifest is a small JSON blob that tells browsers what to do
when a user installs the site as a PWA — name, theme color, and an
``icons`` array pointing at the PNGs we just generated. The HTML
snippet is the ``<link rel>`` set you paste into ``<head>``; getting
this list right is almost more valuable than generating the images,
because most teams forget at least one tag.
"""

from __future__ import annotations

import json
from dataclasses import dataclass


@dataclass(frozen=True)
class ManifestConfig:
    name: str
    short_name: str
    theme_color: str = "#000000"
    background_color: str = "#ffffff"


def build_webmanifest(cfg: ManifestConfig) -> str:
    """Return the contents of ``site.webmanifest`` as a pretty JSON string.

    The icon list is fixed — we always emit 192, 512, and a maskable
    512 because that is the minimum PWA-installability set that Chrome
    and Safari will both accept.
    """
    data = {
        "name": cfg.name,
        "short_name": cfg.short_name,
        "icons": [
            {
                "src": "favicon-192x192.png",
                "sizes": "192x192",
                "type": "image/png",
            },
            {
                "src": "favicon-512x512.png",
                "sizes": "512x512",
                "type": "image/png",
            },
            {
                "src": "icon-maskable-512.png",
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "maskable",
            },
        ],
        "theme_color": cfg.theme_color,
        "background_color": cfg.background_color,
        "display": "standalone",
    }
    return json.dumps(data, indent=2) + "\n"


def build_html_snippet(cfg: ManifestConfig) -> str:
    """Return the copy-paste ``<link>`` block for ``<head>``.

    The order matters a little: we put the SVG-style ``icon`` references
    before the PNG ones so SVG-aware browsers pick those first, and the
    apple-touch-icon before the manifest so iOS home-screen pinning
    works even when the manifest is ignored.
    """
    theme = cfg.theme_color
    lines = [
        '<link rel="icon" type="image/x-icon" href="favicon.ico">',
        '<link rel="icon" type="image/png" sizes="16x16" href="favicon-16x16.png">',
        '<link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png">',
        '<link rel="icon" type="image/png" sizes="48x48" href="favicon-48x48.png">',
        '<link rel="icon" type="image/png" sizes="96x96" href="favicon-96x96.png">',
        '<link rel="icon" type="image/png" sizes="192x192" href="favicon-192x192.png">',
        '<link rel="icon" type="image/png" sizes="512x512" href="favicon-512x512.png">',
        '<link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">',
        '<link rel="manifest" href="site.webmanifest">',
        f'<meta name="theme-color" content="{theme}">',
    ]
    return "\n".join(lines) + "\n"
