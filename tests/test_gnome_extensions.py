import json

from pkgwho import cli


def test_gnome_extension_cli_reports_each_installation(monkeypatch, tmp_path, capsys):
    data_home = tmp_path / "user"
    data_dir = tmp_path / "system"
    uuid = "dock@example.org"
    for root in (data_home, data_dir):
        directory = root / "gnome-shell" / "extensions" / uuid
        directory.mkdir(parents=True)
        (directory / "metadata.json").write_text(
            json.dumps({"uuid": uuid, "name": "Example Dock"}), encoding="utf-8"
        )
    monkeypatch.setenv("XDG_DATA_HOME", str(data_home))
    monkeypatch.setenv("XDG_DATA_DIRS", str(data_dir))
    monkeypatch.setattr(
        cli, "_dpkg_owner",
        lambda paths: "example-extension" if data_dir in paths[0].parents else None,
    )
    monkeypatch.setattr(cli, "_brew_owner", lambda paths: None)

    assert cli.main(["--type", "gnome-extension", "DOCK@", "--json"]) == 0
    user, system = json.loads(capsys.readouterr().out)[0]["matches"]
    assert user["scope"] == "user"
    assert user["uninstall"] == f"gnome-extensions uninstall {uuid}"
    assert system["scope"] == "system"
    assert system["uninstall"] is None
    assert system["packages"][0]["uninstall"] == "sudo apt remove example-extension"

    assert cli.main(["--type", "gnome-extension", "example dock"]) == 0
    assert "Example Dock" in capsys.readouterr().out
    assert cli.main(["--type", "gnome-extension", "missing"]) == 1


def test_all_only_reports_matching_searches(monkeypatch, capsys):
    monkeypatch.setattr(cli, "inspect", lambda query: cli.Result(
        query, "/bin/example" if query == "example" else None, None, "unknown"
    ))
    monkeypatch.setattr(cli, "_search_installed_packages", lambda query, include_common_domains=False: [])
    monkeypatch.setattr(cli, "search_fonts", lambda query: None)
    monkeypatch.setattr(cli, "search_desktop", lambda query, include_common_domains=False: [])
    monkeypatch.setattr(cli, "search_gnome_extensions", lambda query, include_common_domains=False: [
        cli.GnomeExtensionMatch("Example", "example@local", "/metadata.json", "user", [], None)
    ] if query == "example" else [])

    assert cli.main(["example", "missing"]) == 1
    output = capsys.readouterr().out
    assert [line for line in output.splitlines() if line.endswith(" search:")] == [
        "Command search:", "GNOME extension search:",
    ]
    assert "missing\n  note:       no result matched" in output

    assert cli.main(["--json", "example", "missing"]) == 1
    match, missing = json.loads(capsys.readouterr().out)
    assert set(match) == {"query", "command", "gnome-extension"}
    assert missing == {"query": "missing"}
