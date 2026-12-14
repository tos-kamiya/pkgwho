import pytest

from pkgwho import cli
from pkgwho.shell_config import is_known_shared_bin_dir


@pytest.mark.parametrize("path", [
    "/usr/bin", "/usr/local/sbin", "/snap/bin", "/var/lib/snapd/snap/bin",
    "/var/lib/flatpak/exports/bin", "/home/linuxbrew/.linuxbrew/bin",
    "bin", ".local/bin", ".cargo/bin", ".local/share/flatpak/exports/bin",
])
def test_shared_directories(monkeypatch, tmp_path, path):
    monkeypatch.setenv("HOME", str(tmp_path))
    assert is_known_shared_bin_dir(tmp_path / path)


@pytest.mark.parametrize(("variable", "suffix"), [
    ("PIPX_BIN_DIR", ""), ("UV_TOOL_BIN_DIR", ""), ("XDG_BIN_HOME", ""),
    ("CARGO_HOME", "bin"), ("HOMEBREW_PREFIX", "sbin"),
    ("XDG_DATA_HOME", "flatpak/exports/bin"),
])
def test_configured_directory(monkeypatch, tmp_path, variable, suffix):
    monkeypatch.setenv(variable, str(tmp_path))
    assert is_known_shared_bin_dir(tmp_path / suffix)


def test_shared_path_sources(monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setattr(cli, "_run", lambda args: None)
    shared = tmp_path / ".local/bin"
    private = shared / "app"
    private.mkdir(parents=True)
    alias = tmp_path / "alias"
    alias.symlink_to(shared)
    assert is_known_shared_bin_dir(alias)
    (tmp_path / ".bashrc").write_text(
        'export PATH="$HOME/.local/bin:$PATH"\n'
        'export PATH="$HOME/.local/bin/app:$PATH"\n'
    )
    (private / "example").touch()
    (shared / "example").symlink_to(private / "example")
    result = cli.inspect(str(shared / "example"))
    output = cli._format(result)
    assert "~/.local/bin is a known shared executable directory" in output
    assert "PATH entry sources" not in output
    data = cli._json_result(result.command, result, result.matches)
    assert data["shared_bin_dir"] is True
    assert data["path_setup"] == []

    result = cli.inspect(str(private / "example"))
    assert not result.shared_bin_dir
    assert ".bashrc:2" in cli._format(result)
