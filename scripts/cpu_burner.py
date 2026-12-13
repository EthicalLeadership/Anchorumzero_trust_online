from __future__ import annotations

import argparse
import math
import time


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--duration", type=float, default=6.0)
    ap.add_argument("--work", type=int, default=2000, help="Extra compute intensity")
    args = ap.parse_args()

    duration_s = float(args.duration)
    work = max(1, int(args.work))

    end = time.monotonic() + duration_s
    sink = 0.0
    iters = 0

    # Deterministic CPU loop (no randomness).
    x = 1.0001
    while time.monotonic() < end:
        for i in range(work):
            x = math.sin(x) + math.cos(x + i * 0.000001)
        sink += x
        iters += 1

    print(f"cpu_burner done iters={iters} sink={sink:.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
