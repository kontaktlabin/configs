#!/usr/bin/env bash

# Setup Script for Dotfiles: Pre-run and Post-run tasks

# Pre-run function: This will run before the main logic in dotfiles
pre_run() {
    echo "Running pre-run checks..."

    # Set up logging
    setup_logging

    # Load configuration settings
    configure

    # Check for required dependencies (e.g., git)
    check_dependencies

    # Clone dotfiles repo if it doesn't exist
    clone_dotfiles
}

# Post-run function: This will run after the main dotfiles logic
post_run() {
    echo "Running post-run tasks..."

    # Summary of changes
    echo "Dotfiles run completed."

    # Offer to view the log
    if [[ -f "$DOTFILES_LOG" ]]; then
        echo "Log file: $DOTFILES_LOG"
        read -rp "Do you want to view the log? (y/n): " viewlog
        if [[ $viewlog =~ ^[Yy]$ ]]; then
            tail "$DOTFILES_LOG"
        fi
    else
        echo "No log file found."
    fi
}

# Logging Functions

setup_logging() {
    RED="" GREEN="" YELLOW="" BLUE="" CYAN="" BOLD="" NORMAL=""

    if command -v tput &>/dev/null; then
        BLUE=$(tput setaf 4)
        GREEN=$(tput setaf 2)
        CYAN=$(tput setaf 6)
        YELLOW=$(tput setaf 3)
        RED=$(tput setaf 1)
        NORMAL=$(tput sgr0)
        BOLD=$(tput bold)
    fi

    # Actual logging functions
    _log() {
        local level="$1"
        local symbol="$2"
        local color="$3"
        shift 3
        local message="$*"

        echo "$(date '+%F %T') ${level}: ${message}" >> "${DOTFILES_LOG}"
        printf "%s%s:%s %s\n" "${color}" "${symbol}" "${NORMAL}" "${message}"
    }

    _process() { _log "PROCESSING" "● Process" "${BLUE}" "$@"; }
    _success() { _log "SUCCESS"    "✓ Success" "${GREEN}" "$@"; }
    _info()    { _log "INFO"       "ℹ Info"    "${CYAN}" "$@"; }
    _warning() { _log "WARNING"    "! Warning" "${YELLOW}" "$@"; }
    _failure() { _log "FAILURE"    "✗ Failure" "${RED}" "$@"; return 1; }
}

# Configuration and Dependency Check Functions

configure() {
    : "${GITHUB_USER:=leabstrait}"
    : "${GITHUB_REPO:=dotfiles}"
    : "${DOTFILES_DIR:=$HOME/$GITHUB_REPO}"
    : "${HOST_DIR:=$DOTFILES_DIR/hosts/$(hostnamectl hostname 2>/dev/null || hostname)}"
    : "${CONFIG_ROOT:=$HOST_DIR/config-root}"
    : "${DOTFILES_LOG:=$HOME/dotfiles.log}"

    echo "Configuration loaded:"
    echo "  DOTFILES_DIR: $DOTFILES_DIR"
    echo "  HOST_DIR: $HOST_DIR"
    echo "  CONFIG_ROOT: $CONFIG_ROOT"
    echo "  DOTFILES_LOG: $DOTFILES_LOG"
}

# Check dependencies (git, tput)
check_dependencies() {
    check_git() {
        if ! command -v git &>/dev/null; then
            _failure "Error: git is required."
            exit 1
        fi
    }

    check_ncurses() {
        if ! command -v tput &>/dev/null; then
            _warning "Warning: tput not available. Colors disabled."
            return 1
        fi
        return 0
    }
    check_git
    check_ncurses

}

# Clone repo if missing
clone_dotfiles() {
    [[ ! -d "${DOTFILES_DIR}" ]] || { _warning "${DOTFILES_DIR} already exists"; return 0; }
    _process "→ Creating directory at ${DOTFILES_DIR} and setting permissions"
    mkdir -p "${DOTFILES_DIR}"

    _process "→ Cloning repository to ${DOTFILES_DIR}"
    git clone "https://github.com/${GITHUB_USER}/${GITHUB_REPO}.git" "${DOTFILES_DIR}"

    if [[ $? -eq 0 ]]; then
        _success "${DOTFILES_DIR} created, repository cloned"

        # Change to the dotfiles directory
        cd "${DOTFILES_DIR}" || return 1

        # Change the remote URL to use SSH
        _process "→ Changing remote URL to SSH. Make sure to generate and add SSH keys"
        git remote set-url origin "git@github.com:${GITHUB_USER}/${GITHUB_REPO}.git"

        if [[ $? -eq 0 ]]; then
            _success "Remote URL changed to SSH"
            return 0
        else
            _failure "Failed to change remote URL to SSH"
            return 1
        fi
    else
        _failure "Failed to clone repository"
        return 1
    fi
}
