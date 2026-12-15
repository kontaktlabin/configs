# Source configuration
source $HOST_DIR/config.sh

# Host-specific functions for master to call

# Install yay AUR helper
install_yay() {
    if [[ -z $(command -v yay) ]]; then
        _process "→ Installing yay"
        git clone https://aur.archlinux.org/yay-bin.git $HOME/yay-bin
        cd $HOME/yay-bin || return 1
        makepkg -si
        cd - || return 1
        rm -rf $HOME/yay-bin
        _success "→ yay installed"
        return 0
    else
        _success "→ yay already installed"
        return 0
    fi
}

# Install packages from $PKG_LIST using yay
install_packages() {
    _process "→ Installing packages with yay"
    if [[ -f $PKG_LIST ]]; then
        if [[ -s $PKG_LIST ]]; then
            yay -S --needed - <"$PKG_LIST" || return 1
            _success "→ Packages installed"
        else
            _success "→ No packages to install (list is empty)"
        fi
        return 0
    else
        _failure "→ Package list not found"
        return 1
    fi
}


# Enable services from /.enabled-services-system and $HOME/.enabled-services-user
enable_services() {
    _process "→ Enabling services"
    if [[ -f /.enabled-services-system ]]; then
        sudo systemctl daemon-reload
        sudo systemctl enable --now $(</.enabled-services-system)
        _success "→ System services enabled"
        sleep 1
        sudo systemctl status --no-pager $(</.enabled-services-system)
    fi

    if [[ -f $HOME/.enabled-services-user ]]; then
        systemctl --user daemon-reload
        systemctl --user enable --now $(<$HOME/.enabled-services-user)
        _success "→ User services enabled"
        sleep 1
        systemctl --user status --no-pager $(<$HOME/.enabled-services-user)
    fi

    return 0
}

# Join user groups from $HOME/.groups-user
join_groups() {
    _process "→ Joining groups"
    if [[ -f $HOME/.groups-user ]]; then
        sudo usermod -aG $(tr '\n' ',' <$HOME/.groups-user | sed 's/,$//') $USER || return 1
        _success "→ User groups joined"
        sleep 1
        groups || return 1
        _success "→ Current user groups"
        sleep 1
        cat $HOME/.groups-user | xargs -I {} newgrp {} || return 1
        _success "→ New group added"
        sleep 1
        return 0
    fi
}

# Pre-deploy and Post-deploy hooks

pre_deploy() {
    # Example: install packages before installing configs
    :
    # install_yay
    # install_packages
}

post_deploy() {
    # Example: enable services and join groups after installing configs
    :
    # join_groups
    # enable_services
}
