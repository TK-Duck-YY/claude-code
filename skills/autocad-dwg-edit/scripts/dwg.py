# /// script
# requires-python = ">=3.10"
# dependencies = ["ezdxf>=1.4", "matplotlib"]
# ///
"""DWG 修改工具（macOS + AutoCAD 內附的 AcCoreConsole）。

  uv run --script dwg.py export  in.dwg out.dxf
  uv run --script dwg.py inspect in.dxf [--block NAME] [--region x0,y0,x1,y1] [--text]
  uv run --script dwg.py edit    in.dwg edit.lsp out.dwg
  uv run --script dwg.py diff    before.dxf after.dxf
  uv run --script dwg.py render  before.dxf after.dxf out.png --region x0,y0,x1,y1

export / edit 都在暫存資料夾處理副本，不會寫入輸入檔；輸出檔已存在時會停止。
"""
import argparse, glob, os, shutil, subprocess, sys, tempfile
from collections import Counter

SAVE_AS = {"AC1014": "R14", "AC1015": "2000", "AC1018": "2004", "AC1021": "2007",
           "AC1024": "2010", "AC1027": "2013", "AC1032": "2018"}


def die(msg):
    sys.exit(f"錯誤：{msg}")


def console():
    hits = glob.glob("/Applications/Autodesk/AutoCAD */AutoCAD *.app/Contents/Helpers/"
                     "AcCoreConsole.app/Contents/MacOS/AcCoreConsole")
    if not hits:
        die("找不到 AcCoreConsole，這台電腦沒有安裝 AutoCAD for Mac，或安裝位置不同。")
    return sorted(hits)[-1]


