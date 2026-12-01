"""Polynomials over GF(2) and shift-register (m-)sequences.

A polynomial is stored as an integer bit mask: bit i is the coefficient of x^i.
For example x^4 + x^3 + 1 is 0b11001 = 25.

A degree-n polynomial  x^n + sum_{i<n} a_i x^i  stands for the shift-register rule
    s[p + n] = sum_{i<n} a_i * s[p + i]   (mod 2),
started from s[0] = ... = s[n-2] = 0, s[n-1] = 1 (the convention used in the paper).
"""
import random
from functools import lru_cache

import numpy as np

__all__ = [
    "factor", "phi", "pmulmod", "ppowmod", "is_primitive", "primitive_polys",
    "random_primitive_polys", "mseq", "is_mseq", "poly_str",
]


def factor(n):
    """Distinct prime factors of n, smallest first."""
    f, d = [], 2
    while d * d <= n:
        while n % d == 0:
            if d not in f:
                f.append(d)
            n //= d
        d += 1
    if n > 1 and n not in f:
        f.append(n)
    return f


def phi(n):
    """Euler's totient function."""
    r = n
    for q in factor(n):
        r = r // q * (q - 1)
    return r


def pmulmod(a, b, m, deg):
    """(a * b) mod m over GF(2); m has degree deg."""
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if (a >> deg) & 1:
            a ^= m
    return r


def ppowmod(e, m, deg):
    """x^e mod m over GF(2); m has degree deg."""
    res, base = 1, 2
    while e:
        if e & 1:
            res = pmulmod(res, base, m, deg)
        base = pmulmod(base, base, m, deg)
        e >>= 1
    return res


def is_primitive(m, deg):
    """True iff the degree-deg polynomial m is primitive, i.e. x has order exactly 2^deg - 1.

    (If x has that order, the quotient ring has 2^deg - 1 units, so it is a field.)
    """
    if not (m & 1) or (m >> deg) != 1:
        return False
    N = 2 ** deg - 1
    if ppowmod(N, m, deg) != 1:
        return False
    return all(ppowmod(N // q, m, deg) != 1 for q in factor(N))


@lru_cache(None)
def primitive_polys(deg):
    """Every primitive polynomial of degree deg, in increasing bit-mask order.

    There are phi(2^deg - 1) / deg of them (e.g. 144 for deg = 12). Each one is one
    "register" in the paper.
    """
    return [m for m in range(1 << deg, 1 << (deg + 1)) if is_primitive(m, deg)]


def random_primitive_polys(deg, k, seed=0):
    """k distinct random primitive polynomials of degree deg (reproducible from seed), sorted."""
    rnd = random.Random(seed)
    out = set()
    while len(out) < k:
        m = (1 << deg) | (rnd.getrandbits(deg) | 1)
        if is_primitive(m, deg):
            out.add(m)
    return sorted(out)


@lru_cache(maxsize=4096)
def _mseq_tuple(m, deg):
    """The register holds s[k], ..., s[k+deg-1] as bits 0..deg-1 of an integer;
    the next bit s[k+deg] is the XOR (parity) of the tapped bits."""
    N = 2 ** deg - 1
    tap = m & ((1 << deg) - 1)
    state = 1 << (deg - 1)          # s[0..deg-2] = 0, s[deg-1] = 1
    out = [0] * N
    for k in range(N):
        out[k] = state & 1
        new = (state & tap).bit_count() & 1
        state = (state >> 1) | (new << (deg - 1))
    return tuple(out)


def mseq(m, deg):
    """One period (2^deg - 1 bits) of the m-sequence of the register with polynomial m.

    Built with plain Python integers and cached, so asking again for the same register is instant.
    """
    return np.array(_mseq_tuple(m, deg), dtype=np.uint8)


def is_mseq(s, n):
    """True iff s has length 2^n - 1 and every non-zero n-bit word appears exactly once cyclically."""
    N = len(s)
    if N != 2 ** n - 1:
        return False
    ext = np.concatenate([s, s[:n]]).astype(np.int64)
    codes = np.zeros(N, dtype=np.int64)
    for t in range(n):
        codes = codes * 2 + ext[t:t + N]
    return len(np.unique(codes)) == N and not (codes == 0).any()


def poly_str(m):
    """Human-readable polynomial, e.g. poly_str(25) == 'x^4 + x^3 + 1'."""
    terms = []
    for i in range(m.bit_length() - 1, -1, -1):
        if (m >> i) & 1:
            terms.append("1" if i == 0 else "x" if i == 1 else f"x^{i}")
    return " + ".join(terms) if terms else "0"
