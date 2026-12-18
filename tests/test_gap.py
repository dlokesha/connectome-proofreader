import numpy as np
import pytest

from proofreader.detect.heuristics import closest_gap


def test_closest_gap():
    a = [[0, 0, 0], [20, 5, 1]]
    b = [[30, 50, 0], [21, 6, 2]]
    for left, right in ((a, b), (b, a)):
        np.testing.assert_allclose(closest_gap(left, right), [20.5, 5.5, 1.5])


def test_missing_or_corrupt_patch():
    assert closest_gap([], [[0, 0, 0]]) is None
    with pytest.raises(ValueError):
        closest_gap([[0, np.nan, 0]], [[0, 0, 0]])
