# fzf - the fuzzy finder

if command -v fzf &>/dev/null; then
    # Source fzf
    eval "$(fzf --bash)"

    # fzf options
    export FZF_DEFAULT_OPTS="
        # --padding 1%
	--multi
        --separator="─"
        --scrollbar="║"
	# --border sharp
        # --border-label '╢ fuzzy finder ╟'
        # --border-label-pos '-5'
        --preview-window 'border-sharp'
        --info inline-right:'matched (sel) '
        --prompt '▶ '
        --pointer ' ⟹'
        --marker '● '
        --layout reverse
        --bind '?:toggle-preview'
        --bind 'ctrl-y:execute-silent(printf {} | cut -f 2- | wl-copy --trim-newline)'
        --bind 'change:top'
        --header-first
        --header 'fzf

    CTRL-c or ESC: quit
    CTRL-Y: copy selection into clipboard
    ?: toggle preview (if available)

    '
    "

    # colors (GitHub Light)
    export FZF_DEFAULT_OPTS="$FZF_DEFAULT_OPTS
        --color bg:-1,fg:-1
        --color preview-bg:-1,preview-fg:-1
        --color bg+:-1,fg+:#218bff
        --color header:#1b7c83
        --color label:#1b7c83
	# remove outer border later
        # --color border:#6e7781,
	--color preview-border:#6e7781
        --color scrollbar:#1b7c83,preview-scrollbar:#1b7c83
        --color pointer:#218bff,marker:#218bff,spinner:#1b7c83
        --color prompt:#218bff,info:#1b7c83
        --color hl:#a40e26,hl+:#cf222e
        --color separator:#6e7781
    "

    export FZF_CTRL_R_OPTS="
        --preview 'echo {}'
        --preview-window 'down:3:hidden:wrap'
        --height 70%
    "

    export FZF_ALT_C_OPTS="
        --preview 'eza --color=always --tree {}'
        --height 70%
    "

    export FZF_CTRL_T_OPTS="
        --preview '(bat --color=always {} || eza --color=always --tree {}) 2> /dev/null'
        --height 70%
    "
else
    # fzf is not available
    echo "fzf not found, skipping fzf initialization"
fi
