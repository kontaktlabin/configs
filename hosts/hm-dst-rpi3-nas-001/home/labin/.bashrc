# ~/.bashrc — minimal starter for hm-dst-rpi3-nas-001 (Raspberry Pi 3 NAS)

# If not running interactively, do nothing.
case $- in
    *i*) ;;
      *) return;;
esac

# History settings
HISTSIZE=1000
HISTFILESIZE=2000
HISTCONTROL=ignoreboth
shopt -s histappend

# Prompt
PS1='\u@h:\w\$ '

# Useful defaults
set -o emacs
shopt -s checkwinsize
