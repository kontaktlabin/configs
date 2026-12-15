
### Initialization

`git init --bare $HOME/.dotfiles`

In `.bashrc`

```bash
alias dotfiles_prefix="GIT_DIR=$HOME/.dotfiles GIT_WORK_TREE=/"
alias dotfiles="dotfiles_prefix git"
dotfiles config --local status.showUntrackedFiles no
```
