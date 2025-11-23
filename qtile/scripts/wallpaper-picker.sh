#!/usr/bin/env bash
set -euo pipefail

WALL_DIR="${WALL_DIR:-$HOME/Pictures/wallpaper}"
CACHE_DIR="${CACHE_DIR:-$HOME/.cache/wallthumbs}"
THUMB_SIZE="${THUMB_SIZE:-256}"
ROFI_PROMPT="${ROFI_PROMPT:-Wallpaper}"
STATE_FILE="${STATE_FILE:-$HOME/.config/qtile/state/last_wallpaper.txt}"

mkdir -p "$CACHE_DIR"

# Collect images
# shellcheck disable=SC2207
mapfile -t IMAGES < <(find "$WALL_DIR" -type f -iregex '.*\.\(png\|jpe?g\|webp\|bmp\)$' -print0 | sort -z | xargs -0 -I{} printf "%s\n" "{}")
[ ${#IMAGES[@]} -gt 0 ] || { notify-send "Wallpaper Picker" "No images found in $WALL_DIR"; exit 1; }

# Resolve function: prefer realpath, fall back to readlink -f
_resolve() {
  if command -v realpath >/dev/null 2>&1; then realpath -m -- "$1"
  else readlink -f -- "$1" 2>/dev/null || printf "%s" "$1"
  fi
}

# Compute preselected row for rofi (0 = Random)
selected_row=0
if [ -s "$STATE_FILE" ]; then
  last_raw="$(head -n1 "$STATE_FILE")"
  last="$(_resolve "$last_raw")"
  # Find the exact path match among IMAGES
  for i in "${!IMAGES[@]}"; do
    if [ "$(_resolve "${IMAGES[$i]}")" = "$last" ]; then
      selected_row=$((i + 1)) # +1 because row 0 is Random
      break
    fi
  done
fi

# Make a tiny placeholder icon for Random (once)
RAND_ICON="$CACHE_DIR/.random_${THUMB_SIZE}.png"
if [ ! -f "$RAND_ICON" ]; then
  convert -size "${THUMB_SIZE}x${THUMB_SIZE}" canvas:gray "$RAND_ICON"
  convert "$RAND_ICON" -gravity center -pointsize 22 -annotate 0x0+0+0 "Random" "$RAND_ICON" || true
fi

# Build the menu -> rofi, using real NULs (\x00) and \x1f
idx="$(
  {
    # Row 0: Random
    printf '🎲 Random\x00icon\x1f%s\n' "$RAND_ICON"

    # Rows 1..N: files with thumbnails
    for img in "${IMAGES[@]}"; do
      base="$(basename "$img")"
      safe="$(printf "%s" "$base" | tr '\n' ' ')"   # guard against newlines
      thumb="$CACHE_DIR/${base%.*}_thumb_${THUMB_SIZE}.png"
      if [ ! -f "$thumb" ]; then
        convert "$img" -thumbnail "${THUMB_SIZE}x${THUMB_SIZE}^" -gravity center -extent "${THUMB_SIZE}x${THUMB_SIZE}" "$thumb" || thumb="$img"
      fi
      printf '%s\x00icon\x1f%s\n' "$safe" "$thumb"
    done
  } | rofi -dmenu -i -format i -show-icons -p "$ROFI_PROMPT" -width 80 \
       -selected-row "$selected_row" \
       -theme "$HOME/.config/rofi/wallpaper-picker.rasi"
)" || exit 0

# Resolve selection
if [[ "$idx" == "0" ]]; then
  sel="${IMAGES[$RANDOM % ${#IMAGES[@]}]}"
else
  sel_index=$((idx - 1))
  sel="${IMAGES[$sel_index]}"
fi

# Apply the same image to every connected output (one atomic update)
# shellcheck disable=SC2207
outputs=($(xrandr --query | awk '/ connected/{print $1}'))
args=()
for _ in "${outputs[@]}"; do args+=("$sel"); done
feh --bg-fill "${args[@]}"

# Save last wallpaper
mkdir -p "$(dirname "$STATE_FILE")"
printf '%s\n' "$sel" > "$STATE_FILE"
