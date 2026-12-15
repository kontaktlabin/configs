let s:root      = expand('~/.vim/pack/plug')
let s:start_dir = s:root . '/start'
let s:opt_dir   = s:root . '/opt'
let s:plugins   = []

" -------------------------
" Register plugin
" -------------------------
function! plug#add(repo, ...) abort
  let opts = get(a:, 1, {})
  let name = get(opts, 'name', fnamemodify(a:repo, ':t'))

  call add(s:plugins, {
        \ 'repo': a:repo,
        \ 'name': name,
        \ 'lazy': get(opts, 'lazy', 0),
        \ 'on_cmd': get(opts, 'on_cmd', []),
        \ 'on_ft': get(opts, 'on_ft', [])
        \ })

  if !empty(get(opts, 'on_cmd', []))
    call s:setup_cmd_lazy(name, opts.on_cmd)
  endif

  if !empty(get(opts, 'on_ft', []))
    call s:setup_ft_lazy(name, opts.on_ft)
  endif
endfunction

" -------------------------
" Install
" -------------------------
function! plug#install() abort
  call mkdir(s:start_dir, 'p')
  call mkdir(s:opt_dir, 'p')

  for p in s:plugins
    let dir = (p.lazy ? s:opt_dir : s:start_dir) . '/' . p.name

    if !isdirectory(dir)
      echo 'Installing ' . p.repo
      call system(
      \ 'git clone ' .
      \ shellescape(p.repo) . ' ' .
      \ shellescape(dir)
      \ )
    endif
  endfor
endfunction

" -------------------------
" Update
" -------------------------
function! plug#update() abort
  for p in s:plugins
    let dir = (p.lazy ? s:opt_dir : s:start_dir) . '/' . p.name
    if isdirectory(dir)
      echo 'Updating ' . p.name
      call system(
      \ 'git -C ' .
      \ shellescape(dir) .
      \ ' pull'
      \ )
    endif
  endfor
endfunction

" -------------------------
" Remove
" -------------------------
function! plug#remove(name) abort
  for dir in [s:start_dir, s:opt_dir]
    let path = dir . '/' . a:name
    if isdirectory(path)
      call delete(path, 'rf')
      echo 'Removed ' . a:name
      return
    endif
  endfor
  echo 'Plugin not found: ' . a:name
endfunction

" -------------------------
" Manual lazy load
" -------------------------
function! plug#load(name) abort
  execute 'packadd ' . a:name
endfunction

" -------------------------
" Lazy by command
" -------------------------
function! s:setup_cmd_lazy(name, cmds) abort
  for cmd in a:cmds
    execute printf(
          \ 'command! -nargs=* %s call plug#load("%s") | delcommand %s | execute "%s <args>"',
          \ cmd, a:name, cmd, cmd
          \ )
  endfor
endfunction

" -------------------------
" Lazy by filetype
" -------------------------
function! s:setup_ft_lazy(name, fts) abort
  augroup plug_ft_implug{a:name}
    autocmd!
    for ft in a:fts
      execute printf(
            \ 'autocmd FileType %s call plug#load("%s")',
            \ ft, a:name
            \ )
    endfor
  augroup END
endfunction
