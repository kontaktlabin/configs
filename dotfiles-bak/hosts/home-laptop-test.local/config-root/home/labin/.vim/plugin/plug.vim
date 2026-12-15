if exists('g:loaded_plug')
  finish
endif
let g:loaded_plug = 1

command! PlugInstall call plug#install()
command! PlugUpdate  call plug#update()
command! -nargs=1 PlugRemove call plug#remove(<q-args>)
