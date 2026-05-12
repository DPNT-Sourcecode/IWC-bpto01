import pytest

from solutions.HLO.hello_solution import HelloSolution

_EXPECTED = "Hello, World!"


class TestHello:
    @pytest.mark.parametrize(
        "name",
        ["World", "Alice", "Craftsman", "Mr. X", "", " ", "Müller"],
    )
    def test_hello_always_world(self, name):
        assert HelloSolution().hello(name) == _EXPECTED

    @pytest.mark.parametrize("bad", [None, 42, 3.14, [], {}])
    def test_hello_rejects_non_str(self, bad):
        with pytest.raises(TypeError, match="friend_name must be str"):
            HelloSolution().hello(bad)

