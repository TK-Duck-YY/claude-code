# MEMORY — 決策紀錄

## 2026-11-13 建立 skill 倉庫

**決定**：採用 B 方案——以 GitHub 私人 repo `TK-Duck-YY/claude-code` 作為自建 Cowork skill 的版本控管倉庫。

**原因**：自建 skill 數量增加，缺乏版本紀錄；放上 GitHub 可追蹤每次修改、可退回舊版、可跨電腦同步。

**放棄的選項**：
- A 方案（只在 GitHub 找開源工具推薦）：不會累積成自己的資產。
- C 方案（找開源專案 → fork → 改造成 skill）：目前沒有要找的具體程式；日後需要時再用「GitHub 找：〈需求〉」啟動。
- 另建新 repo（如 `cowork-skills`）：需另行手動建立；現有空 repo 可直接使用，名稱日後可改。

**收錄範圍**：
- 收錄：13 個自建 skill（skills/）、1 個開源 skill prompt-master（forks/）。
- 不收：19 個 Anthropic 內建 skill（docx、xlsx、pptx、pdf、skill-creator、canvas-design 等），因官方會自動更新，自存副本會過期。

**隱私處理**：個人姓名與公司資料夾路徑已遮蔽；repo 維持私人。

## 2026-11-16 同步 mac-health-check 新版與 app-update-check 工具

**決定**：以 base64 同步包（SHA-256 驗證通過）更新 `skills/mac-health-check/SKILL.md`，並新增 `tools/app-update-check/`（check_updates.py、app_inventory.py、MEMORY.md）。

**原因**：mac-health-check 新增 Path C（已刪除 App 的殘留檔案與權限清理），需要 app_inventory.py 產出的 App 清冊與累積移除紀錄才能自動找出已移除的 App；工具與 skill 一起納入版本控管。

**放棄的選項**：
- 只更新 SKILL.md、不收工具程式：Path C 依賴的清冊程式會沒有版本紀錄。
- 工具放在 skills/ 底下：它是獨立排程程式、不是 skill，故另開 tools/ 目錄。

## 2026-11-16 移除 Desktop Commander，mac-health-check 改寫

**決定**：移除 Claude 的 Desktop Commander 外掛；`skills/mac-health-check/SKILL.md` 刪除 Path A（Desktop Commander 深度掃描）與「先判斷有沒有連上」的步驟，改成固定流程（CPU／記憶體 → 硬碟 → 電池與維護 → 評分），只用 computer-use 背景工具與 device_bash；需要 macOS 指令的數據改為列出指令請使用者在 Terminal 執行後貼回。

**原因**：
- Desktop Commander 靠 `npx`（Node.js）啟動，本機沒裝 Node.js，至少從 2026-11-05 起每次都啟動失敗。
- 健檢與清殘留在沒有它的情況下已能完成；真的需要在 Mac 上跑終端機指令時，已有 Claude Code。
- 外掛標示「無需詢問即可執行程式碼」，留著不用不符合「越精實越好」的目標；它附帶的 skill 也會跟 mac-health-check 搶觸發詞。

**放棄的選項**：
- 安裝官方 Node.js（nodejs.org）保留外掛：多一套執行環境，換到的只有在對話裡直接跑 Mac 指令。
- 用 Homebrew 安裝 Node.js：要先多裝一套 Homebrew。
- 只關閉外掛開關、不移除：效果相同，但使用者選擇直接移除。

**同時修正**：
- Path C 的安裝檢查改以系統查詢為主（`computer_list_apps` 用廠商關鍵字查、`computer_resolve_access` 看 `didYouMean`），App 清冊降為線索：清冊只掃應用程式資料夾往下一層，會漏掉裝得更深的 App 與裝在 `~/Library` 的元件。
- 保護區刪除改用實測可行的背景方法（Go → Library、展開三角形、核對路徑列、File → Move to Trash），全螢幕控制降為備案。

## 2026-11-18 倉庫改為公開，開放多 AI 共同維護（修改者：Claude）

**決定**：倉庫改為公開（由擁有者在 GitHub 設定頁操作）；新增 `AGENTS.md` 作為所有 AI 協作者的共同規則，新增 MIT `LICENSE`。

