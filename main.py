#!/usr/bin/env python3
"""Hamster vs. Croissant: The Wordless Rescue — delivery script.

The picture tells the story without a single word; this script just
makes sure the picture that reaches the judges is intact.  It reads
``entry.png`` sitting beside it, walks the PNG chunk list to confirm
the file is structurally sound and sized as required, and only then
writes the copy to ``/output/entry.png``.

I parse the chunk stream by hand (length, type, data, CRC) instead of
pulling in an imaging library: the checks I need — signature, IHDR
dimensions, a terminating IEND, and the 1 MiB cap — are all visible at
that level, and a hand-rolled walker doubles as a truncation detector.
"""

import binascii
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARTWORK = HERE / "entry.png"
OUTPUT = Path("/output/entry.png")

SIGNATURE = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])
SIZE_CAP = 1 << 20               # 1 MiB, inclusive
WANTED = (1024, 1024)            # square canvas, width x height


@dataclass
class PngReport:
    width: int
    height: int
    byte_count: int
    chunk_types: list


class InvalidPng(Exception):
    """Raised when the artwork fails one of the delivery checks."""


def examine(raw):
    """Check raw PNG bytes and summarise what was found.

    The walk goes chunk by chunk: each chunk announces its payload
    length and a four-letter type, followed by the payload and a CRC.
    IHDR must come first and carries the canvas dimensions in its
    opening eight bytes; IEND must be present to close the stream.
    """
    if len(raw) > SIZE_CAP:
        raise InvalidPng(f"{len(raw)} bytes exceeds the {SIZE_CAP}-byte cap")
    if raw[:8] != SIGNATURE:
        raise InvalidPng("missing PNG signature")

    offset = 8
    seen = []
    dimensions = None
    while offset + 8 <= len(raw):
        length = int.from_bytes(raw[offset:offset + 4], "big")
        kind = raw[offset + 4:offset + 8]
        payload_start = offset + 8
        payload_end = payload_start + length
        if payload_end + 4 > len(raw):      # payload plus CRC must fit
            raise InvalidPng(f"chunk {kind!r} runs past end of file")
        # Revision: verify each chunk's CRC-32 (computed over the type
        # bytes plus payload).  A flipped byte anywhere in the image
        # data now fails loudly instead of reaching the judges.
        stored_crc = int.from_bytes(raw[payload_end:payload_end + 4], "big")
        actual_crc = binascii.crc32(raw[offset + 4:payload_end]) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise InvalidPng(f"CRC mismatch in chunk {kind!r}")
        seen.append(kind.decode("ascii", "replace"))
        if kind == b"IHDR":
            if seen != ["IHDR"]:
                raise InvalidPng("IHDR is not the first chunk")
            dimensions = (
                int.from_bytes(raw[payload_start:payload_start + 4], "big"),
                int.from_bytes(raw[payload_start + 4:payload_start + 8], "big"),
            )
        offset = payload_end + 4            # step over payload and CRC
        if kind == b"IEND":
            break

    if dimensions is None:
        raise InvalidPng("no IHDR chunk found")
    if dimensions != WANTED:
        raise InvalidPng(
            f"canvas is {dimensions[0]}x{dimensions[1]}, need {WANTED[0]}x{WANTED[1]}"
        )
    if not seen or seen[-1] != "IEND":
        raise InvalidPng("stream never reaches an IEND chunk")

    return PngReport(dimensions[0], dimensions[1], len(raw), seen)


def deliver():
    if not ARTWORK.exists():
        print(f"cannot find {ARTWORK}", file=sys.stderr)
        return 1

    raw = ARTWORK.read_bytes()
    try:
        report = examine(raw)
    except InvalidPng as problem:
        print(f"artwork rejected: {problem}", file=sys.stderr)
        return 1

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(raw)

    # Revision: read the delivered file back and put it through the
    # same examination, CRCs included, then compare it byte for byte
    # with the source.  Delivery only counts once the copy on disk
    # proves itself, not when the write call merely returns.
    delivered = OUTPUT.read_bytes()
    try:
        delivered_report = examine(delivered)
    except InvalidPng as problem:
        print(f"delivered copy rejected: {problem}", file=sys.stderr)
        return 1
    if delivered != raw or delivered_report.byte_count != report.byte_count:
        print("delivered copy does not match the source artwork", file=sys.stderr)
        return 1

    print("Hamster vs. Croissant: The Wordless Rescue")
    print(f"copied {ARTWORK.name} -> {OUTPUT}")
    print(f"canvas {report.width}x{report.height}, {report.byte_count} bytes")
    print(f"chunks walked: {', '.join(report.chunk_types)}")
    print("output re-examined after copy: CRCs valid, bytes identical")
    return 0


if __name__ == "__main__":
    sys.exit(deliver())
