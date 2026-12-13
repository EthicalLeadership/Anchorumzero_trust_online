from __future__ import annotations

import argparse
import time


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--duration", type=float, default=3.0)
    args = ap.parse_args()

    duration_s = float(args.duration)
    end = time.monotonic() + duration_s
    # Lightweight no-op loop.
    i = 0
    while time.monotonic() < end:
        i += 1

    print(f"dcs_placeholder done loops={i}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
