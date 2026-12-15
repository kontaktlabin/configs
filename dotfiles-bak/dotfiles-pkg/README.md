# Dotfiles

Bare-Git dotfiles manager for Arch Linux, with permission tracking, backups, and hooks.

---

## Installation Options

### 1. Install via Arch package (recommended)

```bash
git clone <repo>/dotfiles-pkg.git
cd dotfiles-pkg
makepkg -si
Installs:

/usr/local/bin/dotfiles-setup

/usr/local/bin/dotfiles

/usr/share/doc/dotfiles/README.md
```

### 2. Quick bootstrap via curl
For users who don’t want to build the package:

```bash
# Default home-local installation
curl -fsSL https://raw.githubusercontent.com/leabstrait/dotfiles/main/dotfiles-setup.sh | bash

# Optional: override repo URL
export DOTFILES_REPO_URL="https://github.com/youruser/dotfiles.git"
curl -fsSL https://raw.githubusercontent.com/leabstrait/dotfiles/main/dotfiles-setup.sh | bash

# Optional: system-wide mode (requires root)
sudo DOTFILES_INSTALL_MODE=system curl -fsSL https://raw.githubusercontent.com/leabstrait/dotfiles/main/dotfiles-setup.sh | sudo bash
```
Handles cloning, checkout, backups, hooks, and permissions automatically.

### Usage
Bootstrap home-local (default)
```bash
dotfiles-setup
dotfiles status
```
System-wide mode (requires root)
```bash
sudo DOTFILES_INSTALL_MODE=system dotfiles-setup
sudo DOTFILES_DIR=/opt/dotfiles-bare DOTFILES_WORK_TREE=/ dotfiles status
```
    
Git wrapper
```bash
dotfiles add ~/.bashrc
dotfiles commit -m "update dotfiles"
dotfiles push
```

Directory layout
```bash
# Home-local mode
~/.dotfiles
~/.config/dotfiles/
~/.local/share/dotfiles/backup
~/.local/bin/dotfiles-setup, dotfiles

# System-wide mode
/opt/dotfiles-bare
/etc/dotfiles/
 /var/lib/dotfiles/backup
/usr/local/bin/dotfiles-setup, dotfiles
```

### Notes
Default repo URL is hardcoded in the bootstrap script for curl convenience but can be overridden:

```bash
export DOTFILES_REPO_URL="https://github.com/youruser/dotfiles.git"
```

Hooks automatically save and restore file permissions.

---

## 3️⃣ Advantages

- Users can **install via Arch package** (`makepkg`) for proper system integration.  
- Users can **quickly bootstrap via curl** on any Arch system or other Linux.  
- Supports **home-local** or **system-wide** installation.  
- Hooks, backups, and permissions fully automated.  

---

