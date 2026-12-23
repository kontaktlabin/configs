# AGENTS.md

## Project Overview
This repository is a centralized management system for personal configuration files (dotfiles) and environment setup scripts. It uses a custom orchestration tool, `src/configs.py`, to copy tracked files from this repository to the host system (chezmoi-style, copy-based). The tool is invoked on hosts via the `~/.local/bin/configs` bash wrapper, which execs `python3 ~/ws/i/configs/src/configs.py "$@"`.

## Core Tooling: `configs`
All environment changes should be orchestrated through the `configs` command to ensure proper tracking and idempotency. Every subcommand accepts `--map FILE` (explicit map path) or `--host NAME` (profile under `hosts/<NAME>/configs_map.cfg`); with neither, the local hostname selects the profile.

### Common Commands
- `./setup`: Interactive bootstrap of a host. Idempotent. Asks for the workspace root (default `~/ws`) and creates `{root}/e`, `{root}/i`; installs repo-local lint deps (npm), regenerates the `configs` wrapper (honors `CONFIGS_DIR`), runs `configs push`, and sets global `core.hooksPath` if unset. The repo itself can live anywhere; `src/configs.py` finds it via the `CONFIGS_DIR` environment variable (default `~/ws/i/configs`).
- `configs init [--host NAME] [--from-host EXISTING] [-i]`: Bootstraps a new host profile by creating `hosts/<host>/configs_map.cfg` and `readme.org`. With `--from-host`, seeds the new profile from an existing one (see Off-Host Profile Preparation).
- `configs push [--map FILE]`: Copies all assets from the repository to the host and applies map mode/ownership.
- `configs status [--map FILE]`: Displays the status (SYNCED, OUT OF SYNC, MISSING, etc.) of all tracked files.
- `configs add <target> [--map FILE]`: Imports a local file into the repository mirror and tracks it.
- `configs link <repo_path> <target_path> [--map FILE]`: Registers an explicit repository path to a host path.
- `configs edit <target>`: Opens the repository version of a managed file in `$EDITOR`.
- `configs diff [<target>]`: Shows differences between repository and host (one file or all).
- `configs forget <target> [--all] [--map FILE]`: Stops managing a file and restores it from `.backup`.
- `configs pull [--dry-run] [--map FILE]`: Pulls tracked files from host back to the repository (drift detection). Runs an interactive `sdiff` merge per changed file; never deletes repository copies. Leaves the working tree dirty for you to review and commit.
- `configs update`: Performs a `git pull --rebase --autostash` to sync with the remote repository, then pushes.
- `configs mkarch [usb_device] [--map FILE]`: Builds a custom Arch Linux installation ISO using `mkarchiso` based on profiles defined in the mapping file.
- `configs build <name|--all>`: Builds PKGBUILD recipes under `pkgs/<name>/` with `makepkg -sf`, moves the artifacts into the local `repos/stones/` pacman repository, updates `stones.db`, and cleans `src/`+`pkg/`. Fails fast on the first broken package.

## Environment Management & Gotchas
- **Repository Location**: `src/configs.py` finds the repository via the `CONFIGS_DIR` environment variable (default `~/ws/i/configs`); the repo itself can live anywhere.
- **Repository-First Workflow**: Do NOT edit files directly in `$HOME`. Edit the version in this repository, then run `configs push` to update the host.
- **Conflict Resolution**: When linking a file that already exists at the destination and is NOT a symlink, `configs link` will:
  1. Create a `.backup` of the local file.
  2. If contents differ, attempt an interactive `sdiff` merge.
- **Headless Push**: `configs push` also opens an interactive `sdiff` session for any file whose live content differs from the repo mirror. In a headless session the merge cannot complete and the file stays OUT OF SYNC. Since the repo mirror is the source of truth, copy repo → live directly instead.
- **Path Tokens**: The mapping database (`configs_map.cfg`) uses `$HOME` and `$CONFIGS_DIR` as symbolic path tokens.
- **Ownership Map Format**: Each `[mappings]` entry is `<target path> = <mode>,<user>,<group>` (for example, `$HOME/.bashrc = 0o644,labin,labin`). Mode is octal and applied with `chmod` during push. User and group are names, not numeric IDs, and applied with `chown` during push. `chown` needs root privileges; failures only warn, so the map stays portable across hosts with the same usernames.
- **Archiso Requirements**: `mkarch` requires `sudo` privileges and the `archiso` package to be installed.
- **Git Hook Layering**: The global hooks in `hosts/<host>/home/labin/.config/git/githooks/` run generic checks (lint + language-agnostic test detection) and then dispatch to a project-local `.githooks/<hook>` when present (Pattern A: zero per-repo config). The dispatch guard `CONFIGS_HOOK_DISPATCH=1` prevents recursion. Pattern B is possible for projects that want explicit control: run `git config core.hooksPath .githooks` in the project, and have the project hook chain to the global hook explicitly. Only one `core.hooksPath` applies per repository; repo-local config overrides global.
- **Language-Agnostic Test Step**: The global `pre-commit` hook detects the project type from indicator files and runs the native test runner: Python (`pyproject.toml`/`setup.py`/`requirements.txt`) → tox/pytest/unittest, Node (`package.json`) → `npm test`, Rust (`Cargo.toml`) → `cargo test`, Go (`go.mod`) → `go test`, `Makefile` → `make test`, bare `tests/` directory → `python3 -m unittest discover`. A failing test blocks the commit; undetectable projects are skipped.

