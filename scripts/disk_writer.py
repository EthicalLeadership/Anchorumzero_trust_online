from __future__ import annotations

import argparse
import os
import time


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", type=str, required=True)
    ap.add_argument("--chunk-bytes", type=int, default=1048576)
    ap.add_argument("--duration", type=float, default=6.0)
    args = ap.parse_args()

    chunk_bytes = max(1024, int(args.chunk_bytes))
    duration_s = float(args.duration)

    # Ensure directory exists.
    out_path = args.path
    os.makedirs(os.path.dirname(os.path.abspath(out_path)) or ".", exist_ok=True)

    # Deterministic payload (no randomness).
    payload = bytearray((i * 13) % 256 for i in range(chunk_bytes))

    end = time.monotonic() + duration_s
    total = 0

    # Open once for sequential writes.
    with open(out_path, "wb", buffering=0) as f:
        while time.monotonic() < end:
            f.write(payload)
            total += chunk_bytes
            # fsync sometimes to increase latency sensitivity; but keep bounded.
            if total % (chunk_bytes * 8) == 0:
                try:
                    f.flush()
                    os.fsync(f.fileno())
                except Exception:
                    pass

    print(f"disk_writer wrote_bytes={total} path={out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
