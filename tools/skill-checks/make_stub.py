#!/usr/bin/env python3
"""從 mac-local/ 的完整版 skill 產生帳號端用的「轉介版」SKILL.md。

轉介版沿用完整版的 name 與 description（觸發詞完全一樣），內容只負責告訴
使用者：這個 skill 要到 Mac 本機的 Claude Code 執行，並附上可以直接複製的指令。
轉介版不存進倉庫，每次需要時重新產生，所以不會和完整版不一致。

用法：python3 tools/skill-checks/make_stub.py mac-local/<skill-name>
輸出到標準輸出；加 -o <檔案> 則寫入檔案。
"""
import argparse
import re
import sys
from pathlib import Path

BODY = """
# {name}（轉介版：請到 Mac 本機的 Claude Code 執行）

這個 skill 需要在使用者的 Mac 上直接執行終端機指令，只能在 **Mac 本機的 Claude Code** 使用（Claude 桌面 App 的 Code 分頁，或 Terminal 裡的 `claude`）。Chat／Cowork 這邊沒有完整版。

觸發時請這樣做：

1. 用一句話告訴使用者：這件事要到 Mac 上的 Claude Code 做，並說明原因（需要在 Mac 上執行指令）。
2. 附上這行指令，讓使用者在 Terminal 貼上執行；或請他在桌面 App 的 Code 分頁輸入引號裡的文字：

   ```
   claude "使用 {name} skill：<使用者原本的需求>"
   ```

   把 `<使用者原本的需求>` 換成使用者這次說的話。
3. 不要在這裡用 computer-use、device_bash 或其他方式代替完整版執行，也不要憑印象照做完整版的步驟。

完整版的原始檔：GitHub 倉庫 `mac-local/{name}/SKILL.md`。
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("skill_dir")
    ap.add_argument("-o", "--output")
    a = ap.parse_args()

    md = Path(a.skill_dir) / "SKILL.md"
    text = md.read_text(encoding="utf-8")
    m = re.match(r"---\s*\n(.*?)\n---", text, re.S)
    if not m:
        sys.exit(f"{md}：找不到 frontmatter")
    front = m.group(1)
    nm = re.search(r"^name:\s*(.+)$", front, re.M)
    if not nm:
        sys.exit(f"{md}：frontmatter 沒有 name")
    name = nm.group(1).strip().strip("\"'")

    out = f"---\n{front}\n---\n" + BODY.format(name=name)
    if a.output:
        Path(a.output).write_text(out, encoding="utf-8")
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
