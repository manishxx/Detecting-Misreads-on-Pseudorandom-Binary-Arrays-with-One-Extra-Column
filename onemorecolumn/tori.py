"""de Bruijn sequences and de Bruijn tori (Ma / Cock column-rotation construction)."""
import numpy as np

__all__ = ["random_debruijn", "lex_debruijn", "is_debruijn", "ffms_torus"]


def random_debruijn(k, n, rnd):
    """Random k-ary de Bruijn sequence of order n, from a random Eulerian circuit.

    Uses a uniform random arborescence of the order-(n-1) de Bruijn graph (Aldous-Broder
    random walk) and the BEST theorem. ``rnd`` is a ``random.Random`` instance.
    """
    if n == 1:
        s = list(range(k))
        rnd.shuffle(s)
        return s
    m = n - 1
    V = k ** m
    # nodes are (n-1)-words as integers; edge v -> (v*k + x) mod V labelled x.
    # Aldous-Broder on the reversed graph gives a uniform in-arborescence rooted at 0.
    root = 0
    parent_edge = {root: None}
    cur = root
    while len(parent_edge) < V:
        y = rnd.randrange(k)
        prev = y * (V // k) + cur // k
        if prev not in parent_edge:
            parent_edge[prev] = cur % k  # last-exit edge label from prev goes to cur
        cur = prev
    # BEST theorem: at each vertex order the outgoing edges randomly, tree edge last.
    out = {}
    for v in range(V):
        labels = list(range(k))
        if parent_edge[v] is not None:
            labels.remove(parent_edge[v])
            rnd.shuffle(labels)
            labels.append(parent_edge[v])
        else:
            rnd.shuffle(labels)
        out[v] = labels
    seq, v = [], root
    for _ in range(k ** n):
        x = out[v].pop(0)
        seq.append(x)
        v = (v * k + x) % V
    return seq


def lex_debruijn(k, n):
    """Lexicographically smallest k-ary de Bruijn sequence of order n (FKM algorithm)."""
    seq = []
    w = [-1]
    while w:
        w[-1] += 1
        m = len(w)
        if n % m == 0:
            seq.extend(w)
        while len(w) < n:
            w.append(w[len(w) - m])
        while w and w[-1] == k - 1:
            w.pop()
    return seq


def is_debruijn(s, k, n):
    """True iff s is a cyclic k-ary de Bruijn sequence of order n."""
    L = len(s)
    if L != k ** n:
        return False
    seen = set()
    for i in range(L):
        seen.add(tuple(s[(i + t) % L] for t in range(n)))
    return len(seen) == L


def ffms_torus(col, rot, r):
    """Column-rotation (Ma / Cock, as in FFMS) de Bruijn torus.

    First column = binary de Bruijn sequence ``col`` of order r (length 2^r); column j+1 is
    column j rotated upward by rot[j], where ``rot`` is a 2^r-ary de Bruijn sequence of
    order c-1. Gives a (2^r, 2^(r(c-1)); r, c) torus.
    """
    R = len(col)
    C = len(rot)
    A = np.zeros((R, C), dtype=np.uint8)
    sh = 0
    for j in range(C):
        A[:, j] = [col[(i + sh) % R] for i in range(R)]
        sh = (sh + rot[j]) % R
    return A
