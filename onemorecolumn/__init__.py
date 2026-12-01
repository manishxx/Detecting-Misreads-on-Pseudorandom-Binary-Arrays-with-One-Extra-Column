"""onemorecolumn: code for the paper "One More Column".

Does reading one extra column let a robot notice that it misread a bit of a
pseudorandom binary array (PRBA) or a de Bruijn torus?

Modules
-------
gf2       primitive polynomials over GF(2) and shift-register (m-)sequences
arrays    folding, windows, the PRBA / de Bruijn torus property, linearity
misreads  the brute-force misread test (miss counts, miss rate, minimum distance)
tori      de Bruijn sequences and the column-rotation de Bruijn torus

Everything is re-exported here, so ``from onemorecolumn import prba, miss_rate`` works.
"""
from .gf2 import *        # noqa: F401,F403
from .arrays import *     # noqa: F401,F403
from .misreads import *   # noqa: F401,F403
from .tori import *       # noqa: F401,F403
from . import gf2, arrays, misreads, tori

__version__ = "1.0.0"
__all__ = gf2.__all__ + arrays.__all__ + misreads.__all__ + tori.__all__
