" Bash
call LspAddServer([#{name: 'bashls',
                 \   filetype: 'sh',
                 \   path: '/usr/bin/bash-language-server',
                 \   args: ['start']
                 \ }])

" Typescript
call LspAddServer([#{name: 'tsserver',
                 \   filetype: ['javascript', 'typescript'],
                 \   path: '/usr/bin/typescript-language-server',
                 \   args: ['--stdio']
                 \ }])

" Python
call LspAddServer([#{name: 'ruff',
                 \   filetype: 'python',
                 \   path: '/usr/bin/ruff',
                 \   args: ['server'],
                 \ }])   

call LspAddServer([#{name: 'pylsp',
                 \   filetype: 'python',
                 \   path: '/usr/bin/pylsp',
                 \   args: []
                 \ }])
