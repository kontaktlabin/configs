vim9script

# ===============================
# Language Servers (yegappan/lsp)
# ===============================

augroup LspSetupGroup
  autocmd!
augroup END

# -------------------------------
# LSP Options (dict)
# -------------------------------
var lspOpts = {
  autoHighlightDiags: true,
  diagSignErrorText: '✘',
  diagSignWarningText: '▲',
  diagSignInfoText: '»',
  diagSignHintText: '⚑',
}

autocmd LspSetupGroup User LspSetup call LspOptionsSet(lspOpts)

# -------------------------------
# LSP Servers (list)
# -------------------------------
var lspServers = [
  {
    name: 'bashls',
    filetype: ['sh'],
    path: 'bash-language-server',
    args: ['start'],
  },
  {
    name: 'tsserver',
    filetype: ['javascript', 'typescript'],
    path: 'typescript-language-server',
    args: ['--stdio'],
  },
  {
    name: 'ruff',
    filetype: ['python'],
    path: 'ruff',
    args: ['server'],
  },
]

autocmd LspSetupGroup User LspSetup call LspAddServer(lspServers)

# -------------------------------
# Key mappings
# -------------------------------
nnoremap <silent> gd :LspGotoDefinition<CR>
nnoremap <silent> gr :LspShowReferences<CR>
nnoremap <silent> K  :LspHover<CR>
nnoremap <silent> gl :LspDiag current<CR>
nnoremap <silent> <leader>nd :LspDiag next<CR>:LspDiag current<CR>
nnoremap <silent> <leader>pd :LspDiag prev<CR>:LspDiag current<CR>

# -------------------------------
# Completion
# -------------------------------
autocmd LspSetupGroup FileType python,javascript,typescript,sh setlocal omnifunc=lsp#complete
inoremap <silent> <C-Space> <C-x><C-o>

# -------------------------------
# Format on Save (Ruff)
# -------------------------------
def FormatOnSave()
  if &filetype ==# 'python'
    silent! LspFormat
  endif
enddef

autocmd LspSetupGroup BufWritePre *.py call FormatOnSave()
