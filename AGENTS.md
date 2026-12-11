# AGENTS.md

## Project Overview
This repository is a centralized management system for personal configuration files (dotfiles) and environment setup scripts. It uses a custom orchestration tool, `bin/configs`, to copy tracked files from this repository to the host system (chezmoi-style, copy-based).

## Core Tooling: `bin/configs`
All environment changes should be orchestrated through the `bin/configs` script to ensure proper tracking and idempotency.

### Common Commands
- `configs init [--host NAME] [-i]`: Bootstraps a new host profile by creating `hosts/<host>/configs_map.cfg` and `readme.org`.
- `configs sync [--map FILE]`: Copies all assets from the repository to the host and applies map mode/ownership.
- `configs status [--map FILE]`: Displays the status (SYNCED, OUT OF SYNC, MISSING, etc.) of all tracked files.
- `configs add <target> [--map FILE]`: Imports a local file into the repository mirror and tracks it.
- `configs link <repo_path> <target_path> [--map FILE]`: Registers an explicit repository path to a host path.
- `configs edit <target>`: Opens the repository version of a managed file in `$EDITOR`.
- `configs diff [<target>]`: Shows differences between repository and host (one file or all).
- `configs forget <target> [--all] [--map FILE]`: Stops managing a file and restores it from `.backup`.
- `configs collect [--dry-run] [--map FILE]`: Reverse-syncs tracked files from host back to the repository (drift detection). Runs an interactive `sdiff` merge per changed file; never deletes repository copies. Leaves the working tree dirty for you to review and commit.
- `configs update`: Performs a `git pull --rebase --autostash` to sync with the remote repository, then syncs.
- `configs mkarch [usb_device] [--map FILE]`: Builds a custom Arch Linux installation ISO using `mkarchiso` based on profiles defined in the mapping file.
- `git <args>`: Any arguments not recognized by `configs` are forwarded directly to `git`.

## Environment Management & Gotchas
- **Hardcoded Workspace**: `bin/configs` expects the repository to be at `~/ws/i/configs`.
- **Symlink-First Workflow**: Do NOT edit files directly in `$HOME`. Edit the version in this repository, then use `configs link` to update the host.
- **Conflict Resolution**: When linking a file that already exists at the destination and is NOT a symlink, `configs link` will:
  1. Create a `.backup` of the local file.
  2. If contents differ, attempt an interactive `sdiff` merge.
- **Path Tokens**: The mapping database (`configs_map.cfg`) uses `$HOME` and `$CONFIGS_DIR` as symbolic path tokens.
- **Ownership Map Format**: Each `[mappings]` entry is `<target path> = <mode>,<user>,<group>` (for example, `$HOME/.bashrc = 0o644,labin,labin`). Mode is octal and applied with `chmod` during sync. User and group are names, not numeric IDs, and applied with `chown` during sync. `chown` needs root privileges; failures only warn, so the map stays portable across hosts with the same usernames.
- **Archiso Requirements**: `mkarch` requires `sudo` privileges and the `archiso` package to be installed.
- **Git Hook Layering**: The global hooks in `hosts/<host>/home/labin/.config/git/githooks/` run generic checks (lint + language-agnostic test detection) and then dispatch to a project-local `.githooks/<hook>` when present (Pattern A: zero per-repo config). The dispatch guard `CONFIGS_HOOK_DISPATCH=1` prevents recursion. Pattern B is possible for projects that want explicit control: run `git config core.hooksPath .githooks` in the project, and have the project hook chain to the global hook explicitly. Only one `core.hooksPath` applies per repository; repo-local config overrides global.
- **Language-Agnostic Test Step**: The global `pre-commit` hook detects the project type from indicator files and runs the native test runner: Python (`pyproject.toml`/`setup.py`/`requirements.txt`) → tox/pytest/unittest, Node (`package.json`) → `npm test`, Rust (`Cargo.toml`) → `cargo test`, Go (`go.mod`) → `go test`, `Makefile` → `make test`, bare `tests/` directory → `python3 -m unittest discover`. A failing test blocks the commit; undetectable projects are skipped.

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
  - **VSCode**: Uses a customized layout (sidebar on the right, no tabs).
  - **Aider AI**: A custom terminal profile is available in VSCode, configured to use `ollama` (`OLLAMA_API_BASE=http://localhost:11434`) with the `aider-coder` model.
  - **Custom Rules**: `.clinerules/appearance` defines visual preferences (Accent Color: `#007f7f`).

## Repository Etiquette
- Use the provided `bin/` scripts for environment manipulation.
- All configuration updates must be committed to this repository.
- Do not perform destructive git actions (e.g., force push, hard resets).
