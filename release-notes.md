# Changelog

## 0.6.0 - 2026-12-15

- Show the program that a desktop entry launches in desktop search results:
  the executable from `TryExec` or `Exec`, its realpath, whether it exists,
  and its format (`AppImage` or `Flatpak launcher`).
- Report package records for that executable with an `exec` evidence label,
  so that hand-written desktop files for packaged programs show an owner.
- Add an `exec` object to desktop results in JSON output.
- Speed up desktop searches with many matches by querying dpkg once for all
  matched files.

## 0.5.0 - 2026-12-15

- Ignore common hosting and email domains, such as `github.com`, when matching
  GNOME Shell extension UUIDs, Flatpak application IDs, and `.desktop`
  filenames, so that short queries like `git` no longer match unrelated
  projects. User and project names in identifiers still match.
- Add `--include-common-domains` to match these identifiers in full.

## 0.4.1 - 2026-12-15

- Keep pkgwho installable on Python 3.9 and limit the test matrix to CPython
  3.10 through 3.15. Python 3.9 is no longer tested.
- Install pytest only on Python 3.10 or newer with the `dev` extra and
  require pytest 9.0.3 or newer to address CVE-2025-71176.

## 0.4.0 - 2026-12-15

- Identify known shared executable directories such as `~/.local/bin` and
  skip the search for PATH entries in shell configuration files.
- Add `shared_bin_dir` to command search results in JSON output. For shared
  directories, `path_setup` is empty.

## 0.3.0 - 2026-12-01

- Search installed GNOME Shell extensions by name or UUID with
  `--type gnome-extension` or `--type all`.
- In combined searches, show only matching search types in text and JSON output.

## 0.2.1 - 2026-11-21

- Support Python 3.9 and newer.
- Add a script to run the test suite across CPython 3.9 through 3.15.

## 0.2.0 - 2026-11-21

- Search desktop applications by their translated names, `.desktop` filenames,
  or explicit file paths, and report package owners when identifiable.
- Include desktop applications in `--type all` searches and support JSON output
  and display limits for desktop search results.

## 0.1.1 - 2026-11-16

- Exclude development notes from source distributions.
- Remove the obsolete handoff document.

## 0.1.0 - 2026-11-16

- Separate command, package, and font searches with `--type command`,
  `--type package`, and `--type font`; `--type all` searches all three.
- Remove `--apps-only`; package searches now include libraries and other
  non-application packages.
- Add package search results to the combined JSON output.

## 0.0.7 - 2026-11-16

- Remove the `--font` alias; use `--type font` for font searches.
- Prepare package metadata for distribution on PyPI.

## 0.0.6 - 2026-11-16

- Search installed fonts by family or full name using Fontconfig, showing font
  files and their dpkg or Homebrew package owners when available.
- Search commands and fonts by default; use `--type command`, `--type font`,
  or `--type all` to select the search scope.
- Support JSON output and display limits for font search results.

## 0.0.5 - 2026-10-19

- Report shell configuration sources that add a resolved command's directory
  to PATH, including Bash, Zsh, Fish, and Fish's persistent `fish_user_paths`.
- Distinguish PATH configuration records from evidence of package ownership.

## 0.0.4 - 2026-10-07

- Add JSON output for one or more commands.
- Add `-o` / `--output` to save results to a file.

## 0.0.3 - 2026-10-07

- Add package detection for pipx, uv tools, Cargo, and Homebrew.
- Search installed package names across all supported package managers.

## 0.0.2 - 2026-10-07

- Add application-only filtering and a match limit to package search results.
- Add `--apps-only true|false` to choose whether to include non-application
  packages.
- Include Debian package sections in search results to improve default
  filtering.
