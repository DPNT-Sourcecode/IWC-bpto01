"""HLO challenge: literal hello-world message (name param is ignored after validation)."""


class HelloSolution:
    """Returns the fixed greeting required by HLO_R1 server tests."""

    def hello(self, friend_name):
        """Return exactly ``Hello, World!``; ``friend_name`` must be a ``str`` (API contract)."""
        if not isinstance(friend_name, str):
            raise TypeError(f"friend_name must be str, not {type(friend_name).__name__}")
        return "Hello, World!"


