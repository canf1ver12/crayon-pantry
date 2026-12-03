#!/usr/bin/env python3
"""建立一張新的空白畫布 SVG

畫布會自動帶入：正確尺寸、暖白底色加紙紋濾鏡、固定濾鏡模板、字型樣式
濾鏡和字型都從 templates/ 讀取，所以只要改 templates/ 一個地方就好

用法：
    python3 scripts/new_canvas.py poster examples/tomato-poster/tomato-poster.svg
    python3 scripts/new_canvas.py card out.svg --size 600x900
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_defs() -> str:
    text = (ROOT / "templates" / "defs.svg").read_text(encoding="utf-8")
    match = re.search(r"<defs>.*?</defs>", text, re.S)
    if not match:
        sys.exit("templates/defs.svg 裡找不到 <defs> 區塊")
    return match.group(0)


def main() -> None:
    palette = json.loads((ROOT / "palette.json").read_text(encoding="utf-8"))
    kinds = palette["canvas"]

    parser = argparse.ArgumentParser(description="建立新的蠟筆手帳風畫布")
    parser.add_argument("kind", choices=sorted(kinds), help="作品類型")
    parser.add_argument("output", type=Path, help="輸出的 SVG 路徑")
    parser.add_argument("--size", help="自訂尺寸，例如 800x600")
    parser.add_argument("--force", action="store_true", help="檔案已存在時覆蓋")
    args = parser.parse_args()

    if args.size:
        w, h = (int(v) for v in args.size.lower().split("x"))
    else:
        w, h = kinds[args.kind]

    if args.output.exists() and not args.force:
        sys.exit(f"{args.output} 已經存在，要覆蓋請加 --force")

    fonts = (ROOT / "templates" / "fonts.css").read_text(encoding="utf-8").strip()
    paper = palette["paper"]

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style><![CDATA[
{fonts}
]]></style>
{load_defs()}

<!-- 紙張底色：一定要套 paper 濾鏡 -->
<rect width="{w}" height="{h}" fill="{paper}" filter="url(#paper)"/>

<!-- 從這裡開始畫：type={args.kind} -->

</svg>
"""
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(svg, encoding="utf-8")
    print(f"已建立 {args.output}（{args.kind}，{w}x{h}）")


if __name__ == "__main__":
    main()
