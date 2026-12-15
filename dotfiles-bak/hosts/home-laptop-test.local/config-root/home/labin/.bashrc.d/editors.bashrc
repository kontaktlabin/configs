# Editors, viewers, and related functions

# Edit environment settings
export WORDCHARS=${WORDCHARS//\/[&.;]/} # Exclude certain characters from word boundaries
export PROMPT_EOL_MARK=''               # Remove the trailing % at the end of newlines

# Less configuration
export LESS="-S -R -F --incsearch --mouse --use-color -Dd+30 -Du+33 -Ds+99 -DP255.29 -DR255.29 -DE255.160 -DS255.33"

# Colorize man pages with less
export MANPAGER="less"
export MANROFFOPT="-P -c"

# Default editor
export EDITOR=vim
export VISUAL=vim

# Function to run help or man page
function run-help() {
	COMMAND=$(echo "$READLINE_LINE" | sed 's/^[ \t]*//;s/[ \t]*$//')
echo "sdf${COMMAND}sdfs"
   help "$COMMAND" || man "$COMMAND"  || bash -c "${COMMAND} --help"  
#man "$COMMAND"  
}
bind -m vi-insert -x '"\eh": run-help' # Alt + h for help or manpage

# Use bat instead of cat 
alias cat="bat"

# diff with color
alias diff="diff --color=auto"

# grep with color
alias grep="grep --color=auto"

# Key bindings for editor
bind -x '"\ev": vim' # Esc + v to open vim
