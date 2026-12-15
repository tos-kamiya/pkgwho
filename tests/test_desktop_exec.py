import json

import pytest

from pkgwho import cli


@pytest.mark.parametrize(("value", "expected"), [
    ('"/opt/My App/app.AppImage" %F', ["/opt/My App/app.AppImage"]),
    ("env FOO=1 BAR=2 /usr/bin/tool --flag %U", ["/usr/bin/tool", "--flag"]),
    ("tool --percent=100%%", ["tool", "--percent=100%"]),
    ('"unterminated', None),
    ("%F", None),
])
def test_exec_argv(value, expected):
    assert cli._exec_argv(value) == expected


def _write_desktop(directory, name, exec_line, extra=""):
    directory.mkdir(parents=True, exist_ok=True)
    (directory / name).write_text(
        f"[Desktop Entry]\nType=Application\nName=Example\nExec={exec_line}\n{extra}"
    )


def _isolate(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "user"))
    monkeypatch.setenv("XDG_DATA_DIRS", str(tmp_path / "none"))
    monkeypatch.setattr(cli, "_desktop_packages", lambda path: [])


def test_desktop_exec_reports_appimage(monkeypatch, tmp_path, capsys):
    appimage = tmp_path / "opt" / "Example App.AppImage"
    appimage.parent.mkdir()
    appimage.write_bytes(b"\x7fELF\x02\x01\x01\x00AI\x02" + b"\x00" * 16)
    _write_desktop(tmp_path / "user" / "applications", "example.desktop", f'"{appimage}" %F')
    _isolate(monkeypatch, tmp_path)
    monkeypatch.setattr(cli, "_executable_packages", lambda executable, realpath: [])

    assert cli.main(["--type", "desktop", "example"]) == 0
    output = capsys.readouterr().out
    assert f"    exec:     {appimage}\n    format:   AppImage\n    package:  unknown" in output

    assert cli.main(["--type", "desktop", "example", "--json"]) == 0
    exec_info = json.loads(capsys.readouterr().out)[0]["matches"][0]["exec"]
    assert exec_info == {
        "command": f'"{appimage}" %F', "executable": str(appimage),
        "realpath": str(appimage), "exists": True, "format": "AppImage", "packages": [],
    }


def test_desktop_exec_merges_owner_records(monkeypatch, tmp_path, capsys):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "real-tool").write_text("#!/bin/sh\n")
    (bin_dir / "tool").symlink_to(bin_dir / "real-tool")
    _write_desktop(tmp_path / "user" / "applications", "example.desktop", "tool %U",
                   f"TryExec={bin_dir / 'tool'}\n")
    _isolate(monkeypatch, tmp_path)
    monkeypatch.setattr(cli, "_executable_packages", lambda executable, realpath: [
        cli.PackageMatch("dpkg", "tool", "sudo apt remove tool", evidence="dpkg path record"),
    ])

    assert cli.main(["--type", "desktop", "example"]) == 0
    output = capsys.readouterr().out
    assert f"    exec:     {bin_dir / 'tool'}\n    realpath: {bin_dir / 'real-tool'}\n" in output
    assert "    - dpkg (exec dpkg path record): tool\n" in output
    assert "package:  unknown" not in output

    # A record already found for the .desktop file is not repeated.
    monkeypatch.setattr(cli, "_desktop_packages", lambda path: [
        cli.PackageMatch("dpkg", "tool", "sudo apt remove tool", evidence="dpkg path record"),
    ])
    assert cli.main(["--type", "desktop", "example"]) == 0
    output = capsys.readouterr().out
    assert output.count("- dpkg") == 1
    assert "(dpkg path record): tool" in output


def test_desktop_exec_missing_and_flatpak(monkeypatch, tmp_path, capsys):
    applications = tmp_path / "user" / "applications"
    _write_desktop(applications, "missing.desktop", "/nonexistent/example-tool %f")
    _isolate(monkeypatch, tmp_path)

    (match,) = cli.search_desktop("example")
    assert match.exec == cli.DesktopExec("/nonexistent/example-tool %f", "/nonexistent/example-tool", None, False)
    assert cli.main(["--type", "desktop", "example"]) == 0
    assert "exec:     /nonexistent/example-tool (not found)" in capsys.readouterr().out

    (applications / "missing.desktop").unlink()
    _write_desktop(applications, "org.example.App.desktop",
                   "/usr/bin/flatpak run --branch=stable org.example.App @@u %U @@")
    monkeypatch.setattr(cli, "_executable_packages", lambda executable, realpath: pytest.fail("not called"))
    (match,) = cli.search_desktop("example")
    assert match.exec.format == "Flatpak launcher"
    assert match.exec.packages == []


def test_prefetch_dpkg_owners_uses_one_query(monkeypatch):
    calls = []

    def run(args, ok_returncodes=(0,)):
        calls.append(list(args))
        assert ok_returncodes == (0, 1)
        return "git: /usr/bin/git\nfoo, bar: /usr/bin/foo\ndiversion by x from: /usr/bin/git\n"

    monkeypatch.undo()  # restore the real _prefetch_dpkg_owners stubbed by conftest
    monkeypatch.setattr(cli, "_DPKG_OWNERS", {})
    monkeypatch.setattr(cli, "_run", run)
    paths = [cli.Path("/usr/bin/git"), cli.Path("/usr/bin/foo"), cli.Path("/opt/x"), cli.Path("/usr/bin/git")]
    cli._prefetch_dpkg_owners(paths)
    assert calls == [["dpkg-query", "-S", "/opt/x", "/usr/bin/foo", "/usr/bin/git"]]
    assert cli._dpkg_owner([cli.Path("/opt/x"), cli.Path("/usr/bin/git")]) == "git"
    cli._prefetch_dpkg_owners(paths)
    assert len(calls) == 1
