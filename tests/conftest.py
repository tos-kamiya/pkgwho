import pytest

from pkgwho import cli


@pytest.fixture(autouse=True)
def no_batched_dpkg_lookup(monkeypatch):
    """Keep tests independent of the host's dpkg database and of each other."""
    monkeypatch.setattr(cli, "_DPKG_OWNERS", {})
    monkeypatch.setattr(cli, "_prefetch_dpkg_owners", lambda paths: None)
