#!/usr/bin/env bash
# 從 google/fonts repo 下載專案用到的字型到 ~/.fonts，再更新字型快取
# 任何一個字型下載失敗就直接停止，避免默默用備用字型渲染
set -euo pipefail

BASE="https://raw.githubusercontent.com/google/fonts/main"
DEST="${FONT_DIR:-$HOME/.fonts}/crayon-pantry"
mkdir -p "$DEST"

FONTS=(
  "apache/yellowtail/Yellowtail-Regular.ttf"
  "ofl/gochihand/GochiHand-Regular.ttf"
  "apache/specialelite/SpecialElite-Regular.ttf"
  "apache/homemadeapple/HomemadeApple-Regular.ttf"
  "ofl/playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf"
  "ofl/playfairdisplay/PlayfairDisplay-Italic%5Bwght%5D.ttf"
  "ofl/notoseriftc/NotoSerifTC%5Bwght%5D.ttf"
)

failed=0
for path in "${FONTS[@]}"; do
  name="$(basename "$path" | sed 's/%5B/[/; s/%5D/]/')"
  if [[ -s "$DEST/$name" ]]; then
    echo "已存在  $name"
    continue
  fi
  if curl -fsSL --retry 2 -o "$DEST/$name" "$BASE/$path"; then
    echo "已下載  $name"
  else
    echo "下載失敗  $name ($BASE/$path)" >&2
    rm -f "$DEST/$name"
    failed=1
  fi
done

if [[ "$failed" -ne 0 ]]; then
  echo "有字型下載失敗，請先處理再渲染，不要用備用字型交付" >&2
  exit 1
fi

fc-cache -f "$DEST" >/dev/null

# 確認 fontconfig 真的找得到每一套字型
missing=0
installed="$(fc-list : family)"
for family in "Yellowtail" "Gochi Hand" "Special Elite" "Homemade Apple" "Playfair Display" "Noto Serif TC"; do
  if ! grep -qi "$family" <<<"$installed"; then
    echo "fontconfig 找不到 $family" >&2
    missing=1
  fi
done
[[ "$missing" -eq 0 ]] || exit 1

echo "字型安裝完成：$DEST"
