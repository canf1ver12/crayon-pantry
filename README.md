# crayon-pantry

用 SVG 畫蠟筆手帳風的食物與日常小物，再轉成 PNG 的圖像生產工具，使用固定的濾鏡模板、色盤和驗證腳本，生成一系列的作品

## 功能 (Features)

- 四種作品類型的畫布產生器：海報、插畫、學習圖卡、手帳貼紙（也可自訂）
- 固定濾鏡模板：紙紋、蠟筆色塊、標題顆粒、抖線、網點光暈
- 風格驗證器：自動檢查濾鏡參數、色盤、漸層、底色、備用字型等規則
- 自動將 SVG 渲染成 2 倍寬的 PNG
- 可以搭配 Claude 使用的 Skill 說明檔

## 範例 (Examples)

<table>
  <tr>
    <td align="center" width="50%">
      <img src="examples/jiyinglou-poster/jiyinglou-poster.png" alt="Saturday English Talks 海報"><br>
      海報：集英樓每週六英文口說聚會
    </td>
    <td align="center" width="50%">
      <img src="examples/kitchen-calendar/kitchen-calendar.png" alt="2027 kitchen calendar 年曆"><br>
      海報：2027 廚房年曆
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="examples/breakfast-stickers/breakfast-stickers.png" alt="Good Morning 早餐貼紙"><br>
      手帳貼紙：Good Morning 早餐
    </td>
    <td align="center" width="50%">
      <img src="examples/fruit-postcard/fruit-postcard-front.png" alt="Season's Greetings 明信片正面"><br>
      明信片正面：Season's Greetings
      <br><br>
      <img src="examples/fruit-postcard/fruit-postcard-back.png" alt="水果明信片背面"><br>
      明信片背面
    </td>
  </tr>
  <tr>
    <td align="center" colspan="2">
      <img src="examples/German_card/German_card_01_Tomate.png" alt="德文單字卡 die Tomate" width="32%">
      <img src="examples/German_card/German_card_02_Zitrone.png" alt="德文單字卡 die Zitrone" width="32%">
      <img src="examples/German_card/German_card_03_Topf.png" alt="德文單字卡 der Topf" width="32%"><br>
      學習圖卡：德文單字卡（Tomate、Zitrone、Topf）
    </td>
  </tr>
</table>

更多說明請看 [examples/README.md](examples/README.md)

## 使用技術 (Tech Stack)

- SVG 濾鏡（feTurbulence、feDisplacementMap、feComposite）
- Python 3.11（只需使用標準函式庫）
- Bash
- librsvg（`rsvg-convert`）
- fontconfig
- GitHub Actions

## 安裝與執行 (Getting Started)

### 環境需求

- Python 3.11 以上
- `rsvg-convert`：macOS 用 `brew install librsvg`，Ubuntu 用 `sudo apt install librsvg2-bin`
- `fc-cache`（fontconfig）
- `curl`

### 安裝步驟

```bash
git clone https://github.com/canf1ver12/crayon-pantry.git
cd crayon-pantry
bash scripts/install_fonts.sh
```

`install_fonts.sh` 會從 [google/fonts](https://github.com/google/fonts) 下載字型到 `~/.fonts/crayon-pantry`，任何一套下載失敗都會直接停止，避免使用備用字型渲染出不同風格的圖，要換安裝位置可以設定 `FONT_DIR`

## 使用方式 (Usage)

### 1. 建立畫布

```bash
python3 scripts/new_canvas.py poster examples/tomato-poster/tomato-poster.svg
```

作品類型可以選 `poster`、`illustration`、`card`、`sticker-sheet`，要自訂尺寸加 `--size 800x600`

產生的 SVG 已經包含正確尺寸、紙紋底色、固定濾鏡和字型樣式，直接在「從這裡開始畫」的註解後面畫就好

### 2. 檢查風格

```bash
python3 scripts/validate.py examples/
```

輸出範例：

```text
[FAIL] examples/tomato-poster/tomato-poster.svg
    ERROR  濾鏡 #crayon 的參數和 templates/defs.svg 不一致（只允許改 seed）
    WARN   大標題（class=title）沒有套 grainText 濾鏡
```

有 ERROR 時程式會回傳 1，WARN 只是提醒，需要人工確認

### 3. 渲染 PNG

```bash
bash scripts/render.sh examples/tomato-poster/tomato-poster.svg
```

會在 SVG 旁邊輸出同名 PNG，寬度是畫布的 2 倍（800×1000 會輸出 1600×2000）

### 文字樣式

畫布已經載入字型樣式，用 class 套用即可

| class | 用途 | 字型 |
|---|---|---|
| `title` | 大標題 | Yellowtail |
| `label` | 小標籤字 | Gochi Hand |
| `type` | 日期、編號、打字機段落 | Special Elite |
| `script` | 草寫英文小字 | Homemade Apple |
| `ticket` | 票根 | Playfair Display |
| `zh` | 中文 | Noto Serif TC |

完整的畫法、配色和構圖規則請看 [docs/STYLE_GUIDE.md](docs/STYLE_GUIDE.md)

## 專案結構 (Project Structure)

```text
.
├── palette.json           # 色盤、配色組合、各類型畫布尺寸
├── templates/
│   ├── defs.svg           # 固定濾鏡模板（唯一來源）
│   └── fonts.css          # 字型樣式
├── scripts/
│   ├── new_canvas.py      # 建立新畫布
│   ├── install_fonts.sh   # 下載並安裝字型
│   ├── validate.py        # 風格驗證器
│   └── render.sh          # SVG 轉 2 倍寬 PNG
├── docs/
│   └── STYLE_GUIDE.md     # 完整風格規格
├── skill/
│   └── SKILL.md           # 給 Claude 使用的流程說明
├── examples/              # 範例作品（SVG 與 PNG）
└── .github/workflows/
    └── validate.yml       # CI：驗證與渲染
```

## 測試 (Testing)

```bash
python3 scripts/validate.py examples/
```

每次 push 到 `main` 或開 PR 時，GitHub Actions 會自動安裝字型、驗證所有範例 SVG，並把渲染好的 PNG 上傳成 artifact

## 授權 (License)

程式碼與模板採用 [MIT License](LICENSE)

字型不包含在 repo 裡，由安裝腳本從 google/fonts 下載，各自依原授權使用

- SIL Open Font License 1.1：Gochi Hand、Playfair Display、Noto Serif TC
- Apache License 2.0：Yellowtail、Special Elite、Homemade Apple
