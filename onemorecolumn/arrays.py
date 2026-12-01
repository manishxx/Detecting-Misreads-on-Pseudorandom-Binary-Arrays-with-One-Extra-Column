"""Binary arrays ("floors"), folding, and windows.

Conventions (used everywhere in this repository and in the paper):

* An array is a numpy ``uint8`` matrix read with wrap-around in both directions.
* The r x c *window* at (i, j) has its top-left cell at (i, j). It is encoded as one
  integer whose bit ``a*c + b`` is cell ``(i+a, j+b)``. Two windows are equal iff their
  integers are equal.
"""
import random
from math import gcd

import numpy as np

from .gf2 import mseq

__all__ = [
    "fold", "foldable", "prba", "windows", "has_window_property",
    "is_linear", "zero_columns", "canonical_shift",
]


def fold(s, R, C):
    """Fold a sequence of length R*C diagonally: bit p goes to row p mod R, column p mod C.

    This is the MacWilliams-Sloane construction; it needs gcd(R, C) = 1.
    """
    assert len(s) == R * C and gcd(R, C) == 1
    A = np.zeros((R, C), dtype=np.uint8)
    p = np.arange(R * C)
    A[p % R, p % C] = s
    return A


def foldable(r, c):
    """(ok, R, C) for r x c windows: R = 2^r - 1, C = (2^(rc) - 1) / R, ok iff gcd(R, C) = 1."""
    n = r * c
    R = 2 ** r - 1
    C = (2 ** n - 1) // R
    return gcd(R, C) == 1, R, C


def prba(r, c, m):
    """The folded PRBA with r x c windows built from the register with primitive polynomial m."""
    n = r * c
    R = 2 ** r - 1
    C = (2 ** n - 1) // R
    return fold(mseq(m, n), R, C)


def windows(A, r, c):
    """Integer code of every r x c window, as an R x C int64 array (index = top-left cell)."""
    assert r * c <= 62
    A64 = A.astype(np.int64)
    W = np.zeros(A.shape, dtype=np.int64)
    for a in range(r):
        Ra = np.roll(A64, -a, axis=0)
        for b in range(c):
            W |= np.roll(Ra, -b, axis=1) << (a * c + b)
    return W


def has_window_property(A, r, c, include_zero):
    """de Bruijn torus property (include_zero=True) or PRBA property (include_zero=False).

    Torus: each of the 2^(rc) patterns is exactly one window.
    PRBA:  each non-zero pattern is exactly one window and the zero pattern never appears.
    """
    S = np.sort(windows(A, r, c).ravel())
    if (S[1:] == S[:-1]).any():  # some window appears twice
        return False
    if include_zero:
        return len(S) == 2 ** (r * c)
    return len(S) == 2 ** (r * c) - 1 and S[0] != 0


def is_linear(A, r=None, c=None):
    """True iff the array's shifted copies plus the all-zero array are closed under XOR.

    (r and c are ignored; kept for call compatibility.) Testing XOR-closure of the r x c
    windows alone would be useless for a PRBA, because those windows are all the non-zero
    patterns, which is always closed. For more than 600 shifted copies, 20,000 random pairs
    are tested (seed 1); otherwise every pair is tested.
    """
    R, C = A.shape
    T = {np.roll(np.roll(A, i, 0), j, 1).tobytes() for i in range(R) for j in range(C)}
    T.add(np.zeros_like(A).tobytes())
    Tl = [np.frombuffer(t, dtype=np.uint8) for t in T]
    if len(Tl) > 600:
        rnd = random.Random(1)
        pairs = ((rnd.choice(Tl), rnd.choice(Tl)) for _ in range(20000))
    else:
        pairs = ((x, y) for x in Tl for y in Tl)
    return all((x ^ y).tobytes() in T for x, y in pairs)


def zero_columns(A):
    """Indices of the all-zero columns of A."""
    return np.flatnonzero(~A.any(axis=0)).tolist()


def canonical_shift(A):
    """A canonical byte string for A up to cyclic shifts (used to count arrays 'up to shifts')."""
    R, C = A.shape
    return min(np.roll(np.roll(A, i, 0), j, 1).tobytes() for i in range(R) for j in range(C))