**原因**：讓 Gemini、Grok Bot 等其他 AI 工具能讀取並與 Claude 共同維護 skill；內容為工作流程助手，擁有者評估不涉機密。多個 AI 同時修改需要統一規則（繁中、結構、分支加 PR、紀錄格式、隱私禁區），避免互相覆蓋。

**放棄的選項**：
- 維持私人、各 AI 用唯讀權杖存取：Gemini 環境無法使用私人 repo 權限。
- 打包 zip 手動上傳給各 AI：無法共同維護。
- 公開但不加 LICENSE：法律上他人無權使用內容。

## 2026-11-18 開放擁有者同意後由 AI 代為合併（修改者：Grok Bot）

**決定**：預設仍由擁有者決定是否合併。擁有者在對話中針對特定 PR 明確同意合併（例如「合併 PR #3」）後，AI 可代為合併該 PR；同意只適用於被點名的那個 PR，不延伸到其他 PR 或之後的新提交。合併前 AI 必須確認 PR 可合併（無衝突）、檢查（如有）皆通過、且自同意後沒有新增提交；任一不符就停止並回報擁有者。未經明確同意，AI 不得自行合併任何 PR，也不得推送到 `main`。

**原因**：擁有者希望審閱後能直接請 AI 代為合併，不必自己到 GitHub 操作；同意以逐個 PR 為單位，保留擁有者對每次合併的決定權。

**放棄的選項**：
- 維持原規則、每次由擁有者手動合併（操作較繁瑣）。
- 開放低風險修改（錯字、README 目錄）免同意自動合併（尚待擁有者決定，暫不納入）。

## 2026-12-03 mac-health-check 補上硬碟空間實測結論（修改者：Claude）

**決定**：Claude 的 vm_bundles 不再建議手動刪除，只在超過 15 GB 時提醒；Spotlight `DocumentProcessing` 膨脹改為固定處理流程（使用者丟垃圾桶並清空）；新增 Chrome 裝置端 AI 模型（約 4.3 GB）為可釋放項目；註明 Finder 顯示的 OneDrive 大小是假象；`resolve_access` 改用 bundle ID，選單路徑改為中文介面。

**原因**：vm_bundles 刪除後隔天就自動重新下載回約 11 GB；Spotlight 暫存已第三次膨脹，清除後 8.79 → 2.29 GB；關閉 Chrome 裝置端 AI 後 Chrome 資料夾 6.89 → 2.62 GB，且不影響雲端的「問問 Gemini」；用英文 App 名稱申請存取會失敗。

**放棄的選項**：
- 定期刪除 vm_bundles：刪了會立刻重新下載，徒增流量。
- 直接刪除 Chrome 的 OptGuideOnDeviceModel 資料夾：會重新下載，必須從 Chrome 設定關閉。

## 2026-12-13 收錄寫作風格檔 my-writing-style（修改者：Claude）

**決定**：新增 `skills/my-writing-style/SKILL.md`，內容與擁有者在 claude.ai 儲存的版本完全相同；之後風格檔每次改版，都同步開 PR 更新到本倉庫。

**原因**：擁有者確認風格檔也要納入版本控管，即使倉庫是公開的。檔案只描述寫作習慣（稱呼、長度、語氣、用詞），不含姓名、公司、聯絡方式或信件原文。

**放棄的選項**：
- 因倉庫公開而不收錄：擁有者決定要放上來。
- 改寫內容或把 description 改成中文觸發詞：風格檔由 claude.ai 的寫作風格功能產生與更新，手動改寫會讓兩邊版本不一致。

## 2026-12-17 新增 autocad-dwg-edit（修改者：Claude）

**決定**：新增 `skills/autocad-dwg-edit/`，在 Mac 上用 AutoCAD 內附的命令列引擎（AcCoreConsole）執行 AutoLISP，直接修改 DWG 副本；DXF 只用來讀取與比對。附一支共用腳本 `scripts/dwg.py`（匯出、檢視、修改、比對、出圖）。