## PKGBUILDs & the stones Repository
- Recipes live in `pkgs/<pkg-name>/` (standard makepkg layout) and are tracked by git. AUR snapshots are copied in as-is; version bumps are manual edits.
- `configs build <name|--all>` runs `makepkg -sf`, moves artifacts to `repos/stones/`, updates `stones.db` via `repo-add`, and cleans `src/`+`pkg/`. It fails fast on the first broken package.
- `repos/` is gitignored: packages are arch-specific (x86_64 vs aarch64) and built per host. makepkg resolves arch automatically via the `arch` array and `source_<arch>` arrays.
- Downloaded sources are cached in `repos/.cache/src/` (passed as `SRCDEST`), keeping `pkgs/` free of build detritus.
- Consuming the repo needs a one-time root step: `/etc/pacman.conf.d/stones.conf` with `[stones]`, `SigLevel = Never`, `Server = file:///home/labin/ws/i/configs/repos/stones`, plus `Include = /etc/pacman.conf.d/*.conf` in `/etc/pacman.conf`. Then `sudo pacman -Sy` and `sudo pacman -S <pkg>`.

## Off-Host Profile Preparation
A new host profile can be prepared on an existing machine before the target machine exists, so the profile is ready the moment the new host boots and runs `configs push`.

Flow:
1. On any existing host: `configs init --host <new-host> --from-host <existing-host>`. This copies only the `[mappings]` section of the source map (entries keep `$HOME` tokens, so they stay portable) plus the mirror content tree. Host-specific sections (e.g., `mkarch.*`, which carry static IPs and network data) are intentionally not copied.
2. Review `hosts/<new-host>/` and adjust entries as needed.
3. Commit and push: `configs update` (or plain git).
4. On the new host: clone this repository to `~/ws/i/configs`, install the wrapper, then run `configs push --host <new-host>` (or rely on hostname auto-detection if the hostname matches the profile name).

Gotchas:
- Mirror content lives at paths relative to `/` (e.g., `hosts/<host>/home/labin/.bashrc`). Seeding assumes the new host uses the same username; cross-username seeding is out of scope.
- Seeding is idempotent: existing entries and mirror files are never overwritten; differing entries warn and keep the local value.
- `mkarch --host <new-host>` labels the built ISO's `/etc/hostname` with the target profile name, so the ISO can be written from any machine.

## Git & Commit Conventions
- **Commit Format**: Standardized format is required: `<type> - <scope>: <subject>`
  - *Example*: `fix - api: resolve login endpoint error`
- **Valid Types**: `feat`, `fix`, `docs`, `chore`, `refactor`, `perf`, `build`, `ci`, `test`, `revert`, `clean`.
- **Pre-commit Hooks**: Automated linting is performed on staged files:
  - **Python**: `ruff`
  - **JS/TS**: `eslint`

## Development Context
- **Workspace Structure**:
  - `~/ws/e`: External/Work projects.
  - `~/ws/i`: Internal/Personal projects.
  - `~/ws/i/configs`: This repository.
- **AI/Tooling Setup**:
  - **VSCode**: Uses a customized layout (sidebar on the right, no tabs). Its settings are no longer tracked by this repository.
  - **OpenCode**: Primary AI tooling. Global config lives in `~/.config/opencode/` (soul AGENTS.md, skills, agents, commands, plugins) and is mirrored under `hosts/<host>/home/labin/.config/opencode/`, tracked by this repository.

## Repository Etiquette
- Use the `configs` command for environment manipulation.
- All configuration updates must be committed to this repository.
- Do not perform destructive git actions (e.g., force push, hard resets).
