# 維護筆記：出口一公斤 Export per Kilo
台灣貨在歐盟一公斤賣多少，44 種產品和 8 個國家比：https://binchang2026.github.io/export-per-kilo/

資料來源：歐盟統計局 Eurostat DS-045409（進口金額 ÷ 重量，近 12 個月的中位數）。`python build.py` 產生網站到 `_site/`，每天檢查一次。

Bin Chang

碳費預設值頁（`cbam-default-values.html`）：品項在 `src/dv.json`。加品項要填四國預設值（2026/1740 附件一）和免費額度 `bm`（2025/2620 附件第 5 點 B 欄），路線代號要對得上：(C) 高爐碳鋼、(K) 原生鋁、(L) 再生鋁。白鐵的額度分 (1)、(2)，還沒弄清楚，先不放。網址加 `#07`、`#26`、`#76` 直接打開管件、鋼件、鋁件。

英文產品頁連到 Factory Check 的哪一頁，寫在 `build.py` 的 `MK`；Factory Check 那邊反過來的對應在它的 `KG`、`CM`。鎖、五金、電動工具、膠帶的產業分類對不準，先不接。
