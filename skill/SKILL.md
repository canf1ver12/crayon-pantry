---
name: crayon-pantry
description: 用 SVG 畫蠟筆手帳風的食物與日常小物作品（海報、插畫、學習圖卡、手帳貼紙），再轉成 2 倍寬 PNG，使用者要畫這個風格的圖、或提到 crayon-pantry 時使用
---

# crayon-pantry 圖像生產流程

完整風格規格在 `docs/STYLE_GUIDE.md`，畫之前先讀完

## 流程

1. 確認作品類型、主題物件、尺寸、圖上文字；資訊不夠時一次問完，最多 3 題
2. 安裝字型：`bash scripts/install_fonts.sh`，失敗就先告訴使用者，不可以用備用字型交付
3. 建立畫布：`python3 scripts/new_canvas.py <poster|illustration|card|sticker-sheet> <輸出路徑.svg>`
4. 在畫布的「從這裡開始畫」註解後面畫圖，不要改動 `<defs>` 裡的濾鏡參數（只能改 seed）
5. 檢查：`python3 scripts/validate.py <檔案.svg>`，ERROR 一定要修掉，WARN 逐一確認
6. 渲染：`bash scripts/render.sh <檔案.svg>`
7. 自己打開 PNG 看一次，對照 STYLE_GUIDE 最後的人工檢查清單
8. 交付：一句話說明主物件、配色組合和構圖，附上 PNG 和 SVG

## 修改

使用者回饋後只改指出的地方，其他保持不變，改完重新跑第 5 到 8 步
