# 天候城市（沿途天氣）

網址：https://tianhou.zengzhisui.com/ 。以下資料於 2026-12-30 從網站整理。

## 網站是什麼
- 個人經營的免費民間工具，不是氣象署或政府網站；不用註冊、沒有付費版。
- 依交通方式規劃路線，估算經過每個鄉鎮的時刻，對照當時當地的逐小時預報：降雨機率、雨量、氣溫、風、能見度。
- 會比較不同出發時間，標出淋雨最少的時段；也會列出沿途封閉、管制與施工。
- 資料來源：預報為 Open-Meteo，未來 1 小時對照中央氣象署雷達雨量，路況來自公路局與警察廣播電臺。
- 限制：小範圍陣雨不易抓準，建議出發前 1 小時內再查一次；降雨機率 30%～49% 標「有機會下雨」。颱風、豪雨、山區以中央氣象署與現場管制為準。**網站的行車時間不含塞車**，開車車程以 google-maps 工具為準。

## 自訂起訖點連結（優先使用）
網址可以直接帶入起訖點，打開就會用「現在出發」查詢：

`https://tianhou.zengzhisui.com/#q=<編碼>`

編碼內容是 JSON `{"m":"<方式>","p":[["<起點名>",緯度,經度],["<終點名>",緯度,經度]]}`，轉成 UTF-8 後做 base64url（`+`→`-`、`/`→`_`、去掉結尾 `=`）。

| 方式 | 代碼 |
|---|---|
| 開車 | `car` |
| 機車 | `scooter` |
| 重機 | `heavy` |
| 自行車 | `bike` |
| 步行 | `foot` |

**一定要用程式產生，不要自己心算編碼：**

```bash
python3 -c 'import sys,json,base64
m,a,la,lo,b,lb,mb=sys.argv[1:]
j=json.dumps({"m":m,"p":[[a,float(la),float(lo)],[b,float(lb),float(mb)]]},ensure_ascii=False,separators=(",",":"))
print("https://tianhou.zengzhisui.com/#q="+base64.urlsafe_b64encode(j.encode()).decode().rstrip("="))' car 台北車站 25.0476 121.5171 礁溪鄉 24.8235 121.7715
```

- 座標用步驟 3.5 查到的那一組。起點是目前位置時，名稱寫「目前位置」，座標取小數 3 位即可（約 100 公尺），避免在連結裡留下精確位置。
- 這個格式是從網站自己的連結觀察到的，沒有官方文件，網站改版可能失效。失效時改用下面的固定路線或首頁。
- 網址只確認能帶起訖點與方式；**出發時間要在頁面上改**（「早／晚 15 分」或點長條圖）。

沒有執行程式的工具時：起訖點符合下表就用固定路線連結，否則附首頁，並提示可在 LINE 加 @447ucmro 傳「起點~終點」（例如「宜蘭~羅東」）。

## 固定路線代號
網址 `https://tianhou.zengzhisui.com/r/<代號>`。這些頁面是路線介紹、長年降雨日數與季節提醒，**不是當天預報**，要再點「看現在出發的路上天氣」。只用下列代號，不要自己拼；清單頁為 https://tianhou.zengzhisui.com/r/ 。

- 台北車站出發：`taipei-yilan` 宜蘭市、`taipei-luodong` 羅東、`taipei-jiaoxi` 礁溪、`taipei-toucheng` 頭城、`taipei-nanao` 南澳、`taipei-hualien` 花蓮市、`taipei-pinglin` 坪林、`taipei-ruifang` 瑞芳、`taipei-keelung` 基隆、`taipei-fulong` 福隆、`taipei-tamsui` 淡水、`taipei-wulai` 烏來、`taipei-yangmingshan` 陽明山、`taipei-hsinchu` 新竹市、`taipei-taichung` 台中、`taipei-kaohsiung` 高雄、`taipei-kenting` 墾丁
- 往台北車站：`yilan-taipei`、`luodong-taipei`、`jiaoxi-taipei`、`taoyuanairport-taipei` 桃園機場
- 機車版：`taipei-yilan-scooter`、`yilan-taipei-scooter`
- 宜蘭：`yilan-luodong`、`yilan-datong` 大同、`yilan-dongshan` 冬山、`yilan-zhuangwei` 壯圍、`yilan-yuanshan` 員山、`yilan-hualien`、`yilan-taitung`、`luodong-sanxing` 三星、`luodong-wujie` 五結、`luodong-suao` 蘇澳、`toucheng-jiaoxi`、`suao-hualien`、`taoyuanairport-yilan`
- 花東：`hualien-yilan`、`hualien-taitung`、`hualien-taroko` 太魯閣、`hualien-ruisui` 瑞穗、`taitung-chishang` 池上、`taitung-kenting`
- 中南部：`taichung-puli` 埔里、`taichung-renai` 仁愛、`taichung-sunmoonlake` 日月潭、`hsrtaichung-sunmoonlake` 高鐵台中→日月潭、`taichung-kaohsiung`、`chiayi-alishan` 阿里山、`tainan-kaohsiung`、`tainan-kenting`、`kaohsiung-kenting`、`zuoying-kenting` 高鐵左營→墾丁、`hsinchu-jianshi` 新竹市→尖石

## 山路今日公告
https://tianhou.zengzhisui.com/road 整理北橫、中橫、南橫、合歡山／武嶺、新中橫、阿里山公路、中橫宜蘭支線、北宜公路、蘇花公路的官方封閉與管制公告，頁面有更新時間。

路線經過這些山路時一律附上這個連結；有內建瀏覽器就讀當天內容，摘出會影響這趟的封閉路段與放行時段，寫明更新時間。公告每天會變，**不要把看過的公告內容寫進這個檔案**。

## 代查天氣（使用者明確要求時）
觸發：「查沿途天氣」「路上會不會下雨」「幾點出發比較好」「最乾的時段」。
1. 用內建瀏覽器（`mcp__Claude_Browser__*`，或遠端時的 `mcp__remote-devices__Claude_Browser__*`）開自訂起訖點連結，等約 10 秒。
2. 用 JavaScript 讀 `document.body.innerText`，確認起點、終點、方式與出發時間都正確。
3. 摘出：會下雨的路段（道路＋時刻＋雨量）、抵達時天氣、氣溫範圍、淋雨最少的出發時段、沿途管制公告。
4. 使用者指定其他出發時間時，在頁面上調整後再讀；調不到就說明目前看到的是哪個時間。
5. 瀏覽器不能用或頁面改版時不要硬試，附連結並說明原因。不要直接呼叫網站的 `/api/`（robots.txt 禁止自動程式存取）。
6. 寫明「<查詢時間> 查的預報，出發前再看一次」。頁面上的廣告與推薦影片不要放進回覆。
