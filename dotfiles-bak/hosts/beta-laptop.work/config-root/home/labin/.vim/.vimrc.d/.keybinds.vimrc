" Leader Key Setup
let mapleader=" "              " Set leader key to space (default is \)

" Arrow Key Disabling
nnoremap <Up> <Nop>             " Disable Up Arrow key in normal mode
inoremap <Up> <Nop>             " Disable Up Arrow key in normal mode
vnoremap <Up> <Nop>             " Disable Up Arrow key in normal mode

nnoremap <Down> <Nop>           " Disable Down Arrow key in normal mode
inoremap <Down> <Nop>           " Disable Down Arrow key in normal mode
vnoremap <Down> <Nop>           " Disable Down Arrow key in normal mode

nnoremap <Left> <Nop>           " Disable Left Arrow key in normal mode
inoremap <Left> <Nop>           " Disable Left Arrow key in normal mode
vnoremap <Left> <Nop>           " Disable Left Arrow key in normal mode

nnoremap <Right> <Nop>          " Disable Right Arrow key in normal mode
inoremap <Right> <Nop>          " Disable Right Arrow key in normal mode
vnoremap <Right> <Nop>          " Disable Right Arrow key in normal mode


" NetRW Settings
let g:netrw_banner = 0         " Hide NetRW banner
let g:netrw_liststyle = 3      " Use tree-style view
let g:netrw_browse_split = 4   " Open in previous window (not new window)
let g:netrw_altv = 1           " Use vertical split by default
let g:netrw_winsize = 25       " Set window size for NetRW to 25 columns
let g:netrw_keepdir = 1        " Retain the previous directory when closing

" Keybindings for NetRW
nnoremap <leader>cd :Ex<CR>     " Open NetRW file explorer
nnoremap <leader>e :Lexplore!<CR> " Toggle NetRW file explorer

" Window/Pane Navigation and Management
nnoremap <leader>sv :vsplit<CR>  " Vertical split
nnoremap <leader>sh :split<CR>   " Horizontal split
nnoremap <leader>wq :close<CR>   " Close current window

" Move between panes using Ctrl+hjkl (tmux-style)
nnoremap <leader><C-h> <C-w>h
nnoremap <leader><C-j> <C-w>j
nnoremap <leader><C-k> <C-w>k
nnoremap <leader><C-l> <C-w>l

" Resize panes with leader + arrow keys
nnoremap <leader><S-h>  :vertical resize -5<CR>
nnoremap <leader><S-j> :vertical resize +5<CR>
nnoremap <leader><S-k>  :resize +5<CR>
nnoremap <leader><S-l>  :resize -5<CR>

" FZF Keybindings
nnoremap <leader>ff :Files<CR>       " Find files
nnoremap <leader>fg :GFiles<CR>      " Search Git files
nnoremap <leader>fo :History<CR>
nnoremap <leader>fb :Buffers<CR>     " Switch between open buffers
nnoremap <leader>fq :CList<CR>    " For quickfix list
nnoremap <leader>fl :Lines<CR>       " Search lines in the current file
nnoremap <leader>fh :Helptags<CR>    " Search help tags

" Grep current string
nnoremap <leader>fs :Rg <C-r><C-w><CR>

" Grep input string (fzf prompt)
nnoremap <leader>fg :Rg<Space>

" Grep for current file name (without extension)
nnoremap <leader>fc :execute 'Rg ' . expand('%:t:r')<CR>

" Find files in your Vim config
nnoremap <leader>fi :Files ~/.vim<CR>

" Esc with jk or kj
inoremap kj <Esc>
vnoremap kj <Esc>
inoremap jk <Esc>
vnoremap jk <Esc>
nnoremap jk <Esc>
nnoremap jk <Esc>

" Quick Save
nnoremap <leader>w :w<CR>           " Save the file with leader + w
nnoremap <leader>wa :wa<CR>           " Save all file with leader + wa

" Which key Plugin
nnoremap <silent> <leader> :WhichKey '<Space>'<CR>
