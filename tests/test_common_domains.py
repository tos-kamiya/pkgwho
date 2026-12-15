import json

import pytest

from pkgwho import cli


@pytest.mark.parametrize(("identifier", "expected"), [
    ("dash-to-panel@jderose9.github.com", "dash-to-panel@jderose9"),
    ("user-theme@gnome-shell-extensions.gcampax.github.com",
     "user-theme@gnome-shell-extensions.gcampax"),
    ("example@GitHub.IO", "example@"),
    ("example@gmail.com", "example@"),
    ("io.github.chidiwilliams.Buzz", "chidiwilliams.Buzz"),
    ("com.gitlab.example.App.desktop", "example.App.desktop"),
    ("ubuntu-dock@ubuntu.com", "ubuntu-dock@ubuntu.com"),
    ("example@notgithub.com", "example@notgithub.com"),
    ("org.gnome.Settings", "org.gnome.Settings"),
    ("io.githubx.App", "io.githubx.App"),
])
def test_strip_common_domains(identifier, expected):
    assert cli.strip_common_domains(identifier) == expected


def _write_extension(root, uuid, name):
    directory = root / "gnome-shell" / "extensions" / uuid
    directory.mkdir(parents=True)
    (directory / "metadata.json").write_text(
        json.dumps({"uuid": uuid, "name": name}), encoding="utf-8"
    )


def test_gnome_extension_ignores_common_domains_by_default(monkeypatch, tmp_path):
    uuid = "dash-to-panel@jderose9.github.com"
    _write_extension(tmp_path / "user", uuid, "Dash to Panel")
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "user"))
    monkeypatch.setenv("XDG_DATA_DIRS", str(tmp_path / "none"))
    monkeypatch.setattr(cli, "_file_packages", lambda path: [])

    assert cli.search_gnome_extensions("git") == []
    assert [m.uuid for m in cli.search_gnome_extensions("jderose9")] == [uuid]
    assert [m.uuid for m in cli.search_gnome_extensions(uuid)] == [uuid]
    assert [m.uuid for m in cli.search_gnome_extensions("git", True)] == [uuid]


def test_cli_include_common_domains_option(monkeypatch, tmp_path, capsys):
    _write_extension(tmp_path / "user", "example@someone.github.io", "Example")
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "user"))
    monkeypatch.setenv("XDG_DATA_DIRS", str(tmp_path / "none"))
    monkeypatch.setattr(cli, "_file_packages", lambda path: [])

    assert cli.main(["--type", "gnome-extension", "github"]) == 1
    capsys.readouterr()
    assert cli.main(["--type", "gnome-extension", "--include-common-domains", "github"]) == 0
    assert "example@someone.github.io" in capsys.readouterr().out


def test_flatpak_package_ids_ignore_common_domains(monkeypatch):
    def run(args):
        if args[0] == "flatpak":
            return "io.github.someone.Buzz\tBuzz\norg.example.Git\tGit Client\n"
        return None

    monkeypatch.setattr(cli, "_run", run)
    monkeypatch.setattr(cli, "_snap_packages", set)
    for name in ("_pipx_tools", "_uv_tools", "_cargo_tools", "_brew_packages"):
        monkeypatch.setattr(cli, name, list)

    assert [m.package for m in cli._search_installed_packages("git")] == ["org.example.Git"]
    assert [m.package for m in cli._search_installed_packages("git", True)] == [
        "io.github.someone.Buzz", "org.example.Git",
    ]
    for query in ("someone", "io.github.someone.Buzz"):
        assert [m.package for m in cli._search_installed_packages(query)] == [
            "io.github.someone.Buzz",
        ]


def test_desktop_filenames_ignore_common_domains(monkeypatch, tmp_path):
    applications = tmp_path / "user" / "applications"
    applications.mkdir(parents=True)
    (applications / "io.github.someone.Viewer.desktop").write_text(
        "[Desktop Entry]\nType=Application\nName=Viewer\n"
    )
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "user"))
    monkeypatch.setenv("XDG_DATA_DIRS", str(tmp_path / "none"))
    monkeypatch.setattr(cli, "_desktop_packages", lambda path: [])

    assert cli.search_desktop("github.desktop") == []
    assert len(cli.search_desktop("io.github.someone.Viewer.desktop")) == 1
    assert len(cli.search_desktop("someone.Viewer.desktop")) == 1
