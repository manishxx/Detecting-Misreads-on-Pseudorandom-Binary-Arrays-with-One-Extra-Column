"""The brute-force misread test that every number in the paper rests on.

A *misread* flips one bit of the window read at some position. It is *missed* if the
flipped pattern is the window at some (other) position, and *caught* otherwise. The
*miss rate* is the fraction of all (position, bit) pairs whose misread is missed.

Nothing here uses the paper's lemmas, so the checks that call these functions also test
those lemmas.
"""
import numpy as np

from .arrays import windows

__all__ = ["miss_stats", "miss_rate", "min_weight", "weight_one_bits", "popcount"]


def miss_stats(A, r, c):
    """Flip every bit of every r x c window and look the result up on the floor.

    Returns (missed, total, per_bit) where per_bit is an r x c array of missed counts.
    """
    W = windows(A, r, c).ravel()
    S = np.sort(W)
    per_bit = np.zeros(r * c, dtype=np.int64)
    for k in range(r * c):
        F = W ^ (1 << k)
        idx = np.searchsorted(S, F)
        idx[idx >= len(S)] = len(S) - 1
        hit = S[idx] == F
        per_bit[k] = int(hit.sum())
    return int(per_bit.sum()), len(W) * r * c, per_bit.reshape(r, c)


def miss_rate(A, r, c):
    """Fraction (0..1) of single-bit misreads of r x c windows that are missed."""
    m, t, _ = miss_stats(A, r, c)
    return m / t


def popcount(x):
    """Number of 1 bits of each entry of an int64 array."""
    x = x.astype(np.uint64)
    n = np.zeros(x.shape, dtype=np.int64)
    while x.any():
        n += (x & np.uint64(1)).astype(np.int64)
        x = x >> np.uint64(1)
    return n


def min_weight(A, r, c):
    """Smallest number of 1s in a non-zero r x c window (= minimum distance for a linear array)."""
    W = windows(A, r, c).ravel()
    W = W[W != 0]
    return int(popcount(W).min())


def weight_one_bits(A, r, c):
    """Bit positions k such that the single-1 pattern e_k is an r x c window."""
    W = set(windows(A, r, c).ravel().tolist())
    return [k for k in range(r * c) if (1 << k) in W]
