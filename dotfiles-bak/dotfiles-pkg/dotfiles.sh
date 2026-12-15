#!/usr/bin/env bash
set -euo pipefail

VERSION="1.0"

# -------------------------------
# Config paths
# -------------------------------
DOTFILES_CONFIG_SYSTEM="/etc/dotfiles/config.conf"
DOTFILES_CONFIG_USER="${XDG_CONFIG_HOME:-$HOME/.config}/dotfiles/config.conf"

# -------------------------------
# Load configuration (system -> user -> env)
# -------------------------------
[ -f "$DOTFILES_CONFIG_SYSTEM" ] && source "$DOTFILES_CONFIG_SYSTEM"
[ -f "$DOTFILES_CONFIG_USER" ] && source "$DOTFILES_CONFIG_USER"

# Defaults, overridden by env or config
DOTFILES_GIT_DIR="${DOTFILES_REPO_DIR:-$HOME/.dotfiles}"
DOTFILES_WORK_TREE="${DOTFILES_WORK_TREE:-$HOME}"
# DOTFILES_INSTALL_MODE="${DOTFILES_INSTALL_MODE:-${DOTFILES_CONFIG_INSTALL_MODE:-home}}"
# DOTFILES_REPO_URL="${DOTFILES_REPO_URL:-}"

# -------------------------------
# Helper functions
# -------------------------------
dotfiles_help() {
    cat <<EOF
Usage: dotfiles [OPTIONS] [git-commands]

Options:
  --setup       Run initial setup (interactive or env-driven)
  --list, -l    List tracked files
  --help, -h    Show this help message
  --version     Show version info

All other commands are passed to git using the configured bare repo and work tree.
EOF
}

dotfiles_version() {
    echo "dotfiles version $VERSION"
}

dotfiles_ls(){
    if [[ "$#" -eq 0 ]]; then
        (cd /
            for i in $(dotfiles ls-files); do
                echo -n "$(dotfiles -c color.status=always status $i -s | sed "s#$i##")"
                echo -e "¬/$i¬\e[0;33m$(dotfiles -c color.ui=always log -1 --format="%s" -- $i)\e[0m"
            done
        ) | column -t --separator=¬ -T2
    else
        dotfiles $*
    fi
}