**原因**：
- 直接改 DWG 可維持原檔格式，避免 DXF 來回轉檔時動態圖塊或外部參照跑掉。
- 圖面會用於施工或採購，需要能證明「只有該改的地方變了」，所以固定用新檔重新匯出後逐一比對。

**放棄的選項**：
- 用 ezdxf 改 DXF 再轉回 DWG：多兩次轉檔，風險較高。
- 操作使用者開著的 AutoCAD 視窗：會干擾使用者，也難以重複執行。
- 用 `(load)` 載入 LISP：需要把 `SECURELOAD` 設為 0，會放寬使用者的 AutoCAD 安全設定，改成把 LISP 直接寫進指令檔。

## 2026-12-17 mac-health-check 新增例行的預覽程式暫存清理（修改者：Claude）

**決定**：每次完整健檢都清空「預覽程式」容器裡的 `Autosave Information` 與 `tmp`，不再逐次詢問。只刪資料夾內容、只移到垃圾桶；動手前確認預覽程式沒在執行，並在回報中列出未儲存文件的檔名。

**原因**：這兩處累積到約 2.4 GB（130 項 1.83 GB＋2,418 項 608 MB，最舊的到 2020 年），擁有者指定列為例行清理。

**放棄的選項**：
- 永久刪除：暫存裡混有未儲存的文件（首次清理時有 5 個），移到垃圾桶才救得回來。
- 每次先詢問再清：擁有者已長期同意。

## 2026-12-17 mac-health-check 不再重查已確認乾淨的移除 App（修改者：Claude）

**決定**：確認某個移除的 App 沒有殘留後，在「App更新檢查」資料夾的 `residue_cleared.jsonl` 記一行，之後健檢不再掃描、也不再回報。比對用 `key`（bundle_id，沒有就用名稱）＋ `removed_date`，重新安裝後又移除會再查一次。有位置讀不到或殘留未處理完就不記錄。

**原因**：`inventory_changes.jsonl` 只增不刪，原規則每次都把移除過的 App 重查、重報一次，清單會越來越長。

**放棄的選項**：
- 從 `inventory_changes.jsonl` 刪除舊紀錄：會失去移除歷史，而且該檔由程式管理。
- 只照 App 名稱記錄：重新安裝後又移除時會漏查。

## 2026-12-19 route-navigator 整合「天候城市」沿途天氣（修改者：Claude）
**決定**：台灣開車、重機路線每次附天候城市連結（熱門路線附 /r/ 專頁）；使用者明確要求時才用內建瀏覽器代查沿途降雨與最乾出發時段。
**原因**：該網站沒有 API，也不能用網址帶入自訂起訖點；只附連結不算整合，每次都代查又太慢，而且 iPhone 上桌面 app 不一定開著。
**放棄的選項**：只附連結（整合度太低）；改用內建天氣工具逐點自查（不確定有沒有逐小時預報，精細度不如天候城市）。

## 2026-12-21 新增 mac-local/：只能在 Mac 本機 Claude Code 執行的 skill（修改者：Claude）
**決定**：需要在 Mac 上直接執行指令的 skill 改放 `mac-local/`，只同步到 Mac 本機 Claude Code，不上傳到帳號；帳號端改放由 `tools/skill-checks/make_stub.py` 產生的轉介版（觸發詞相同，只提示改到 Claude Code 執行）。新增 `tools/skill-checks/check.py` 與 GitHub Actions，每個 PR 自動檢查：資料夾名稱與 `name` 相同、`mac-local/` 以外沒有 Mac 專用指令、沒有寫死的機密。第一個搬入的是 autocad-dwg-edit；mac-health-check 內容要一併改寫，另開 PR 處理，暫列為警告。
**原因**：Chat／Cowork 的 device_bash 與 computer-use 跑不了 Mac 指令，以前要嘛失敗、要嘛請使用者自己貼指令；多個 AI 共同維護，只靠文字規則容易漏，需要自動檢查擋下。資料夾就是唯一依據，不另外維護清單；轉介版每次重新產生，不會跟完整版不一致。
**放棄的選項**：只在 skill 開頭加環境檢查（是軟性指示，不保證擋住）；只分開存放、不留轉介版（在 Chat 說錯地方時沒有任何提示）；手寫轉介版（要維護兩份，容易不一致）；在 frontmatter 加自訂欄位標記（不確定 claude.ai 上傳時是否接受）；只靠 `CLAUDECODE` 環境變數判斷（網頁版 Claude Code 跑在雲端，必須加上 `uname` 為 Darwin）。

