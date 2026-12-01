"""Unit tests for the onemorecolumn package, using facts stated in the paper."""
import random

import numpy as np
import pytest

from conftest import ROOT

from onemorecolumn import (fold, foldable, has_window_property, is_debruijn, is_linear, is_mseq,
                           is_primitive, lex_debruijn, min_weight, miss_rate, miss_stats, mseq,
                           phi, poly_str, prba, primitive_polys, random_debruijn,
                           weight_one_bits, windows, ffms_torus, zero_columns)

X4_X3_1 = 0b11001  # x^4 + x^3 + 1, the register of Example 1
FIGURE_1 = np.array([[0, 1, 0, 1, 0], [1, 0, 0, 0, 1], [1, 1, 0, 1, 1]], dtype=np.uint8)


@pytest.mark.parametrize("n", range(2, 13))
def test_number_of_registers(n):
    assert len(primitive_polys(n)) == phi(2 ** n - 1) // n


def test_144_registers_for_63x65():
    assert len(primitive_polys(12)) == 144


def test_example_1_sequence_and_figure_1():
    s = mseq(X4_X3_1, 4)
    assert "".join(map(str, s)) == "000111101011001"
    assert is_mseq(s, 4)
    assert np.array_equal(fold(s, 3, 5), FIGURE_1)
    assert np.array_equal(prba(2, 2, X4_X3_1), FIGURE_1)


def test_example_1_window_position():
    W = windows(FIGURE_1, 2, 2)
    assert np.argwhere(W == 0b1000).tolist() == [[1, 2]]  # window 00/01 at row 1, column 2


def test_example_2_flips():
    W = windows(FIGURE_1, 2, 2)
    found = [np.argwhere(W == (0b1000 ^ (1 << k))).tolist() for k in range(4)]
    assert found == [[[0, 3]], [[2, 2]], [[0, 4]], []]
    assert miss_stats(FIGURE_1, 2, 3)[0] == 0


def test_poly_str():
    assert poly_str(X4_X3_1) == "x^4 + x^3 + 1"
    assert poly_str(0b111) == "x^2 + x + 1"


def test_is_primitive_rejects_reducible():
    assert not is_primitive(0b10101, 4)  # x^4 + x^2 + 1 = (x^2 + x + 1)^2
    assert not is_primitive(0b11111, 4)  # x^4+x^3+x^2+x+1: irreducible, order 5, not primitive


@pytest.mark.parametrize("r,c", [(2, 2), (3, 2), (2, 4), (3, 3), (4, 2)])
def test_window_theorem(r, c):
    ok, R, C = foldable(r, c)
    assert ok
    for m in primitive_polys(r * c):
        assert has_window_property(prba(r, c, m), r, c, include_zero=False)


def test_not_foldable():
    assert not foldable(2, 3)[0]  # 3 x 21, gcd 3


def test_6x2_misses_almost_everything():
    A = prba(6, 2, primitive_polys(12)[0])
    assert miss_rate(A, 6, 2) == pytest.approx(1 - 1 / 4095)


@pytest.mark.parametrize("r", [2, 3, 4, 5])
def test_main_theorem_small(r):
    for m in primitive_polys(2 * r):
        A = prba(r, 2, m)
        assert miss_stats(A, r, 3)[0] == 0
        assert weight_one_bits(A, r, 3) == []
        assert len(zero_columns(A)) == 1
        assert min_weight(A, r, 3) == 2


def test_folded_prba_is_linear_and_searched_7x9_is_not():
    assert is_linear(FIGURE_1)
    first = (ROOT / "data" / "found_7x9.txt").read_text().strip().split("\n\n")[0]
    A = np.array([[int(ch) for ch in line] for line in first.split()], dtype=np.uint8)
    assert has_window_property(A, 3, 2, include_zero=False)
    assert not is_linear(A)
    assert miss_rate(A, 3, 3) > 0  # one extra column is not enough without a shift register


def test_debruijn_sequences():
    assert lex_debruijn(2, 3) == [0, 0, 0, 1, 0, 1, 1, 1]
    for k, n in [(2, 2), (2, 4), (4, 2), (8, 2)]:
        assert is_debruijn(lex_debruijn(k, n), k, n)
    rnd = random.Random(0)
    for _ in range(20):
        assert is_debruijn(random_debruijn(4, 2, rnd), 4, 2)


@pytest.mark.parametrize("r,c,expected", [(2, 3, 7.81), (3, 3, 2.96), (2, 4, 15.94)])
def test_lexicographic_tori(r, c, expected):
    A = ffms_torus(lex_debruijn(2, r), lex_debruijn(2 ** r, c - 1), r)
    assert has_window_property(A, r, c, include_zero=True)
    assert round(100 * miss_rate(A, r, c + 1), 2) == expected


def test_edge_columns_are_safe_on_tori():
    rnd = random.Random(1)
    for _ in range(50):
        A = ffms_torus(random_debruijn(2, 2, rnd), random_debruijn(4, 2, rnd), 2)
        _, _, per_bit = miss_stats(A, 2, 4)
        assert per_bit[:, 0].sum() == 0 and per_bit[:, -1].sum() == 0
