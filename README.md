# pkgwho

[![PyPI version](https://img.shields.io/pypi/v/pkgwho)](https://pypi.org/project/pkgwho/)
[![PyPI downloads](https://static.pepy.tech/personalized-badge/pkgwho?period=total&units=INTERNATIONAL_SYSTEM&left_color=BLACK&right_color=GREEN&left_text=downloads)](https://pepy.tech/projects/pkgwho)
[![Tested on CPython 3.10-3.15](https://img.shields.io/badge/tested%20on%20CPython-3.10--3.15-3776AB?logo=python&logoColor=white)](https://www.python.org/)

Find which package manager installed a command, font, desktop application, or
GNOME Shell extension on Linux, or search installed packages by name. pkgwho checks dpkg/apt, Snap, Flatpak, pipx, uv
tools, Cargo, and Homebrew, and suggests how to remove packages. It never
uninstalls anything automatically.

## Installation

pkgwho requires Python 3.9 or newer. You can install it on Python 3.9,
but the test suite runs only on CPython 3.10 through 3.15.

Install directly from GitHub with [pipx](https://pipx.pypa.io/):

```console
pipx install git+https://github.com/tos-kamiya/pkgwho.git
```

## Usage

Pass one or more search terms. By default, pkgwho searches commands, packages,
fonts, desktop applications, and GNOME Shell extensions for each term:

```console
pkgwho git snap flatpak
pkgwho /usr/local/bin/my-command
```

The exit status is nonzero if any query has no result in the selected search
types. In combined mode, a query succeeds if any search finds a result. Text
output shows only matching searches, or one message if no search matched.

### Search types

pkgwho runs the following searches for each query. Use
[`--type`](#--type-commandpackagefontdesktopgnome-extensionall) to run only
one of them.

| Type | Search |
| --- | --- |
| `command` | Resolve a command in `PATH` or a file path and identify its package owner. |
| `package` | Find installed package names by case-insensitive partial match, including libraries. |
| `font` | Find installed font family or full names by case- and punctuation-insensitive partial match. |
| `desktop` | Search desktop application names, including translations, or `.desktop` filenames. |
| `gnome-extension` | Search installed GNOME Shell extension names and UUIDs. |
| `all` | Run all searches independently. A package may appear in more than one result. |

```console
pkgwho --type command git
pkgwho --type package chrome
pkgwho --type font "Noto Sans"
pkgwho --type desktop "スクリーンショット"
pkgwho --type desktop screenshot.desktop
pkgwho --type gnome-extension "Dash to Dock"
```

#### Command search

Command searches report `unknown` when no supported manager claims the file.
For known shared directories such as `/usr/bin`, `~/.local/bin`, and `~/.cargo/bin`,
pkgwho skips the shell configuration search and labels the directory as shared.
JSON output sets `shared_bin_dir` to `true` and leaves `path_setup` empty.
Directory aliases count as matches. Subdirectories are checked independently.

For other directories, pkgwho reports matching PATH entries in Bash, Zsh, and Fish configuration,
including Fish's `fish_user_paths`. These entries are not proof of installation;
configuration files are read but never executed or modified.

#### Package search

Package searches match installed package names from dpkg, Snap, Flatpak, pipx,
uv, Cargo, and Homebrew, as well as Flatpak display names and the commands
exposed by pipx, uv, and Cargo tools. Matching ignores case and punctuation.
Common domains in Flatpak application IDs, such as `io.github.`, are ignored by
default; see [`--include-common-domains`](#--include-common-domains).

#### Font search

Font searches require Fontconfig's `fc-list`. Results include the font file and,
when found in the dpkg or Homebrew formula database, its package and suggested
uninstall command. Unowned files are still shown. An unavailable `fc-list` is
reported and causes a nonzero exit status in font-only mode.

#### Desktop search

Desktop searches match `Name` and all translated `Name[...]` values by
case-insensitive substring. A query ending in `.desktop` searches filenames
instead, ignoring common domains as described under
[`--include-common-domains`](#--include-common-domains); a `.desktop` path
containing `/` examines that file directly. Searches use `applications` beneath
`XDG_DATA_HOME` (default `~/.local/share`) and each entry of `XDG_DATA_DIRS`
(default `/usr/local/share:/usr/share`), recursively. When desktop IDs collide,
the first directory takes precedence. Hidden entries and non-application entries
are excluded. Results show the file and any package owner found through dpkg,
Homebrew, Snap or Flatpak records; an unknown owner does not prevent a match.
Snap and Flatpak exports are searched when their data directories are included
in `XDG_DATA_DIRS`.

Desktop results also show the program that the entry launches. pkgwho reads
`TryExec`, or else the first word of `Exec` after removing field codes such as
`%F` and a leading `env VAR=value`, and resolves it through `PATH` when it has
no `/`. The desktop file is never executed. Results show the executable, its
realpath when different, whether it exists, and its format when recognized
(`AppImage`, or `Flatpak launcher` for `flatpak run`). Package records for the
executable are listed with an `exec` evidence label, such as
`exec dpkg path record`, which helps when a hand-written desktop file launches a
packaged program. JSON output adds an `exec` object with `command`,
`executable`, `realpath`, `exists`, `format`, and `packages`.

#### GNOME Shell extension search

GNOME Shell extension searches match names and UUIDs by case-insensitive
substring. Common domains such as `github.com` in UUIDs are ignored by default;
see [`--include-common-domains`](#--include-common-domains). They read
`gnome-shell/extensions/*/metadata.json` under `XDG_DATA_HOME` and
`XDG_DATA_DIRS`, so they also work outside a GNOME session. Results include the
installation scope and any dpkg or Homebrew package owner. User extensions
without a known package owner show a suggested `gnome-extensions uninstall`
command.

### CLI options

#### `--type {command,package,font,desktop,gnome-extension,all}`

Choose what to search. The default is `all`, which runs every search. See
[Search types](#search-types) for what each type matches.

```console
pkgwho --type package --json git
```

#### `--include-common-domains`

By default, pkgwho ignores common domains when it matches GNOME Shell extension
UUIDs, Flatpak application IDs, and `.desktop` filenames. Otherwise a query
such as `git` would match every project hosted on GitHub. pkgwho removes only
the domain, so user and project names still match. The same rule is applied to
the query, so a complete identifier still finds itself:

| Identifier | Text matched by default |
| --- | --- |
| `dash-to-panel@jderose9.github.com` | `dash-to-panel@jderose9` |
| `io.github.someone.App` | `someone.App` |

The ignored domains are `github.com`, `github.io`, `gitlab.com`, `gitlab.io`,
`codeberg.org`, `codeberg.page`, `bitbucket.org`, `sourceforge.net`,
`sourceforge.io`, `gmail.com`, `googlemail.com`, `outlook.com`, `hotmail.com`,
`proton.me`, and `protonmail.com`. Display names are always matched in full.
Use `--include-common-domains` to match identifiers in full:

```console
pkgwho --type gnome-extension --include-common-domains github
```

#### `--no-limit`

Text output shows up to 20 matches per search. Use `--no-limit` to display all
matches:

```console
pkgwho --type package nvidia --no-limit
```

#### `--json`

Emit a JSON array for one or more queries:

```console
pkgwho git unknown-tool --json
```

In combined mode, each array element contains `query` and a field for each
search type that matched. In single-type mode, each element contains that search's
result directly. JSON includes all matches without the text output's default
20-match limit.

#### `-o FILE`, `--output FILE`

Write the selected output format to a file instead of standard output. Existing
files are overwritten:

```console
pkgwho git --json --output results.json
```

#### `-h`, `--help`

Show command-line usage and exit.

#### `--version`

Show the installed pkgwho version and exit.

## Supported managers

- **dpkg/apt**: queries dpkg's file ownership database.
- **Snap**: checks commands exposed in `/snap/bin` against installed snaps.
- **Flatpak**: recognizes application launchers exported in Flatpak's
  `exports/bin` directories.
- **pipx**: maps exposed applications from `pipx list` to their environments.
- **uv**: maps exposed executables from `uv tool list` to installed tools.
- **Cargo**: maps binaries from `cargo install --list` to installed crates.
- **Homebrew**: queries installed formulae and matches files listed by Homebrew.

## Development

Run the full test suite on CPython 3.10 through 3.15 with:

```console
scripts/run_python_matrix.sh
```

The script uses `uv`, creates separate environments under `.venv-matrix/`, and
installs the package and development dependencies in each environment.

## License

`pkgwho` is distributed under the terms of the [MIT](https://spdx.org/licenses/MIT.html) license.
