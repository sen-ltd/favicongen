"""Magic-byte detection for supported input formats.

We accept SVG and PNG. SVG is XML and has no fixed binary signature, so we
sniff for the ``<svg`` token in the first few hundred bytes (after skipping
an optional UTF-8 BOM, XML declaration, or DOCTYPE). PNG is a strict
8-byte magic number.
"""

from __future__ import annotations

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def detect_format(data: bytes) -> str:
    """Return ``"png"``, ``"svg"``, or raise ``ValueError``.

    Only the head of the buffer is inspected — we do not need the whole
    file to identify the format.
    """
    if not data:
        raise ValueError("empty input")

    if data[:8] == PNG_MAGIC:
        return "png"

    # Strip UTF-8 BOM if present.
    head = data[:1024]
    if head.startswith(b"\xef\xbb\xbf"):
        head = head[3:]

    # Quick path: literal "<svg" anywhere in the head.
    lower = head.lower()
    if b"<svg" in lower:
        return "svg"

    # Accept XML declarations / DOCTYPE that precede <svg but exceed our
    # 1024-byte window only in pathological cases. If the file starts
    # with "<?xml" or "<!DOCTYPE" but we didn't see <svg, treat as SVG
    # only if the doctype mentions svg.
    if lower.lstrip().startswith((b"<?xml", b"<!doctype")) and b"svg" in lower:
        return "svg"

    raise ValueError("unrecognized input format (expected SVG or PNG)")