def run_console(dwg, scr, cwd, timeout):
    try:
        p = subprocess.run([console(), "-i", dwg, "-s", scr], cwd=cwd, timeout=timeout,
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        raw = p.stdout
    except subprocess.TimeoutExpired as e:
        print(clean(e.stdout or b"")[-3000:])
        die(f"AcCoreConsole 超過 {timeout} 秒沒有結束，通常是指令停在等待輸入。")
    return clean(raw)


def clean(raw):
    return raw.replace(b"\0", b"").decode("utf-8", "replace")


def version(dwg):
    with open(dwg, "rb") as f:
        return f.read(6).decode("ascii", "replace")


def new_output(path):
    if os.path.exists(path):
        die(f"輸出檔已存在，請換檔名：{path}")


def cmd_export(a):
    new_output(a.out)
    # 路徑含空白或中文時，.scr 會把空白當成 Enter，所以一律在暫存資料夾用英文檔名處理
    with tempfile.TemporaryDirectory() as t:
        shutil.copyfile(a.dwg, f"{t}/in.dwg")
        with open(f"{t}/x.scr", "w") as f:
            f.write(f"_.DXFOUT\n{t}/out.dxf\n\n_.QUIT\nY\n")
        log = run_console(f"{t}/in.dwg", f"{t}/x.scr", t, a.timeout)
        if not os.path.exists(f"{t}/out.dxf"):
            print(log[-3000:]); die("DXF 匯出失敗")
        shutil.move(f"{t}/out.dxf", a.out)
    print(f"已匯出 {a.out}（來源格式 {version(a.dwg)}）")


def cmd_edit(a):
    new_output(a.out)
    ver = version(a.dwg)
    if ver not in SAVE_AS:
        die(f"不支援的 DWG 版本 {ver}")
    src = open(a.lsp, encoding="utf-8").read()
    if not src.isascii():
        die(r"LISP 檔含非 ASCII 字元。中文請寫成 \\U+XXXX，註解請用英文。")
    with tempfile.TemporaryDirectory() as t:
        shutil.copyfile(a.dwg, f"{t}/in.dwg")
        # 直接把 LISP 寫進 .scr，不用 (load)：(load) 需要放寬 SECURELOAD，那會更動使用者的 AutoCAD 安全設定
        with open(f"{t}/x.scr", "w") as f:
            f.write("\n".join(forms(src)) + '\n(progn (princ "\\nEDIT-DONE") (princ))\n'
                    f"_.SAVEAS\n{SAVE_AS[ver]}\n{t}/out.dwg\n_.QUIT\nY\n")
        log = run_console(f"{t}/in.dwg", f"{t}/x.scr", t, a.timeout)
        lines = [l.strip() for l in log.splitlines()]
        errors = [l for l in lines if l.startswith("; error") and "File load canceled" not in l]
        print("\n".join(l.split('"')[0] for l in lines if l.startswith("RESULT")))
        if errors or "EDIT-DONE" not in lines:
            print(log[-3000:]); die("LISP 沒有完整執行，未輸出檔案：" + "; ".join(errors))
        if not os.path.exists(f"{t}/out.dwg"):
            print(log[-3000:]); die("SAVEAS 失敗，未輸出檔案")
        shutil.move(f"{t}/out.dwg", a.out)
    print(f"已輸出 {a.out}（格式 {version(a.out)}，原檔 {ver}）")


def forms(src):
    """去掉註解，把每個最外層運算式整理成不含空行的短行（.scr 的空行等於按 Enter）。"""
    out, cur, depth, i = [], "", 0, 0
    while i < len(src):
        c = src[i]
        if c == '"':
            j = i + 1
            while j < len(src) and src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            cur += src[i:j + 1]; i = j + 1; continue
        if c == ";":
            while i < len(src) and src[i] != "\n":
                i += 1
            continue
        if c.isspace():
            if cur and cur[-1] not in " \n":
                cur += "\n" if len(cur) - cur.rfind("\n") > 160 else " "
            i += 1; continue
        cur += c; depth += (c == "(") - (c == ")"); i += 1
        if depth < 0:
            die("LISP 右括號太多")
        if depth == 0 and c == ")":
            out.append(cur.strip()); cur = ""
    if depth or cur.strip():
        die("LISP 括號不成對，或最外層有括號以外的內容")
    return out


def region(s):
    v = [float(x) for x in s.split(",")]
    if len(v) != 4:
        raise argparse.ArgumentTypeError("格式為 x0,y0,x1,y1")
    return min(v[0], v[2]), min(v[1], v[3]), max(v[0], v[2]), max(v[1], v[3])


def text_of(e):
    return {"MTEXT": lambda: e.plain_text(), "TEXT": lambda: e.dxf.text,
            "ATTRIB": lambda: e.dxf.text}.get(e.dxftype(), lambda: "")()


def label(e):
    n = e.dxftype()
    return f"{n}:{e.dxf.name}" if n == "INSERT" else n


def box(e):
    from ezdxf import bbox
    try:
        b = bbox.extents([e], fast=True)
    except Exception:
        return None
    return tuple(round(float(v), 2) for v in (b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)) if b.has_data else None


def cmd_inspect(a):
    import ezdxf
    d = ezdxf.readfile(a.dxf); m = d.modelspace()
    print("配置:", [(l.name, len(l)) for l in d.layouts])
    print("物件:", dict(Counter(e.dxftype() for e in m)))
    print("圖塊:", dict(Counter(e.dxf.name for e in m.query("INSERT")).most_common(40)))
    print("圖層（名稱, 顏色, 鎖定, 關閉, 凍結）:",
          [(l.dxf.name, l.dxf.color, l.is_locked(), l.is_off(), l.is_frozen()) for l in d.layers])
    if a.block:
        b = d.blocks.get(a.block) or die(f"沒有圖塊 {a.block}")
        print(f"\n[圖塊 {a.block} 定義] 基準點 {b.block.dxf.base_point}")
        for e in b:
            print(" ", label(e), e.dxf.layer, box(e))
        print(f"[圖塊 {a.block} 插入點] handle / 插入點 / 比例 / 旋轉 / 圖層 / 範圍 / 屬性")
        rows = [e for e in m.query("INSERT") if e.dxf.name == a.block]
        for e in sorted(rows, key=lambda e: (round(e.dxf.insert.x, 1), e.dxf.insert.y)):
            p = e.dxf.insert
            print(" ", e.dxf.handle, (round(p.x, 3), round(p.y, 3)), (e.dxf.xscale, e.dxf.yscale),
                  e.dxf.rotation, e.dxf.layer, box(e), {t.dxf.tag: t.dxf.text for t in e.attribs} or "")
    if a.text:
        print("\n[文字]")
        for e in m.query("TEXT MTEXT"):
            print(" ", e.dxf.handle, e.dxf.layer, (round(e.dxf.insert.x), round(e.dxf.insert.y)), repr(text_of(e)))
        for i in m.query("INSERT"):
            for t in i.attribs:
                print(" ", t.dxf.handle, f"屬性 {i.dxf.name}.{t.dxf.tag}", repr(t.dxf.text))
    if a.region:
        x0, y0, x1, y1 = a.region
        print(f"\n[範圍內物件 {a.region}]")
        for e in m:
            b = box(e)
            if b and b[2] >= x0 and b[0] <= x1 and b[3] >= y0 and b[1] <= y1:
                print(" ", label(e), e.dxf.handle, e.dxf.layer, b, repr(text_of(e)) if text_of(e) else "")


def sig(e):
    from ezdxf.lldxf.tagwriter import TagCollector
    skip = {5, 102, 330, 360}  # handle、擁有者與擴充字典：重新存檔就會變，不代表圖面改變
    def walk(x):
        tags = [(t.code, round(t.value, 5) if isinstance(t.value, float) else str(t.value))
                for t in TagCollector.dxftags(x) if t.code not in skip]
        return tags + [t for s in getattr(x, "attribs", []) for t in walk(s)]
    return walk(e)


def cmd_diff(a):
    import ezdxf
    A, B = ezdxf.readfile(a.before), ezdxf.readfile(a.after)
    clean_ = True
    for name in sorted(set(A.layouts.names()) | set(B.layouts.names())):
        if name not in A.layouts.names() or name not in B.layouts.names():
            print(f"配置只存在於一邊：{name}"); clean_ = False; continue
        x = {e.dxf.handle: e for e in A.layouts.get(name)}
        y = {e.dxf.handle: e for e in B.layouts.get(name)}
        rem, add = [x[h] for h in x if h not in y], [y[h] for h in y if h not in x]
        chg = [(x[h], y[h]) for h in x if h in y and sig(x[h]) != sig(y[h])]
        print(f"[{name}] 修改前 {len(x)} 個，修改後 {len(y)} 個")
        print("  新增:", dict(Counter(map(label, add))) or "無")
        print("  刪除:", dict(Counter(map(label, rem))) or "無")
        print("  變更:", dict(Counter(label(p) for p, _ in chg)) or "無")
        clean_ &= not (rem or add or chg)
        for p, q in chg[:a.limit]:
            s, t = sig(p), sig(q)
            print(f"    {p.dxf.handle} {label(p)}：", [v for v in s if v not in t][:6], "→", [v for v in t if v not in s][:6])
        if len(chg) > a.limit:
            print(f"    …另有 {len(chg) - a.limit} 個變更未列出（--limit 可調）")
    ba = {b.name: [sig(e) for e in b] for b in A.blocks if not b.name.upper().startswith(("*MODEL", "*PAPER"))}
    bb = {b.name: [sig(e) for e in b] for b in B.blocks if not b.name.upper().startswith(("*MODEL", "*PAPER"))}
    # 匿名圖塊（*D 標註等）存檔時會重新編號，所以只比數量
    named = lambda d: {k: v for k, v in d.items() if not k.startswith("*")}
    na, nb = named(ba), named(bb)
    bad = sorted(k for k in set(na) | set(nb) if na.get(k) != nb.get(k))
    print("圖塊定義差異:", bad or "無", f"（匿名圖塊 {len(ba)-len(na)} → {len(bb)-len(nb)}）")
    for title, get in (("圖層", lambda d: d.layers), ("文字型式", lambda d: d.styles),
                       ("線型", lambda d: d.linetypes), ("標註型式", lambda d: d.dimstyles)):
        ta, tb = ({r.dxf.name: sig(r) for r in get(d)} for d in (A, B))
        diff = sorted(k for k in set(ta) | set(tb) if ta.get(k) != tb.get(k))
        print(f"{title}差異:", diff or "無"); clean_ &= not diff
    print("結論:", "兩檔內容相同" if clean_ and not bad else "有差異，請逐項確認是否都在要求範圍內")


def cmd_render(a):
    import ezdxf, matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from ezdxf.addons.drawing import Frontend, RenderContext
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    x0, y0, x1, y1 = a.region
    ratio = (y1 - y0) / (x1 - x0)
    stacked = ratio < 1
    w = 18 if stacked else 10
    fig, axs = plt.subplots(*((2, 1) if stacked else (1, 2)),
                            figsize=(w, 2 * w * ratio + 1) if stacked else (2 * w, w * ratio + 1), facecolor="#212830")
    for ax, p, t in zip(axs, (a.before, a.after), ("BEFORE", "AFTER")):
        d = ezdxf.readfile(p)
        Frontend(RenderContext(d), MatplotlibBackend(ax, adjust_figure=False)).draw_layout(d.modelspace())
        ax.set_aspect("equal", adjustable="box"); ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
        ax.axis("off"); ax.set_title(t, color="w")
    fig.tight_layout(); fig.savefig(a.out, dpi=110, facecolor="#212830")
    print(f"已輸出 {a.out}")


def main():
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="c", required=True)
    q = s.add_parser("export"); q.add_argument("dwg"); q.add_argument("out"); q.add_argument("--timeout", type=int, default=120); q.set_defaults(f=cmd_export)
    q = s.add_parser("inspect"); q.add_argument("dxf"); q.add_argument("--block"); q.add_argument("--text", action="store_true"); q.add_argument("--region", type=region); q.set_defaults(f=cmd_inspect)
    q = s.add_parser("edit"); q.add_argument("dwg"); q.add_argument("lsp"); q.add_argument("out"); q.add_argument("--timeout", type=int, default=120); q.set_defaults(f=cmd_edit)
    q = s.add_parser("diff"); q.add_argument("before"); q.add_argument("after"); q.add_argument("--limit", type=int, default=20); q.set_defaults(f=cmd_diff)
    q = s.add_parser("render"); q.add_argument("before"); q.add_argument("after"); q.add_argument("out"); q.add_argument("--region", type=region, required=True); q.set_defaults(f=cmd_render)
    # 座標常是負數，argparse 會把 -100,… 誤認成選項，所以先併成 --region=…
    argv = sys.argv[1:]
    for i in range(len(argv) - 1, 0, -1):
        if argv[i - 1] == "--region":
            argv[i - 1:i + 1] = [f"--region={argv[i]}"]
    a = p.parse_args(argv); a.f(a)


if __name__ == "__main__":
    main()