## 2026-12-30 route-navigator 自動查即時路況與沿路加油站，天候城市改用自訂起訖點連結（修改者：Claude）
**決定**：開車路線每次用 google-maps 工具查即時車程，約 10 公里以上再查沿路加油站與繞路時間；天候城市優先附帶入起訖點的 `#q=` 連結，經過山路時附山路公告頁。細節移到 `references/live-traffic-fuel.md` 與 `references/tianhou.md`。
**原因**：
- 原規則寫「拿不到即時路況」，使用者不指定工具就不會查。
- 沿路搜尋一次約只回 5 筆且集中在起點，起點附近的繞路時間也會高估，所以要分段搜尋，再用停靠點車程相減核算。
- 更正 2026-12-19 的紀錄：天候城市其實可以用網址帶入自訂起訖點（實測開車、重機可用）。格式沒有官方文件，失效時退回固定路線或首頁。
**放棄的選項**：直接呼叫天候城市 `/api/`（robots.txt 禁止）；把山路公告內容寫進 skill（每天會變）；重機直接用汽車車程（可能走國道，違規）。

## 2026-12-31 skill 有更新就直接上傳，並收錄 session-wrapup（修改者：Claude）
**決定**：擁有者的 skill 只要有更新，AI 就直接開 PR 上傳到本倉庫，不必先詢問；session-wrapup 依此改寫並首次收錄。合併仍需擁有者點名該 PR 同意，精簡 md 仍須先確認。
**原因**：擁有者明說這是原則。倉庫由多個 AI 共用，漏傳會讓其他 AI 用到舊版，每次詢問只是多餘的打擾。
**放棄的選項**：上傳前逐次詢問（原本的做法）；連合併也自動執行（違反 AGENTS.md，也少了擁有者把關）；精簡 md 也免確認（刪除的內容沒有歸檔，救不回來）。

## 2026-12-30 mac-health-check 納入 mo clean 預覽（修改者：Claude）
**決定**：完整健檢時先查使用者上次 `mo clean` 的時間與清掉的量，再跑 `mo clean --dry-run` 預覽並逐條核對；由使用者自己執行。距離上次清理超過 7 天、可用空間低於 20%，或預覽達 500 MB 以上才建議執行。
**原因**：`mo clean` 是永久刪除，而且預設會清空垃圾桶，會跳過「先看過再清空」的步驟；AI 端的預覽沒有 sudo、讀不到垃圾桶、也會跳過正在執行的 App，數字一定比使用者手動執行少，只能當下限。
**放棄的選項**：由 AI 代為執行（永久刪除又含 sudo）；只憑預覽大小判斷值不值得跑（實測預覽 61.4 MB，但使用者幾分鐘前才清掉 719.3 MB，判斷會出錯）；手寫 mo 的保護名單檔（會取代選用的預設保護項目，要從選單存）。

## 2026-12-31 mac-health-check 的 mo clean 改為確認後由 AI 啟動（修改者：Claude）
**決定**：健檢時仍先預覽並回報，擁有者在當次對話明確同意後，由 AI 在終端機分頁啟動 `mo clean`；系統快取步驟的選擇與密碼／Touch ID 由擁有者自己操作。每次都要重新確認。`mo optimize` 不變，仍由擁有者自己執行。（取代 2026-12-30「由使用者自己執行」的做法）
**原因**：擁有者當初要求「排進健檢程序」，指的就是由健檢啟動清理，不是只給預覽。保留一次確認，是因為 `mo clean` 永久刪除、預設清空垃圾桶，而 AI 讀不到垃圾桶內容。
**放棄的選項**：只預覽、完全由擁有者自己執行；不經確認就自動執行；用背景指令直接跑（擁有者看不到過程，也無法選擇要不要清系統快取）。
