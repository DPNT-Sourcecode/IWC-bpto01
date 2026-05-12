import pytest

from solutions.HLO.hello_solution import HelloSolution


class TestHello:
    @pytest.mark.parametrize(
        "name,expected",
        [
            ("John", "Hello, John!"),
            ("Craftsman", "Hello, Craftsman!"),
            ("Mr. X", "Hello, Mr. X!"),
            ("World", "Hello, World!"),
            ("Alice", "Hello, Alice!"),
            ("", "Hello, !"),
            (" ", "Hello,  !"),
            ("Müller", "Hello, Müller!"),
        ],
    )
    def test_hello_uses_name(self, name, expected):
        assert HelloSolution().hello(name) == expected

    @pytest.mark.parametrize("bad", [None, 42, 3.14, [], {}])
    def test_hello_rejects_non_str(self, bad):
        with pytest.raises(TypeError, match="friend_name must be str"):
            HelloSolution().hello(bad)

