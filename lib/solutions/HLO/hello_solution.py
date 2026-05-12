"""HLO challenge: greeting string from a caller-supplied name."""


class HelloSolution:
    """Returns a one-line hello message for a string name."""

    def hello(self, friend_name):
        """Return ``Hello, {name}!`` if ``friend_name`` is a ``str``; else raise ``TypeError``."""
        if not isinstance(friend_name, str):
            raise TypeError(f"friend_name must be str, not {type(friend_name).__name__}")
        return f"Hello, {friend_name}!"

