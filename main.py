"""Write and verify the exact 223-byte Red Pen Lesson 16 receipt."""

from __future__ import annotations

import hashlib
import os
import stat
import sys
import tempfile
from pathlib import Path

RECEIPT = (
    '"Warmth comes first: they spell out the inconvenience, take blame plainly, '
    "commit to doing better, and close by appreciating the other person's "
    'kindness." Score 14 out of 100. Lesson 16, The Red Pen, '
    "runbynobody.com/redpen."
)
EXPECTED_BYTES = 223
EXPECTED_SHA256 = "dcb9f5aeb3d578e143b225747e27b1a1e533fea6311479bf6385b82c70d15335"
CHAR_MIN = 1
CHAR_MAX = 400

PRIMARY_TARGET = Path("/output/entry.txt")
FALLBACK_TARGET = Path("entry.txt")


def verify_bytes(data: bytes) -> None:
    """Validate UTF-8 decoding, gate length, exact byte count, and SHA-256."""
    text = data.decode("utf-8")
    if not (CHAR_MIN <= len(text) <= CHAR_MAX):
        raise ValueError(
            f"Character count {len(text)} out of gate range [{CHAR_MIN}, {CHAR_MAX}]."
        )
    if data.startswith(b"\xef\xbb\xbf"):
        raise ValueError("Receipt must not start with a UTF-8 BOM.")
    if data.endswith((b"\n", b"\r")):
        raise ValueError("Receipt must not end with a newline.")
    if len(data) != EXPECTED_BYTES:
        raise ValueError(
            f"Byte count mismatch: got {len(data)}, expected {EXPECTED_BYTES}."
        )
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(
            f"SHA-256 mismatch: got {digest}, expected {EXPECTED_SHA256}."
        )


def _display_path(path: Path) -> str:
    """Format relative fallback paths with a leading ./ prefix."""
    return str(path) if path.is_absolute() else f"./{path}"


def _fsync_parent(directory: Path) -> None:
    """Best-effort fsync of a directory entry after atomic rename."""
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    try:
        dir_fd = os.open(directory, flags)
    except OSError:
        return
    try:
        os.fsync(dir_fd)
    except OSError:
        pass
    finally:
        os.close(dir_fd)


def read_regular_bounded(path: Path, max_bytes: int) -> bytes:
    """Read a regular file without following symlinks and cap bytes read."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags)
    try:
        meta = os.fstat(fd)
        if not stat.S_ISREG(meta.st_mode):
            raise ValueError(f"Output path is not a regular file: {path}")
        chunks: list[bytes] = []
        total = 0
        limit = max_bytes + 1
        while total < limit:
            chunk = os.read(fd, limit - total)
            if not chunk:
                break
            chunks.append(chunk)
            total += len(chunk)
        return b"".join(chunks)
    finally:
        os.close(fd)


def write_atomically(dest: Path, data: bytes) -> None:
    """Write bytes to a sibling temp file, fsync, chmod 0644, and replace dest."""
    if dest.is_dir():
        raise IsADirectoryError(f"Destination is a directory: {dest}")

    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=dest.parent,
            prefix=f".{dest.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            tmp_path = Path(handle.name)
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, dest)
        tmp_path = None
        _fsync_parent(dest.parent)
    finally:
        if tmp_path is not None:
            try:
                tmp_path.unlink(missing_ok=True)
            except OSError:
                pass


def emit_entry(data: bytes) -> Path:
    """Write to /output/entry.txt when available, else warn and use ./entry.txt."""
    primary_dir = PRIMARY_TARGET.parent
    fallback_label = _display_path(FALLBACK_TARGET)
    if primary_dir.is_dir():
        try:
            write_atomically(PRIMARY_TARGET, data)
            return PRIMARY_TARGET
        except OSError as exc:
            print(
                f"Warning: cannot write {PRIMARY_TARGET} ({exc}); "
                f"falling back to {fallback_label}",
                file=sys.stderr,
            )
    else:
        print(
            f"Warning: {primary_dir} is unavailable; "
            f"falling back to {fallback_label}",
            file=sys.stderr,
        )

    write_atomically(FALLBACK_TARGET, data)
    return FALLBACK_TARGET


def main() -> int:
    try:
        payload = RECEIPT.encode("utf-8")
        verify_bytes(payload)

        written_path = emit_entry(payload)
        roundtrip = read_regular_bounded(written_path, EXPECTED_BYTES)
        verify_bytes(roundtrip)
        if roundtrip != payload:
            raise ValueError(f"Read-back mismatch at {written_path}.")
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
