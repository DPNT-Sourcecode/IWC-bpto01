import pytest

from solutions.SUM.sum_solution import SumSolution


class TestSum:
    @pytest.mark.parametrize(
        "a,b,expected",
        [
            (0, 0, 0),
            (100, 100, 200),
            (0, 100, 100),
            (100, 0, 100),
            (1, 2, 3),
            (42, 58, 100),
            (33, 33, 66),
            (2.0, 3.0, 5),
            (0.0, 100.0, 100),
        ],
    )
    def test_sum_valid(self, a, b, expected):
        assert SumSolution().compute(a, b) == expected

    def test_sum_returns_int(self):
        assert isinstance(SumSolution().compute(7, 8), int)

    @pytest.mark.parametrize(
        "bad_x,bad_y",
        [
            (None, 1),
            (1, None),
            ("1", 2),
            (2, "2"),
            ([], 1),
            (1, {}),
        ],
    )
    def test_sum_rejects_non_numeric(self, bad_x, bad_y):
        with pytest.raises(TypeError):
            SumSolution().compute(bad_x, bad_y)

    def test_sum_rejects_bool_operands(self):
        with pytest.raises(TypeError, match="bool"):
            SumSolution().compute(True, 0)
        with pytest.raises(TypeError, match="bool"):
            SumSolution().compute(0, False)

    def test_sum_rejects_non_whole_float(self):
        with pytest.raises(TypeError, match="whole"):
            SumSolution().compute(1.5, 2)

