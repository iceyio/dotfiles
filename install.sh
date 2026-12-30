#!/usr/bin/env bash
set -euo pipefail

DRY_RUN=0
CHECK_MODE=0

usage() {
  cat <<EOF
Usage: $(basename "$0") [-n|--dry-run] [-c|--check] [-h|--help]

Symlink config/* and home/* entries into XDG config and \$HOME.
Existing non-matching targets are backed up before linking.
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    -n|--dry-run)
      DRY_RUN=1
      shift
      ;;
    -c|--check)
      CHECK_MODE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

REPO_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}"
BACKUP_BASE="${XDG_DATA_HOME:-$HOME/.local/share}/dotfiles-backups"
BACKUP_DIR="$BACKUP_BASE/$(date +%Y%m%d-%H%M%S)"
BACKUP_CREATED=0

linked_count=0
skipped_count=0
backed_up_count=0
ok_count=0
fail_count=0

link_entry() {
  local src="$1"
  local dest="$2"
  local backup_rel="$3"
  local dest_parent

  if [ "$CHECK_MODE" -eq 1 ]; then
    if [ -L "$dest" ] && [ -e "$dest" ] && [ "$(readlink -f "$dest")" = "$(readlink -f "$src")" ]; then
      echo "[ok] $dest -> $src"
      ok_count=$((ok_count + 1))
    else
      echo "[fail] $dest (expected -> $src)"
      fail_count=$((fail_count + 1))
    fi
    return
  fi

  if [ -L "$dest" ] && [ "$(readlink -f "$dest")" = "$(readlink -f "$src")" ]; then
    echo "[skip] $dest already linked"
    skipped_count=$((skipped_count + 1))
    return
  fi

  if [ -e "$dest" ] || [ -L "$dest" ]; then
    if [ "$DRY_RUN" -eq 1 ]; then
      echo "[dry-run] backup $dest -> $BACKUP_DIR/$backup_rel"
    else
      if [ "$BACKUP_CREATED" -eq 0 ]; then
        mkdir -p "$BACKUP_DIR"
        BACKUP_CREATED=1
      fi
      mkdir -p "$(dirname "$BACKUP_DIR/$backup_rel")"
      mv "$dest" "$BACKUP_DIR/$backup_rel"
      echo "[backup] $dest -> $BACKUP_DIR/$backup_rel"
    fi
    backed_up_count=$((backed_up_count + 1))
  fi

  dest_parent="$(dirname "$dest")"
  if [ "$DRY_RUN" -eq 1 ]; then
    [ -d "$dest_parent" ] || echo "[dry-run] mkdir -p $dest_parent"
    echo "[dry-run] link $dest -> $src"
  else
    mkdir -p "$dest_parent"
    ln -s "$src" "$dest"
    echo "[link] $dest -> $src"
  fi
  linked_count=$((linked_count + 1))
}

# these write state into their dir, so link files one by one
is_file_linked_app() {
  case "$1" in
    btop|cava|cmus|mpd) return 0 ;;
    *) return 1 ;;
  esac
}

shopt -s dotglob nullglob

for src in "$REPO_DIR/config"/*; do
  [ -e "$src" ] || continue
  name="$(basename "$src")"
  if is_file_linked_app "$name" && [ -d "$src" ]; then
    for file_src in "$src"/*; do
      [ -e "$file_src" ] || continue
      file="$(basename "$file_src")"
      link_entry "$file_src" "$CONFIG_DIR/$name/$file" "config/$name/$file"
    done
  else
    link_entry "$src" "$CONFIG_DIR/$name" "config/$name"
  fi
done

for src in "$REPO_DIR/home"/*; do
  [ -e "$src" ] || continue
  name="$(basename "$src")"
  link_entry "$src" "$HOME/$name" "home/$name"
done

shopt -u dotglob nullglob

TPM_DIR="$HOME/.tmux/plugins/tpm"
if [ "$CHECK_MODE" -eq 0 ] && [ ! -d "$TPM_DIR" ]; then
  if [ "$DRY_RUN" -eq 1 ]; then
    echo "[dry-run] clone tmux-plugins/tpm -> $TPM_DIR"
  else
    mkdir -p "$(dirname "$TPM_DIR")"
    git clone --depth=1 https://github.com/tmux-plugins/tpm "$TPM_DIR"
    echo "[clone] tmux-plugins/tpm -> $TPM_DIR"
  fi
fi

echo ""
if [ "$CHECK_MODE" -eq 1 ]; then
  echo "Check summary: $ok_count ok, $fail_count failed."
  [ "$fail_count" -eq 0 ]
elif [ "$DRY_RUN" -eq 1 ]; then
  echo "Dry-run summary: $linked_count to link ($backed_up_count to backup), $skipped_count already linked."
else
  echo "Summary: $linked_count linked, $skipped_count skipped, $backed_up_count backed up."
  if [ "$BACKUP_CREATED" -eq 1 ]; then
    echo "Backups saved to: $BACKUP_DIR"
  fi
fi
