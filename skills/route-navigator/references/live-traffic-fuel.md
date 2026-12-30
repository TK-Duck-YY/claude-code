# 即時路況與沿路加油站（google-maps 工具）

工具名稱：`mcp__google-maps__compute_routes`、`search_along_route`、`search_places`。延遲載入時先用 ToolSearch 一次載入這三個。以下做法於 2026-12-30 用「台北車站→礁溪火車站」實測。

## 1. 即時車程（開車路線每次都查）
呼叫 `compute_routes`：
- `origin`、`destination`：用步驟 3.5 的座標（`latLng`）或完整地址。起點是目前位置時用定位座標。
- `travelMode`: `DRIVE`；`routingPreference`: `ROUTING_PREFERENCE_TRAFFIC_AWARE_OPTIMAL`（不設就不含即時路況）。
- 使用者指定出發時間時加 `departureTime`（例如 `2026-12-31T08:00:00+08:00`），回覆寫「預估」而不是「即時」。
- 使用者要比較路線時才加 `computeAlternativeRoutes: true`。

回傳的 `duration` 是秒、`distanceMeters` 是公尺，換算成分鐘與公里，並寫出查詢時刻。工具不會回傳逐步路線，經過哪些道路要另外查證，不要從車程反推。

## 2. 沿路加油站（開車約 10 公里以上自動查；更短的路線只在使用者問時查）
**不要只搜一次「加油站」**：一次最多約 5 筆，而且集中在起點附近，會漏掉中後段。

1. 把路線分成起點、中段、終點前，每段用沿途地名各搜一次 `search_along_route`，例如 `石碇 加油站`、`坪林 加油站`、`礁溪 頭城 加油站`。
   - 路線用 `retrievalToken`（`compute_routes` 回傳，10 分鐘內有效）或 `routeEndpoints`，二選一。
   - `routingPreference` 同上，`languageCode`: `zh-TW`，`regionCode`: `TW`。
2. 去掉重複與繞路超過 10 分鐘的，挑 3～5 站，涵蓋前、中、後段。
3. 繞路時間 `detourDuration` 在起點附近可能嚴重高估（實測同一站：搜尋結果 15 分鐘，實際加停靠點只多 5 分鐘）。所以對挑出的站，各呼叫一次 `compute_routes`，把該站放進 `intermediateWaypoints`（用 `placeId`），再減掉**同一時間**查的直達時間，以這個差值為準。
4. 依行駛順序列表：站名、地址、多花幾分、多走幾公里、營業時間（沒查到就寫沒查到）。標出最順路的一站。繞路時間不含加油時間。
5. 長隧道、高速公路前特別提醒最後一個方便加油的地方。**只有逐段搜過才能說「這段沒有加油站」**，否則寫「這次搜尋沒找到」。

## 3. 重機
- 工具沒有「避開高速公路」選項，`DRIVE` 的結果可能走國道，重機不能走。汽車路線會走國道時，**不要把這個時間當成重機車程**。
- 改用天候城市重機模式（`heavy`）取得可走的路線與時間，並註明不含塞車。
- 加油站用 `search_places` 搜替代道路沿途的鄉鎮（例如「坪林 加油站」）；沒有算出的繞路時間就不寫。
- 不要用 `TWO_WHEELER`，理由見 heavy-motorcycle.md。

## 4. 工具失敗時
- 不重複嘗試同一個失敗的呼叫。說明失敗原因，例如「API key not valid」是金鑰問題。
- 有內建瀏覽器就開 Google 地圖網頁版查車程（`https://www.google.com/maps/dir/?api=1&origin=…&destination=…&travelmode=driving&hl=zh-TW`，加油站用 `&waypoints=` 加停靠點再相減），並說明資料來自網頁版。
- 都不行就省略時間，請使用者看地圖 App，不要估數字。
- 任何時候都不要在回覆中顯示 API 金鑰。
