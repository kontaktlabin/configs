# Dotfiles
alias dotfiles-env="GIT_DIR=$HOME/.dotfiles GIT_WORK_TREE=/"
alias dotfiles="dotfiles-env git"
alias dotfiles-tig="dotfiles-env tig"
dotfiles config --local status.showUntrackedFiles no


dotfiles-clone(){
    git clone --bare https://github.com/leabstrait/dotfiles.git $HOME/.dotfiles
    mkdir -p .dotfiles-backup
    dotfiles checkout
    if [ $? = 0 ]; then
    echo "Checked out dotfiles.";
    else
        echo "Backing up pre-existing dot files.";
        dotfiles checkout 2>&1 | egrep "\s+\." | awk {'print $1'} | xargs -I{} mv {} .dotfiles-backup/{}
    fi;
    dotfiles checkout
    dotfiles config --local status.showUntrackedFiles no
}

dotfiles-ls(){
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
