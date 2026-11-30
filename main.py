#!/usr/bin/env python3
"""Copy the committed news-image entry to the grader output path.

The image is rendered at build time and committed beside this file as
entry.png. At run time this program only uses the Python standard library:
it verifies the committed bytes and writes them to /output/entry.png.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import sys

EXPECTED_SIZE = 209876
EXPECTED_SHA256 = "9e4320f1a8bd68ba74c488163615966f7c61581438459743a839aa4e5c5e0143"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_verified_entry() -> bytes:
    source = Path(__file__).resolve().with_name("entry.png")
    data = source.read_bytes()

    if not data.startswith(PNG_SIGNATURE):
        raise SystemExit(f"entry.png is not a PNG file: {source}")
    if len(data) != EXPECTED_SIZE:
        raise SystemExit(
            f"entry.png size mismatch: expected {EXPECTED_SIZE}, got {len(data)}"
        )

    digest = sha256_hex(data)
    if digest != EXPECTED_SHA256:
        raise SystemExit(
            f"entry.png SHA-256 mismatch: expected {EXPECTED_SHA256}, got {digest}"
        )
    return data


def output_path() -> Path:
    preferred = Path("/output/entry.png")
    try:
        preferred.parent.mkdir(parents=True, exist_ok=True)
        return preferred
    except OSError:
        fallback = Path.cwd() / "output" / "entry.png"
        fallback.parent.mkdir(parents=True, exist_ok=True)
        print(f"warning: /output unavailable; writing to {fallback}", file=sys.stderr)
        return fallback


def write_verified_entry(data: bytes, destination: Path) -> None:
    temporary = destination.with_name(destination.name + ".tmp")
    temporary.write_bytes(data)

    written = temporary.read_bytes()
    if len(written) != EXPECTED_SIZE or sha256_hex(written) != EXPECTED_SHA256:
        temporary.unlink(missing_ok=True)
        raise SystemExit(f"written entry failed verification: {temporary}")

    os.replace(temporary, destination)


def main() -> int:
    data = load_verified_entry()
    destination = output_path()
    write_verified_entry(data, destination)
    print(f"wrote {destination} ({len(data)} bytes, sha256 {sha256_hex(data)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
