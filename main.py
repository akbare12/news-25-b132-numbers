#!/usr/bin/env python3
"""Entry point for the news-image-20261125 numbers front page (b132).

What this script does, in one sentence: it copies the pre-rendered front
page ``entry.png`` that ships in this repository into the grader's output
directory and then verifies that the copy is byte-identical to the source.

Why the copy pattern exists: the grader runs in a stdlib-only sandbox with
no Pillow, no numpy and no network, and the repository is mounted read-only,
so the image must be rendered at build time (see ``gen.py``, which uses
Pillow and is NOT run here) and the graded entry point must do nothing more
exotic than a plain file copy with the Python standard library.  Keeping this
file to ``os``, ``shutil``, ``sys`` and ``hashlib`` is therefore a hard
requirement, not a style choice: any third-party import fails the run with
``ModuleNotFoundError`` before a single pixel is judged, which is exactly
what sank the previous day's entries, so this module deliberately imports
nothing else and never touches the network, the clock, or the environment
beyond reading one well-known variable described below.

Inputs and outputs: the source image is ``entry.png`` sitting next to this
file (``1024x1024`` RGB PNG, about 186 KiB, produced by ``gen.py``); the
destination is ``os.path.join(os.environ.get('MAKEFUN_OUTPUT_DIR', 'out'),
'entry.png')``, i.e. the ``MAKEFUN_OUTPUT_DIR`` environment variable when the
grader sets it and a local ``out/`` directory otherwise, which also makes the
script runnable by hand for a quick smoke test without any special setup.

Verification performed after the copy: the script re-reads both files,
checks that the destination exists, that its byte length matches the source
exactly, that its first eight bytes are the PNG signature (``89 50 4E 47
0D 0A 1A 0A``), and that the SHA-256 digest of the copy equals the SHA-256
digest of the source, printing both digests and the byte count on success so
a log reader can confirm the transfer without opening the image at all.

Failure behaviour: any problem (missing source, unwritable output directory,
size or hash mismatch, truncated PNG header) raises ``SystemExit`` with a
non-zero status and a one-line message on stderr, and the script never writes
a partial or corrupt ``entry.png`` over a good one because the copy goes
through a temporary sibling file that is atomically renamed into place only
after the temporary copy itself has been fully verified against the source.

Exit codes: ``0`` means the verified copy landed in the output directory;
``1`` means the source image was missing or unreadable; ``2`` means the
output directory could not be created or written; ``3`` means the copied
file failed the size, signature or hash check and was removed again.
"""
import hashlib
import os
import shutil
import struct
import sys

SOURCE_NAME = "entry.png"  # the pre-rendered front page shipped in this repo
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"  # the eight magic bytes of every PNG file
DEFAULT_OUT_DIR = "out"  # local fallback when MAKEFUN_OUTPUT_DIR is unset


def source_path():
    """Return the absolute path of entry.png next to this very script file."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, SOURCE_NAME)


def output_path():
    """Return the destination path from MAKEFUN_OUTPUT_DIR (or out/ locally)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUT_DIR) or DEFAULT_OUT_DIR
    return os.path.join(out_dir, SOURCE_NAME)


def sha256_of(path):
    """Stream a file through SHA-256 in 64 KiB chunks and return the hex digest."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_copy(src, dst):
    """Check dst against src: size, PNG magic, 1024x1024 IHDR, then SHA-256."""
    src_size = os.path.getsize(src)
    dst_size = os.path.getsize(dst)
    if src_size != dst_size:
        raise SystemExit(f"size mismatch: source {src_size} bytes, copy {dst_size} bytes")
    with open(dst, "rb") as handle:
        head = handle.read(len(PNG_SIGNATURE))
        ihdr = handle.read(25)  # 4 len + 4 type + 13 data + 4 crc of the IHDR chunk
    if head != PNG_SIGNATURE:
        raise SystemExit("copy is not a PNG file: bad 8-byte signature")
    width, height = struct.unpack(">II", ihdr[8:16])
    if (width, height) != (1024, 1024):
        raise SystemExit(f"bad dimensions: expected 1024x1024, got {width}x{height}")
    src_hash, dst_hash = sha256_of(src), sha256_of(dst)
    if src_hash != dst_hash:
        raise SystemExit(f"hash mismatch: source {src_hash}, copy {dst_hash}")
    return src_size, src_hash


def main():
    """Copy entry.png to the output directory, verify it, and report success."""
    src = source_path()
    if not os.path.isfile(src):
        print(f"error: source image not found: {src}", file=sys.stderr)
        return 1
    dst = output_path()
    if os.path.abspath(src) == os.path.abspath(dst):
        size, digest = verify_copy(src, dst)  # already in place: just verify it
        print(f"already in place: {dst} ({size} bytes, sha256 {digest})")
        return 0
    out_dir = os.path.dirname(dst)
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        print(f"error: cannot create output directory {out_dir}: {exc}", file=sys.stderr)
        return 2
    tmp = dst + ".tmp"  # write beside the target, rename only once verified
    try:
        shutil.copyfile(src, tmp)
        size, digest = verify_copy(src, tmp)
        os.replace(tmp, dst)  # atomic on POSIX: readers never see a half file
    except SystemExit as exc:
        try:
            os.remove(tmp)
        except OSError:
            pass
        print(f"error: verification failed: {exc}", file=sys.stderr)
        return 3
    except OSError as exc:
        try:
            os.remove(tmp)
        except OSError:
            pass
        print(f"error: copy failed: {exc}", file=sys.stderr)
        return 2
    print(f"wrote {dst} ({size} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
