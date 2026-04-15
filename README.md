# favicongen

One-command favicon set generator. Takes a single SVG or high-res PNG and
produces the full list of icons a modern website actually needs —
multi-size `.ico`, nine PNGs, `apple-touch-icon.png`, a maskable PWA
icon with proper safe-zone padding, `site.webmanifest`, and a
copy-paste `favicons.html` snippet for your `<head>`.

## Why

The modern favicon set is larger than most people think. A correct
install wants:

- `favicon.ico` with 16/32/48 embedded sizes (still needed for
  Windows/older browsers)
- PNG variants at 16, 32, 48, 64, 96, 128, 192, 256, 512
- `apple-touch-icon.png` at 180×180 for iOS home-screen pinning
- A maskable PNG (512×512, 80% safe zone) so Android PWAs don't clip
  your logo
- `site.webmanifest` for PWA installability
- An HTML `<link rel>` block that references them all in the right
  order

RealFaviconGenerator does this, but it's a hosted web app you paste
your logo into. ImageMagick can do it with an incantation that takes
twenty minutes to get right. Most teams end up with half a favicon set.

`favicongen` is a tiny CLI that produces the whole thing in one command
and puts a copy-paste HTML snippet in the output directory so you can't
forget half the list.

## Install

```bash
pip install favicongen
```

Or run it as a container (no Python on your host required):

```bash
docker run --rm -v "$PWD:/work" favicongen logo.svg --out ./favicons
```

## Usage

```bash
favicongen <input> [--out DIR] [--name NAME] [--short-name NAME] \
           [--theme-color HEX] [--background HEX] \
           [--verbose] [--dry-run]
```

`<input>` must be an SVG or a PNG at least 512×512. Output defaults to
`./favicons/`.

### Examples

```bash
# Basic — just produce a full set from an SVG logo.
favicongen logo.svg

# With PWA metadata.
favicongen logo.svg \
    --name "Acme Inc" \
    --short-name Acme \
    --theme-color "#0f172a" \
    --background "#ffffff"

# See what would be produced without writing anything.
favicongen logo.svg --dry-run
```

## What you get

```
favicons/
├── favicon.ico              # multi-size (16, 32, 48)
├── favicon-16x16.png
├── favicon-32x32.png
├── favicon-48x48.png
├── favicon-64x64.png
├── favicon-96x96.png
├── favicon-128x128.png
├── favicon-192x192.png
├── favicon-256x256.png
├── favicon-512x512.png
├── apple-touch-icon.png     # 180×180
├── icon-maskable-512.png    # 410×410 safe zone
├── site.webmanifest
└── favicons.html            # copy-paste <link rel> block
```

Drop the contents of `favicons.html` into your `<head>` and you're done.

## Why SVG input is better than PNG

When input is SVG, each output size is rasterized *directly* from the
source vector at that target resolution. This is visibly sharper at
small sizes (16, 32) than the alternative of rasterizing once at 512
and downscaling, because stem widths get placed on pixel boundaries.

When input is PNG, `favicongen` refuses anything smaller than 512×512
and downscales with Lanczos for every target. That's as good as it gets
for raster input — start with a vector if you care.

## Exit codes

| Code | Meaning                                                    |
|------|------------------------------------------------------------|
| 0    | Success                                                    |
| 1    | Input error (file missing, unrecognized format, PNG < 512) |
| 2    | Config error (bad hex color, unwritable output dir)        |

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT

<!-- sen-publish:links -->
## Links

- 📝 dev.to: https://dev.to/sendotltd/whats-actually-in-a-modern-favicon-set-and-why-everyone-gets-it-wrong-143j
<!-- /sen-publish:links -->
