" Basic Settings
set nocompatible               " Disable vi compatibility for modern Vim features
syntax on                      " Enable syntax highlighting
filetype plugin indent on      " Enable filetype detection, plugins, and indentation

" Search
set ignorecase                 " Case-insensitive search
set hlsearch                   " Highlight all search matches
set incsearch                  " Incremental search (matches as you type)

" Line Numbers
set number                     " Show absolute line numbers
set relativenumber             " Show relative line numbers (relative to the current line)
set hidden                     " Allow hidden buffers (don't lose data on buffer switch)
set nowrap                     " Disable line wrapping, horizontal scrolling instead

" Indentation and Tabs
set expandtab                  " Use spaces instead of tabs
set shiftwidth=4               " Set indentation width to 4 spaces
set softtabstop=4                  
set tabstop=4                  " Set tab width to 4 spaces
set smartindent
set backspace=indent,eol,start

" Window and Pane Management
set splitbelow                 " Open horizontal splits below
set splitright                 " Open vertical splits to the right
set mouse=a                    " Enable mouse support in all modes


