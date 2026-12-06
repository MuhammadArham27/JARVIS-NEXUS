"""Fail closed before importing any migrated integration test."""
from jarvis.test_isolation import install

install()
pytest_plugins = ("legacy_tls_fixture",)
