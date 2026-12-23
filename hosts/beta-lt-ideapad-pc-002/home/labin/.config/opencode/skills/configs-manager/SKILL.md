---
name: configs-manager
description: Manages host configuration files (dotfiles) using the `configs` orchestration tool. This ensures that all configuration changes are tracked and can be easily replicated across different machines.
---

# Skill: configs-manager

## Description
Manages host configuration files (dotfiles) using the `configs` orchestration tool. This ensures that all configuration changes are tracked and can be easily replicated across different machines.

## Usage
Trigger this skill when:
- The user wants to link a new configuration file to their home directory.
- The user wants to apply all configured dotfiles to the current host.
- The user wants to check the status of their currently linked dotfiles.
- The user wants to remove a previously linked configuration file.
- The user wants to bootstrap a new host profile or sync with the remote repository.
- The user wants to build a custom Arch Linux installation ISO.
- The user wants to build a package from a PKGBUILD recipe under `pkgs/`.

## Precedence
**Project-Specific Rules Overwrite Defaults**: If the project contains explicit configurations or scripts (e.g., `.eslintrc`, `pytest.ini`, `.ruff.toml`, `Makefile`, or custom `npm` scripts) that define behavior, **always follow the project's local rules and commands** instead of the default procedures or guidelines listed below.

## Procedures

### 1. Check Status
- Use `configs status` to show the state of all tracked files (SYNCED, OUT OF SYNC, MISSING).

### 2. Link a Single File
- Identify the source file in the `configs` repository.
- Identify the target path in the host system (e.g., `$HOME/.bashrc`).
- Execute: `configs link <source_path> <target_path>`

### 3. Apply All Assets
- Execute: `configs push` to copy all repository assets to the host and apply map modes/ownership.

### 4. Stop Managing a File
- Execute: `configs forget <target_path>` to stop managing a file and restore it from `.backup`.

### 5. Bootstrap a New Host Profile
- Execute: `configs init [--host NAME] [--from-host EXISTING] [-i]`.

### 6. Sync with the Remote Repository
- Execute: `configs update` (git pull --rebase --autostash, then push).

### 7. Build a Custom Arch ISO
- Execute: `configs mkarch [usb_device]` (requires sudo and the `archiso` package).

### 8. Build PKGBUILD Recipes
- Execute: `configs build <name>` or `configs build --all`.
- Artifacts land in `repos/stones/` (gitignored, arch-specific, built per host). Refresh with `sudo pacman -Sy`.

## Pitfalls
- **Path structure**: Repository mirrors live under `hosts/<host>/` at paths relative to `/` (e.g., `hosts/<host>/home/labin/.bashrc`). Map files use the `$HOME` and `$CONFIGS_DIR` tokens.
- **Conflict resolution**: If the target exists and differs from the repository asset, `configs link` halts for an interactive `sdiff` merge.
- **Headless sessions**: `configs push` launches an interactive `sdiff` session for every file whose live content differs from the repo mirror. In a headless agent session the merge cannot complete, so the file stays OUT OF SYNC. The repo mirror is the source of truth: copy repo → live directly (e.g., `cp` the mirror file over the host path), then verify with `configs status`.
- **Credentials**: Do not link sensitive files (tokens, private keys) into the repository.
- **Directory creation**: The tool creates target directories; no manual `mkdir` is required.

## Verification
- `configs status` shows SYNCED for tracked items.
- `configs update` exits successfully after fetching and rebasing.
- `configs mkarch` produces an ISO in the output directory.

## Output Format
Provide a summary of the action performed:
- [SUCCESS] Action description (e.g., Linked .bashrc)
- [FAILURE] Error message from `configs`
- [STATUS] Summary from `configs status`
