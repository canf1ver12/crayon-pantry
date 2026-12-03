#!/usr/bin/env python3
"""檢查 SVG 有沒有遵守 crayon-pantry 的風格規格

錯誤（ERROR）會讓程式回傳 1，適合放進 CI；警告（WARN）只提醒，需要人工確認

檢查項目：
  - 固定濾鏡 paper / crayon / grainText / wobble 都存在，參數和模板一致（只允許 seed 不同）
  - 只用 palette.json 裡的顏色（漸層 stop 和 mask 裡的黑白例外）
  - 沒有 linearGradient，radialGradient 只能當 mask 用
  - 有暖白底色並套用 paper 濾鏡
  - 每個 font-family 都有備用字型
  - [WARN] 用到墨黑描邊（只能用在票根）
  - [WARN] 套 crayon 的完美 circle / ellipse / rect
  - [WARN] 大標題沒有套 grainText
  - [WARN] 畫布尺寸不是標準尺寸

用法：
    python3 scripts/validate.py examples/
    python3 scripts/validate.py a.svg b.svg
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG_NS = "http://www.w3.org/2000/svg"
REQUIRED_FILTERS = ["paper", "crayon", "grainText", "wobble"]
COLOR_ATTRS = ["fill", "stroke", "stop-color", "flood-color", "lighting-color", "color"]
HEX_RE = re.compile(r"#(?:[0-9a-fA-F]{3}){1,2}\b")
NAMED_OK = {"none", "currentcolor", "transparent", "inherit"}


def local(tag: str) -> str:
    return tag.split("}", 1)[-1]


def norm_hex(value: str) -> str:
    value = value.upper()
    if len(value) == 4:
        value = "#" + "".join(c * 2 for c in value[1:])
    return value


def parse_style(style: str) -> dict:
    out = {}
    for part in style.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def filter_signature(el: ET.Element) -> list:
    """把濾鏡轉成可以比對的結構，忽略 seed 和 xml 空白"""
    sig = []
    for child in el.iter():
        attrs = {k: " ".join(v.split()) for k, v in child.attrib.items() if k != "seed"}
        sig.append((local(child.tag), tuple(sorted(attrs.items()))))
    return sig


def load_reference() -> tuple[dict, set, dict]:
    palette = json.loads((ROOT / "palette.json").read_text(encoding="utf-8"))
    allowed = {norm_hex(palette["paper"]), norm_hex(palette["ink"])}
    for c in palette["colors"]:
        allowed.add(norm_hex(c["base"]))
        allowed.add(norm_hex(c["dark"]))
    tpl = ET.parse(ROOT / "templates" / "defs.svg").getroot()
    ref = {}
    for f in tpl.iter(f"{{{SVG_NS}}}filter"):
        ref[f.get("id")] = filter_signature(f)
    return palette, allowed, ref


class Report:
    def __init__(self, path: Path):
        self.path = path
        self.errors: list[str] = []
        self.warns: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        if msg not in self.warns:
            self.warns.append(msg)


def check(path: Path, palette: dict, allowed: set, ref: dict) -> Report:
    r = Report(path)
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        r.error(f"XML 解析失敗：{exc}")
        return r

    parent = {c: p for p in root.iter() for c in p}

    def ancestors(el):
        while el in parent:
            el = parent[el]
            yield el

    def inside(el, tags) -> bool:
        return any(local(a.tag) in tags for a in ancestors(el))

    def has_filter(el, fid) -> bool:
        target = f"url(#{fid})"
        return el.get("filter") == target or any(a.get("filter") == target for a in ancestors(el))

    # 1. 濾鏡
    filters = {f.get("id"): f for f in root.iter(f"{{{SVG_NS}}}filter")}
    for fid in REQUIRED_FILTERS:
        if fid not in filters:
            r.error(f"缺少固定濾鏡 #{fid}")
        elif filter_signature(filters[fid]) != ref[fid]:
            r.error(f"濾鏡 #{fid} 的參數和 templates/defs.svg 不一致（只允許改 seed）")

    # 2. 顏色
    paper_hex = norm_hex(palette["paper"])
    ink_hex = norm_hex(palette["ink"])
    for el in root.iter():
        tag = local(el.tag)
        values = {a: el.get(a) for a in COLOR_ATTRS if el.get(a)}
        values.update({k: v for k, v in parse_style(el.get("style", "")).items() if k in COLOR_ATTRS})
        bw_ok = tag == "stop" or inside(el, {"mask"}) or tag == "mask"
        for attr, val in values.items():
            v = val.strip()
            if v.lower() in NAMED_OK or v.startswith("url("):
                continue
            if HEX_RE.fullmatch(v):
                h = norm_hex(v)
                if h in allowed:
                    if attr == "stroke" and h == ink_hex and not inside(el, {"pattern"}):
                        r.warn(f"用到墨黑描邊 {ink_hex}，請確認只用在票根（<{tag}>）")
                    continue
                if bw_ok and h in {"#FFFFFF", "#000000"}:
                    continue
                r.error(f"色盤外的顏色 {v}（<{tag} {attr}>）")
            elif bw_ok and v.lower() in {"white", "black"}:
                continue
            else:
                r.error(f"請用色盤色碼，不要用 {v}（<{tag} {attr}>）")

    # 3. 漸層
    if list(root.iter(f"{{{SVG_NS}}}linearGradient")):
        r.error("不可以使用 linearGradient")
    radial_ids = {g.get("id") for g in root.iter(f"{{{SVG_NS}}}radialGradient")}
    for el in root.iter():
        for attr in ("fill", "stroke"):
            m = re.fullmatch(r"url\(#([^)]+)\)", el.get(attr, ""))
            if m and m.group(1) in radial_ids and not inside(el, {"mask"}):
                r.error(f"radialGradient #{m.group(1)} 只能用在 mask 做網點淡出，不能直接填色")

    # 4. 紙張底色
    bg_ok = any(
        norm_hex(rect.get("fill", "#000")) == paper_hex and rect.get("filter") == "url(#paper)"
        for rect in root.iter(f"{{{SVG_NS}}}rect")
        if HEX_RE.fullmatch(rect.get("fill", ""))
    )
    if not bg_ok:
        r.error(f"缺少套用 paper 濾鏡的 {paper_hex} 底色 rect")

    # 5. 字型備用
    css = "".join(s.text or "" for s in root.iter(f"{{{SVG_NS}}}style"))
    fams = re.findall(r"font-family\s*:\s*([^;}]+)", css)
    for el in root.iter():
        if el.get("font-family"):
            fams.append(el.get("font-family"))
        st = parse_style(el.get("style", ""))
        if "font-family" in st:
            fams.append(st["font-family"])
    for fam in fams:
        if "," not in fam:
            r.error(f"font-family 沒有備用字型：{fam.strip()}")

    # 6. 警告類
    for el in root.iter():
        tag = local(el.tag)
        if tag in {"circle", "ellipse", "rect"} and has_filter(el, "crayon") and not inside(el, {"clipPath", "mask", "pattern"}):
            r.warn(f"套 crayon 的 <{tag}> 是完美幾何形狀，建議改成手畫感的 path")
        if tag == "text" and "title" in (el.get("class") or "").split() and not has_filter(el, "grainText"):
            r.warn("大標題（class=title）沒有套 grainText 濾鏡")

    try:
        size = [int(float(root.get("width"))), int(float(root.get("height")))]
        if size not in palette["canvas"].values():
            r.warn(f"畫布尺寸 {size[0]}x{size[1]} 不是標準尺寸，請確認是刻意指定的")
    except (TypeError, ValueError):
        r.error("<svg> 缺少數字的 width / height")

    return r


def collect(args: list[str]) -> list[Path]:
    files = []
    for a in args:
        p = Path(a)
        files.extend(sorted(p.rglob("*.svg")) if p.is_dir() else [p])
    return files


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    palette, allowed, ref = load_reference()
    files = collect(sys.argv[1:])
    if not files:
        print("沒有找到任何 SVG")
        return 0
    failed = 0
    for f in files:
        r = check(f, palette, allowed, ref)
        status = "FAIL" if r.errors else "OK  "
        print(f"[{status}] {f}")
        for e in r.errors:
            print(f"    ERROR  {e}")
        for w in r.warns:
            print(f"    WARN   {w}")
        failed += bool(r.errors)
    print(f"\n共 {len(files)} 個檔案，{failed} 個未通過")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
