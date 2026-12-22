"""Smoke test: proves the package is installed and importable."""

import aircast


def test_version() -> None:
    assert aircast.__version__ == "0.1.0"
