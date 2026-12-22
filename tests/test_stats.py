import pytest
from tq import stats


def test_wilson_half_of_100_is_about_ten_points():
    lo, hi = stats.wilson(50, 100)
    assert lo == pytest.approx(0.404, abs=0.002) and hi == pytest.approx(0.596, abs=0.002)


def test_wilson_edges():
    assert stats.wilson(0, 20)[0] == 0
    assert stats.wilson(20, 20)[1] == 1
    assert stats.wilson(0, 0) == (None, None)


def test_bootstrap_mean_constant():
    assert stats.boot_mean([2, 2, 2]) == (2, 2, 2)


def test_bootstrap_mean_is_seeded_and_brackets():
    xs = list(range(40))
    a, b = stats.boot_mean(xs), stats.boot_mean(xs)
    assert a == b and a[1] < a[0] < a[2]
