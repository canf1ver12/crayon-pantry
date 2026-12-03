#!/usr/bin/env bash
# 把 SVG 轉成寬度 2 倍的 PNG，輸出在 SVG 旁邊（同檔名、副檔名 .png）
# 用法：scripts/render.sh path/to/a.svg [path/to/b.svg ...]
set -euo pipefail

if ! command -v rsvg-convert >/dev/null; then
  echo "找不到 rsvg-convert，請先安裝 librsvg（例如 apt install librsvg2-bin 或 brew install librsvg）" >&2
  exit 1
fi

if [[ $# -eq 0 ]]; then
  echo "用法：$0 file.svg [...]" >&2
  exit 1
fi

for svg in "$@"; do
  # 讀 <svg> 標籤上的 width，忽略 px 單位
  width="$(python3 - "$svg" <<'PY'
import re, sys
head = open(sys.argv[1], encoding="utf-8").read(4000)
tag = re.search(r"<svg\b[^>]*>", head, re.S)
m = tag and re.search(r'\bwidth="([\d.]+)', tag.group(0))
print(int(float(m.group(1))) if m else "")
PY
)"
  if [[ -z "$width" ]]; then
    echo "$svg 的 <svg> 標籤沒有 width，無法計算輸出尺寸" >&2
    exit 1
  fi
  out="${svg%.svg}.png"
  rsvg-convert -w "$((width * 2))" -o "$out" "$svg"
  echo "已輸出 $out（寬 $((width * 2)) px）"
done
