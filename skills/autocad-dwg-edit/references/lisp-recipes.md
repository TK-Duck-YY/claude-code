# AutoLISP 寫法

寫成 `.lsp` 檔交給 `dwg.py edit`。檔案裡只放修改動作，存檔與離開由腳本處理。

## 共通規則

- 檔案只用 ASCII。中文字串寫成 `"\\U+XXXX"`，例如「養」是 `"\\U+990A"`，寫進圖面後會正常顯示。可用這行產生：
  `python3 -c 'print("".join(f"\\\\U+{ord(c):04X}" if ord(c)>127 else c for c in "蒸氣養生"))'`
- Mac 版沒有 ActiveX，`vla-`、`vlax-` 開頭的函式不能用。改用 `entget`、`entmod`、`entmakex`。
- 用 handle 指定物件最準：`(handent "247B9")`。handle 從 `inspect` 取得。
- 結尾印出 `RESULT` 和實際處理的數量，`edit` 會把這行顯示出來，用來和預期數量核對。

```lisp
(defun setv (c v d)            ; set or add one DXF group
  (if (assoc c d) (subst (cons c v) (assoc c d) d) (append d (list (cons c v)))))
(defun strip (d)               ; drop codes that must not be copied
  (vl-remove-if '(lambda (p) (member (car p) '(-1 5 102 330 360))) d))
```

## 移動、縮放圖塊

```lisp
(setq d (entget (handent "247B9")) p (cdr (assoc 10 d)))
(setq d (setv 42 0.8 d))                                    ; 41=X 42=Y 43=Z scale
(setq d (setv 10 (list (car p) (- (cadr p) 500.0) (caddr p)) d))
(entmod d)
```

插入點不一定在框的左下角。圖塊有旋轉或鏡射（比例為負）時，先看 `inspect` 的「範圍」再推算插入點往哪個方向長。

## 複製圖塊

```lisp
(entmakex (setv 10 (list x y 0.0) (strip (entget (handent "247B9")))))
```

只適用沒有屬性的圖塊。有屬性的圖塊要用 `(command "_.COPY" ...)`，否則屬性會遺失。

## 等距重排

範圍 L、數量 n、框寬 w，間距 g = (L - n*w) / (n - 1)，第 k 個的偏移為 k*(w+g)。
範圍取最外側兩個框的外緣，不是插入點之間的距離。

## 文字

```lisp
(entmod (setv 1 "REV B" (entget (handent "25529"))))
```

TEXT 與 MTEXT 的內容都在群組碼 1。MTEXT 超過 250 字時，前段會在群組碼 3，要一起處理。MTEXT 內容可能帶有格式碼（例如 `\\P` 換行），先看原字串再替換。

## 圖層

```lisp
(setq e (tblobjname "LAYER" "DIM"))
(entmod (setv 62 3 (entget e)))                             ; color; negative = layer off
(entmod (setv 2 "DIM-NEW" (entget e)))                      ; rename
```

鎖定的圖層上，`entmod` 會失敗。先記下狀態，解鎖、修改，再恢復原狀。
