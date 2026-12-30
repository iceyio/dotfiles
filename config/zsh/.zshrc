HISTFILE=~/.zsh_history
HISTSIZE=10000
SAVEHIST=10000
setopt inc_append_history share_history extended_history
setopt hist_ignore_all_dups hist_save_no_dups hist_ignore_space hist_verify

alias c=clear
alias cd=z
alias ..='cd ..'
alias ...='cd ../..'
alias ls='eza --icons --group-directories-first --git'
alias l='eza -lh --icons'
alias ll='eza -l --icons --group-directories-first'
alias la='eza -la --icons --group-directories-first'
alias lt='eza --tree --icons'
alias vim=nvim
alias find=fd
alias mkdir='mkdir -p'

mcd() { mkdir -p "$1" && cd "$1" }

mkdir -p ~/.cache/zsh
autoload -Uz compinit && compinit -d ~/.cache/zsh/zcompdump
_comp_options+=(globdots)

bindkey -v
bindkey '^[[A' history-beginning-search-backward
bindkey '^[[B' history-beginning-search-forward

eval "$(zoxide init zsh)"
eval "$(fzf --zsh)"
export STARSHIP_CONFIG=~/.config/starship/starship.toml
eval "$(starship init zsh)"

ZSH_AUTOSUGGEST_STRATEGY=(history completion)
source /usr/share/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh

typeset -A ZSH_HIGHLIGHT_STYLES
ZSH_HIGHLIGHT_STYLES[command]=fg=white
ZSH_HIGHLIGHT_STYLES[builtin]=fg=white
ZSH_HIGHLIGHT_STYLES[alias]=fg=white
# has to be sourced last
source /usr/share/zsh/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh

fastfetch
