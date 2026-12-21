#!/usr/bin/env python3
"""倉庫自動檢查：每個 PR 由 GitHub Actions 執行，也可以在本機執行。

檢查三件事：
1. skill 資料夾名稱與 SKILL.md 的 name 相同（AGENTS.md 第 2 節）。
2. 用到 Mac 本機專用指令的 skill，必須放在 mac-local/（AGENTS.md 第 2 節）。
3. 整個倉庫不得出現疑似寫死的密碼、金鑰、權杖（AGENTS.md 第 6 節）。

用法：python3 tools/skill-checks/check.py
有問題時列出「檔案:行號 原因」，並以結束碼 1 結束。

某一行確定不是問題時（例如說明文字提到指令名稱），在該行加上
`skill-check: ignore` 即可略過。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# 放 skill 的資料夾；mac-local/ 以外的 skill 都會被上傳到帳號、在 Chat/Cowork 執行
SKILL_DIRS = ["skills", "forks", "mac-local"]
MAC_LOCAL = "mac-local"

# 尚未搬進 mac-local/ 的 skill（只列警告、不擋 PR）。搬完後從這裡刪掉。
PENDING = {"skills/mac-health-check"}

# 只能在 Mac 本機執行的指令或路徑
MAC_ONLY = [
    (r"(^|[\s`;|&(])sudo\s", "sudo"),
    (r"(^|[\s`;|&(])mo\s+(clean|optimize|status|analyze|uninstall|purge|installer|remove|update|--)", "mo（mole）"),
    (r"\btccutil\b", "tccutil"),
    (r"\bpmset\b", "pmset"),
    (r"\bosascript\b", "osascript"),
    (r"\blaunchctl\b", "launchctl"),
    (r"\bsystem_profiler\b", "system_profiler"),
    (r"\bdiskutil\b", "diskutil"),
    (r"\bmdfind\b|\bmdutil\b", "mdfind／mdutil"),
    (r"\bdefaults\s+(read|write|delete)\b", "defaults"),
    (r"\bsecurity\s+(find|add|delete)-", "security（Keychain）"),
    (r"\bAcCoreConsole\b", "AcCoreConsole"),
    (r"(^|[\s\"'`(])/Applications/", "/Applications/"),
]

# 疑似寫死的機密
SECRETS = [
    (r"ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}", "GitHub 權杖"),
    (r"\bsk-[A-Za-z0-9_-]{20,}", "API 金鑰（sk-）"),
    (r"\bAIza[0-9A-Za-z_-]{30,}", "Google API 金鑰"),
    (r"\bAKIA[0-9A-Z]{16}\b", "AWS 金鑰"),
    (r"(?i)(password|passwd|pwd|api[_-]?key|secret|token)\s*[:=]\s*['\"][^'\"\s]{6,}['\"]", "疑似寫死的密碼或金鑰"),
]

TEXT_EXT = {".md", ".py", ".sh", ".json", ".yml", ".yaml", ".txt", ".lsp", ".js", ".ts", ".toml"}
IGNORE_MARK = "skill-check: ignore"
SELF = Path(__file__).resolve()


def text_files(base):
    for p in sorted(base.rglob("*")):
        if p.is_file() and p.suffix.lower() in TEXT_EXT and ".git" not in p.parts:
            yield p


def scan(path, patterns):
    hits = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        return hits
    for n, line in enumerate(lines, 1):
        if IGNORE_MARK in line:
            continue
        for rx, label in patterns:
            if re.search(rx, line):
                hits.append((n, label))
                break
    return hits


def skill_name(skill_md):
    m = re.search(r"^---\s*\n(.*?)\n---", skill_md.read_text(encoding="utf-8"), re.S)
    if not m:
        return None
    nm = re.search(r"^name:\s*(.+)$", m.group(1), re.M)
    return nm.group(1).strip().strip("\"'") if nm else None


def main():
    errors, warnings = [], []

    for top in SKILL_DIRS:
        base = ROOT / top
        if not base.is_dir():
            continue
        for d in sorted(p for p in base.iterdir() if p.is_dir()):
            rel = f"{top}/{d.name}"
            md = d / "SKILL.md"
            if not md.exists():
                errors.append(f"{rel}: 缺少 SKILL.md")
                continue
            name = skill_name(md)
            if name != d.name:
                errors.append(f"{rel}/SKILL.md: name「{name}」與資料夾名稱不同")
            if top == MAC_LOCAL:
                continue
            for f in text_files(d):
                for n, label in scan(f, MAC_ONLY):
                    msg = f"{f.relative_to(ROOT)}:{n} 用到 Mac 本機專用的 {label}，這個 skill 應放在 mac-local/"
                    (warnings if rel in PENDING else errors).append(msg)

    for f in text_files(ROOT):
        if f.resolve() == SELF:
            continue
        for n, label in scan(f, SECRETS):
            errors.append(f"{f.relative_to(ROOT)}:{n} {label}")

    for w in warnings:
        print(f"警告  {w}")
    for e in errors:
        print(f"錯誤  {e}")
    pending_dirs = sorted(p for p in PENDING if (ROOT / p).exists())
    if pending_dirs:
        print(f"待搬移（暫不擋 PR）：{', '.join(pending_dirs)}")
    print(f"檢查完成：{len(errors)} 個錯誤、{len(warnings)} 個警告")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
