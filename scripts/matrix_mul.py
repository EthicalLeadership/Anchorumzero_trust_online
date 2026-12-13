from __future__ import annotations

import argparse
import math
import time


def _matmul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    n = len(a)
    m = len(b[0])
    k = len(b)
    out = [[0.0 for _ in range(m)] for __ in range(n)]
    for i in range(n):
        for t in range(k):
            ai_t = a[i][t]
            bt = b[t]
            for j in range(m):
                out[i][j] += ai_t * bt[j]
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=64)
    ap.add_argument("--duration", type=float, default=6.0)
    args = ap.parse_args()

    n = max(16, min(int(args.size), 256))
    duration_s = float(args.duration)

    # Deterministic matrices (no randomness, no external deps).
    a = [[math.sin(i * 0.01 + j * 0.02) for j in range(n)] for i in range(n)]
    b = [[math.cos(i * 0.02 + j * 0.01) for j in range(n)] for i in range(n)]

    sink = 0.0
    end = time.monotonic() + duration_s
    iters = 0

    while time.monotonic() < end:
        c = _matmul(a, b)
        # Touch result to prevent obvious optimization.
        sink += c[0][0] + c[-1][-1]
        iters += 1

    # Emit something to stdout so the harness can observe progress if needed.
    print(f"matrix_mul done iters={iters} sink={sink:.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