# -------------------------------
# Setup routine
# -------------------------------
dotfiles_setup() {
    echo "⚡ Dotfiles setup starting..."

    # --- Ask for mode ---
    if [ -z "${DOTFILES_INSTALL_MODE:-}" ]; then
        echo "Select installation mode:"
        echo "  1) Home (user)"
        echo "  2) System-wide (requires sudo for system files)"
        read -rp "Choice [1/2]: " mode
        case "$mode" in
            2) DOTFILES_INSTALL_MODE="system" ;;
            *) DOTFILES_INSTALL_MODE="home" ;;
        esac
    fi

    # --- Paths ---
    if [ "$DOTFILES_INSTALL_MODE" = "system" ]; then
        DOTFILES_WORK_TREE="/"
    else
        DOTFILES_WORK_TREE="$HOME"
    fi
    DOTFILES_GIT_DIR="${DOTFILES_GIT_DIR:-$HOME/.dotfiles}"
    DOTFILES_CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/dotfiles"
    DOTFILES_CONFIG_FILE="$DOTFILES_CONFIG_DIR/config.conf"
    DOTFILES_DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/dotfiles"

    DOTFILES_BACKUP_DIR="$DOTFILES_DATA_DIR/backup"
    DOTFILES_PERMS_FILE="$DOTFILES_DATA_DIR/perms.txt"
    HOOKS_DIR="/usr/share/dotfiles/hooks" # package-managed hooks

    # --- Create directories ---
    mkdir -p "$DOTFILES_CONFIG_DIR" "$DOTFILES_DATA_DIR" "$DOTFILES_BACKUP_DIR"

    # --- Setup repo ---
    if [ ! -d "$DOTFILES_GIT_DIR" ]; then
        echo "Repository not found at $DOTFILES_GIT_DIR."
        read -rp "Enter remote repo URL (leave blank to init new): " DOTFILES_REPO_URL
        if [ -n "$DOTFILES_REPO_URL" ]; then
            echo "Cloning bare repository..."
            git clone --bare "$DOTFILES_REPO_URL" "$DOTFILES_GIT_DIR"
        else
            echo "Initializing new bare repository..."
            git init --bare "$DOTFILES_GIT_DIR"
        fi
    else
        echo "Using existing bare repository at $DOTFILES_GIT_DIR"
    fi

    # --- Configure repo ---
    git --git-dir="$DOTFILES_GIT_DIR" config core.hooksPath "$HOOKS_DIR"
    git --git-dir="$DOTFILES_GIT_DIR" config status.showUntrackedFiles no

    # --- Checkout ---
    echo "Checking out dotfiles to $DOTFILES_WORK_TREE"
    if ! git --git-dir="$DOTFILES_GIT_DIR" --work-tree="$DOTFILES_WORK_TREE" checkout; then
        echo "⚠️ Conflicts detected — backing up pre-existing files..."
        git --git-dir="$DOTFILES_GIT_DIR" --work-tree="$DOTFILES_WORK_TREE" checkout 2>&1 | \
            grep "^\s*\." | awk '{print $1}' | while read -r f; do
                SRC_PATH="$DOTFILES_WORK_TREE/$f"
                DEST_PATH="$DOTFILES_BACKUP_DIR/$f"
                mkdir -p "$(dirname "$DEST_PATH")"
                if [ -w "$(dirname "$SRC_PATH")" ]; then
                    mv "$SRC_PATH" "$DEST_PATH" 2>/dev/null || true
                else
                    sudo mv "$SRC_PATH" "$DEST_PATH" 2>/dev/null || true
                fi
            done
        git --git-dir="$DOTFILES_GIT_DIR" --work-tree="$DOTFILES_WORK_TREE" checkout
    fi

    # --- Record permissions ---
    echo "Recording file permissions..."
    git --git-dir="$DOTFILES_GIT_DIR" --work-tree="$DOTFILES_WORK_TREE" ls-files -z | \
        while IFS= read -r -d '' file; do
            FULL_PATH="$DOTFILES_WORK_TREE/$file"
            [ -e "$FULL_PATH" ] || continue
            stat --format='%n %a %u %g' "$FULL_PATH"
        done > "$DOTFILES_PERMS_FILE"

    # --- Commit initial state ---
    git --git-dir="$DOTFILES_GIT_DIR" --work-tree="$DOTFILES_WORK_TREE" add "$DOTFILES_PERMS_FILE" "$DOTFILES_BACKUP_DIR" || true
    git --git-dir="$DOTFILES_GIT_DIR" --work-tree="$DOTFILES_WORK_TREE" commit -m "Initialize permissions + backup tracking" || true

    # --- Write config file ---
    cat > "$DOTFILES_CONFIG_FILE" <<EOF
DOTFILES_GIT_DIR="$DOTFILES_GIT_DIR"
DOTFILES_WORK_TREE="$DOTFILES_WORK_TREE"
DOTFILES_INSTALL_MODE="$DOTFILES_INSTALL_MODE"
DOTFILES_DATA_DIR="$DOTFILES_DATA_DIR"
EOF

    # --- Summary ---
    echo
    echo "✅ Dotfiles setup complete."
    echo "Mode: $DOTFILES_INSTALL_MODE"
    echo "Bare repo: $DOTFILES_GIT_DIR"
    echo "Work tree: $DOTFILES_WORK_TREE"
    echo "Hooks: $HOOKS_DIR"
    echo "Config file: $DOTFILES_CONFIG_FILE"
    echo "Data directory: $DOTFILES_DATA_DIR"
    echo "Backup directory: $DOTFILES_BACKUP_DIR"
    echo "Permissions file: $DOTFILES_PERMS_FILE"
}
# -------------------------------
# Proxy commands to git
# -------------------------------
dotfiles_run() {
    git --git-dir="$DOTFILES_GIT_DIR" --work-tree="$DOTFILES_WORK_TREE" "$@"
}

# -------------------------------
# CLI argument parsing
# -------------------------------
case "${1:-}" in
    --setup) shift; dotfiles_setup "$@" ;;
    --list|-l) dotfiles_ls ;;
    --help|-h) dotfiles_help ;;
    --version) dotfiles_version ;;
    *) dotfiles_run "$@" ;;
esac
