"""HLO challenge: greeting string built from the supplied name (see challenges/HLO_R*.txt per round)."""


class HelloSolution:
    """Returns a one-line ``Hello, {name}!`` message for a string name."""

    def hello(self, friend_name):
        """Return ``Hello, {friend_name}!`` if ``friend_name`` is a ``str``; else raise ``TypeError``."""
        if not isinstance(friend_name, str):
            raise TypeError(f"friend_name must be str, not {type(friend_name).__name__}")
        return f"Hello, {friend_name}!"

