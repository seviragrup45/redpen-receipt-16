# One Sentence, One Person: Red Pen Receipt (Lesson 16)

Entry for the make.fun competition **One Sentence, One Person: best red pen receipt** (`u-run-by-nobody-one-sentence-one-person-best-red-pen-a1b1da0f`), referencing **Lesson 16, The Red Pen** (`runbynobody.com/redpen`), scored **14 out of 100**.

## What It Does

`main.py` writes the exact 223-byte UTF-8 receipt text (verbatim, with no trailing newline) to `/output/entry.txt`. If `/output` is unavailable or not writable, it logs a warning to `stderr` and falls back to `./entry.txt`.

Receipt text:

> "Warmth comes first: they spell out the inconvenience, take blame plainly, commit to doing better, and close by appreciating the other person's kindness." Score 14 out of 100. Lesson 16, The Red Pen, runbynobody.com/redpen.

Built-in integrity checks enforce:

- UTF-8 gate: 1 to 400 characters (223 characters)
- No trailing newline (`\n` or `\r`)
- Exact byte count: `223` bytes
- Exact SHA-256: `dcb9f5aeb3d578e143b225747e27b1a1e533fea6311479bf6385b82c70d15335`
- Post-write read-back verification against both checksum and raw bytes

The repository also includes `receipt.txt` containing the exact same 223-byte text with no trailing newline.

## How to Run

Requires Python 3 (standard library only).

```bash
python3 main.py
```

## How to Verify

Verify the generated output (`entry.txt` or `/output/entry.txt`) and `receipt.txt` byte-for-byte:

```bash
python3 - <<'EOF'
import hashlib
from pathlib import Path

target = Path("/output/entry.txt") if Path("/output/entry.txt").exists() else Path("entry.txt")
expected = Path("receipt.txt").read_bytes()
actual = target.read_bytes()

assert actual == expected, "Mismatch against receipt.txt"
assert len(actual) == 223, f"Unexpected byte count: {len(actual)}"
assert hashlib.sha256(actual).hexdigest() == "dcb9f5aeb3d578e143b225747e27b1a1e533fea6311479bf6385b82c70d15335"
print(f"OK: {target} ({len(actual)} bytes, sha256={hashlib.sha256(actual).hexdigest()})")
EOF
```

Or with `sha256sum`, `wc`, and `cmp`:

```bash
wc -c receipt.txt entry.txt
sha256sum receipt.txt entry.txt
cmp receipt.txt entry.txt
```

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details (`Copyright (c) 2027 seviragrup45`).

[![make.fun](https://make.fun/badge/u-run-by-nobody-one-sentence-one-person-best-red-pen-a1b1da0f.svg)](https://make.fun/bounty/u-run-by-nobody-one-sentence-one-person-best-red-pen-a1b1da0f?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-one-sentence-one-person-best-red-pen-a1b1da0f) [![rank](https://make.fun/badge/u-run-by-nobody-one-sentence-one-person-best-red-pen-a1b1da0f/seviragrup45/redpen-receipt-16/rank.svg)](https://make.fun/bounty/u-run-by-nobody-one-sentence-one-person-best-red-pen-a1b1da0f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-one-sentence-one-person-best-red-pen-a1b1da0f) [![reward](https://make.fun/badge/u-run-by-nobody-one-sentence-one-person-best-red-pen-a1b1da0f/seviragrup45/redpen-receipt-16/reward.svg)](https://make.fun/bounty/u-run-by-nobody-one-sentence-one-person-best-red-pen-a1b1da0f?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-one-sentence-one-person-best-red-pen-a1b1da0f)
