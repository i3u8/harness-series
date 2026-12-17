#!/usr/bin/env python3
"""Inline SVG figures for the Claude Code 2.1.348 report. Output: one-line SVG files."""
import html, os
OUT = os.path.dirname(os.path.abspath(__file__))
BLUE, GREEN, AMBER, GRAY, RED, PURPLE = "#3b82f6", "#10b981", "#f59e0b", "#64748b", "#ef4444", "#8b5cf6"
MONO = 'font-family="ui-monospace,SFMono-Regular,Menlo,monospace"'

def T(x, y, s, size=12, anchor="start", bold=False, op=0.95, mono=False, fill="currentColor"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{"bold" if bold else "normal"}" '
            f'fill="{fill}" fill-opacity="{op}"{" " + MONO if mono else ""}>{html.escape(s)}</text>')

def R(x, y, w, h, color, op=0.2, rx=5, dash=False, stroke=None):
    s = ""
    if dash: s = f' stroke="{color}" stroke-opacity="0.95" stroke-width="1.5" stroke-dasharray="4 3"'
    elif stroke: s = f' stroke="{stroke}" stroke-opacity="0.55"'
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{color}" fill-opacity="{op}"{s}/>'

def L(x1, y1, x2, y2, op=0.6, dash=False, color="currentColor", w=1.5):
    d = ' stroke-dasharray="3 3"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-opacity="{op}" stroke-width="{w}"{d}/>'

def A(x1, y1, x2, y2, color="currentColor", op=0.6):
    import math
    ang = math.atan2(y2 - y1, x2 - x1); s = 6
    p1 = (x2 - s * math.cos(ang - 0.45), y2 - s * math.sin(ang - 0.45)); p2 = (x2 - s * math.cos(ang + 0.45), y2 - s * math.sin(ang + 0.45))
    return L(x1, y1, x2, y2, op, color=color) + f'<path d="M{x2:.1f},{y2:.1f} L{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f} z" fill="{color}" fill-opacity="{op}"/>'

def lines(x, y, items, size=11, gap=15, **kw):
    return [T(x, y + i * gap, s, size, **kw) for i, s in enumerate(items)]

def svg(w, h, label, body):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}" xmlns="http://www.w3.org/2000/svg" '
            f'style="width:100%;height:auto;max-width:{w}px;display:block;margin:0 auto;font-family:inherit;color:inherit" fill="currentColor">'
            + "".join(body) + "</svg>")

import re
def box(x, y, w, h, color, head, items, size=10.5, gap=15):
    b = [R(x, y, w, h, color, 0.12, stroke=color), T(x + 8, y + 18, head, 12, bold=True, op=1)]
    return b + lines(x + 8, y + 38, items, size, gap, op=0.85)


def wrapcells(x, y, items, size, gap, op=0.9, mono=False):
    return [T(x, y + i * gap, s, size, op=op, mono=mono) for i, s in enumerate(items)]


def wrap(s, n):
    """greedy wrap by display width (CJK = 2). ASCII words stay whole; CJK punctuation never starts a line."""
    import re as _re
    toks = _re.findall(r"[\x21-\x7e]+|\s|.", s)
    dw = lambda t: sum(2 if ord(c) > 0x2e80 else 1 for c in t)
    out, cur = [], ""
    for t in toks:
        if dw(cur) + dw(t) > n and cur.strip():
            if t in "、，。；：）」』!?！？,.;:)":
                cur += t; continue
            out.append(cur.rstrip()); cur = "" if t.isspace() else t
        else:
            cur += t
    if cur.strip(): out.append(cur.rstrip())
    return out

def node(x, y, w, color, head, text, size=10.5, gap=14.5, n=None, mono_head=False):
    """box with bold head + wrapped body; returns (parts, height)"""
    n = n or int((w - 16) / (size * 0.56))
    body = []
    for para in (text if isinstance(text, list) else [text]):
        body += wrap(para, n)
    h = 26 + len(body) * gap + (6 if body else 0)
    parts = [R(x, y, w, h, color, 0.12, stroke=color), T(x + 8, y + 18, head, 11.5, bold=True, op=1, mono=mono_head)]
    parts += [T(x + 8, y + 36 + i * gap, s, size, op=0.88) for i, s in enumerate(body)]
    return parts, h

def write(name, lang, s):
    open(os.path.join(OUT, f"{name}-{lang}.svg"), "w").write(s)

# ---------- Figure 1: two layers ----------
F1 = {
 "cn": dict(title="一条删除命令在 Claude Code 2.1.348 里要过的两道关",
   m=("模型发出 Bash 调用", "命令原文先交给 Claude Code，还没进 shell"),
   a=("第一道：执行前解析（2.1.346 就有）", "看命令行里的 rm：rm -rf ~、bash -c \"rm -rf ~\"、/bin/rm、PATH=… rm 都能认出来。判为危险删除后要人批准，权限规则和 bypass 都放不过；claude -p 里直接拒绝"),
   b=("第二道：PATH 上的 rm 替身（2.1.347 新增）", "~/.claude/rm-guard/<hash>/rm 排在 PATH 第一位。脚本、xargs、Python subprocess 里按名字调用的 rm 都先到这里；路径命中就拒绝这一条 rm，其余命令照跑"),
   ok=("放行", "~/Documents、项目里的 dist、/usr/share 这类不在名单上的路径：交给系统真正的 rm"),
   leak=("拦不住的", "脚本里写死 /bin/rm、重设 PATH、env -i、find -delete、shutil.rmtree；配置目录放在 /tmp 下时替身根本不装"),
   foot="替身只是一个 sh 脚本，不是沙箱：绕开 PATH 或者不用 rm，它就看不到。真正挡住误删的还得是只读挂载或容器。"),
 "en": dict(title="The two checks a delete command passes in Claude Code 2.1.348",
   m=("The model sends a Bash call", "Claude Code sees the command text before any shell runs it"),
   a=("Check 1: pre-run parsing (already in 2.1.346)", "Spots rm on the command line: rm -rf ~, bash -c \"rm -rf ~\", /bin/rm, PATH=… rm. A dangerous removal needs a person's approval; neither allow rules nor bypass mode clear it, and claude -p refuses it"),
   b=("Check 2: an rm stand-in on PATH (new in 2.1.347)", "~/.claude/rm-guard/<hash>/rm is first on PATH. An rm called by name from a script, xargs or Python subprocess lands here first; a protected path refuses that one rm, and the rest of the script runs on"),
   ok=("Passed through", "Paths off the list, such as ~/Documents, a project's dist or /usr/share, go to the system's real rm"),
   leak=("Not caught", "/bin/rm spelled out in a script, a reset PATH, env -i, find -delete, shutil.rmtree; with the config folder under /tmp the stand-in is never installed"),
   foot="The stand-in is a sh script, not a sandbox: skip PATH or skip rm and it never sees the call. Read-only mounts or a container are what actually stop a bad delete."),
 "ja": dict(title="Claude Code 2.1.348 で削除コマンドが通る二つのチェック",
   m=("モデルが Bash を呼ぶ", "shell に渡る前に、Claude Code がコマンド文字列を見る"),
   a=("一つ目：実行前の解析（2.1.346 からある）", "コマンド行の rm を見つける：rm -rf ~、bash -c \"rm -rf ~\"、/bin/rm、PATH=… rm。危険な削除と判定されると人の承認が必要で、許可ルールも bypass も通さない。claude -p では拒否"),
   b=("二つ目：PATH 上の rm 代役（2.1.347 で追加）", "~/.claude/rm-guard/<hash>/rm が PATH の先頭に入る。スクリプト、xargs、Python の subprocess から名前で呼ばれた rm はまずここに来る。保護対象のパスならその rm 一つだけ拒否し、残りは続行"),
   ok=("そのまま通す", "~/Documents、プロジェクトの dist、/usr/share など一覧にないパスは、システム本来の rm へ"),
   leak=("止まらないもの", "スクリプト内に直書きした /bin/rm、PATH の上書き、env -i、find -delete、shutil.rmtree。設定フォルダが /tmp 配下だと代役自体が入らない"),
   foot="代役はただの sh スクリプトでサンドボックスではない。PATH を通らない、rm を使わない呼び出しは見えない。誤削除を本当に止めるのは読み取り専用マウントやコンテナ。"),
}
for lang, c in F1.items():
    W_, x0 = 720, 10
    parts = [T(x0, 24, c["title"], 15, bold=True, op=1)]
    n = 122 if lang != "en" else 150
    p, h = node(x0, 40, 700, BLUE, c["m"][0], c["m"][1], n=n); parts += p; y = 40 + h
    parts.append(A(360, y + 2, 360, y + 16)); y += 18
    p, h = node(x0, y, 700, GRAY, c["a"][0], c["a"][1], n=n); parts += p; y += h
    parts.append(A(360, y + 2, 360, y + 16)); y += 18
    p, h = node(x0, y, 700, AMBER, c["b"][0], c["b"][1], n=n); parts += p; y += h
    parts.append(A(185, y + 2, 185, y + 16)); parts.append(A(535, y + 2, 535, y + 16)); y += 18
    n2 = 58 if lang != "en" else 70
    p1, h1 = node(x0, y, 345, GREEN, c["ok"][0], c["ok"][1], n=n2)
    p2, h2 = node(x0 + 355, y, 345, RED, c["leak"][0], c["leak"][1], n=n2)
    hh = max(h1, h2)
    p1[0] = R(x0, y, 345, hh, GREEN, 0.12, stroke=GREEN); p2[0] = R(x0 + 355, y, 345, hh, RED, 0.12, stroke=RED)
    parts += p1 + p2; y += hh + 22
    for i, s in enumerate(wrap(c["foot"], 128 if lang != "en" else 160)):
        parts.append(T(x0, y + i * 15, s, 10.5, op=0.7))
    y += 15 * len(wrap(c["foot"], 128 if lang != "en" else 160)) + 6
    write("layers", lang, svg(W_, int(y), c["title"], parts))

# ---------- Figure 2: which paths the stand-in refuses ----------
F2 = {
 "cn": dict(title="rm 替身拒绝哪些路径（2.1.348，Linux，按代码和实测）", cols=("路径", "替身", "实测"),
   rows=[("~ 本身、~/", "拒绝", "脚本里 rm -rf \"$HOME\" 被拒"),
         ("~ 的上级：/home、/", "拒绝", "变量为空时的 rm -rf \"$X\"/ 被拒"),
         ("/ 下的系统顶层目录：/usr、/etc、/var…", "拒绝", "脚本里 rm -rf /usr 被拒"),
         ("~/* 覆盖了家目录里全部或几乎全部条目", "拒绝", "rm -rf \"$HOME\"/* 被拒"),
         ("~ 里的具体目录：~/Downloads", "放行", "第一条 rm 删掉了 Downloads"),
         ("更深的系统目录：/usr/share、/usr/lib", "放行", "交给真 rm（只读盘上报 EROFS）"),
         ("项目里的 dist、build", "放行", "正常删除")],
   note="替身被拒时退出码 1，stderr 一句话写明拒绝原因并叮嘱模型「别换别的办法删」。脚本没有 set -e 的话后面的命令照常执行。"),
 "en": dict(title="Which paths the rm stand-in refuses (2.1.348, Linux, from its code and tests)", cols=("Path", "Stand-in", "Observed"),
   rows=[("~ itself, ~/", "refuse", "rm -rf \"$HOME\" in a script refused"),
         ("Folders above ~: /home, /", "refuse", "rm -rf \"$X\"/ with an empty X refused"),
         ("System folders directly in /: /usr, /etc, /var…", "refuse", "rm -rf /usr in a script refused"),
         ("~/* covering all or nearly all of home", "refuse", "rm -rf \"$HOME\"/* refused"),
         ("A folder inside ~: ~/Downloads", "allow", "the first rm removed Downloads"),
         ("Deeper system folders: /usr/share, /usr/lib", "allow", "passed to real rm (EROFS on a read-only disk)"),
         ("A project's dist or build", "allow", "removed normally")],
   note="A refusal exits 1 with one stderr sentence that names the reason and tells the model not to remove it another way. Without set -e the script keeps going."),
 "ja": dict(title="rm 代役が拒否するパス（2.1.348、Linux、コードと実測から）", cols=("パス", "代役", "実測"),
   rows=[("~ そのもの、~/", "拒否", "スクリプト内の rm -rf \"$HOME\" を拒否"),
         ("~ の上位：/home、/", "拒否", "変数が空の rm -rf \"$X\"/ を拒否"),
         ("/ 直下のシステムフォルダ：/usr、/etc、/var…", "拒否", "スクリプト内の rm -rf /usr を拒否"),
         ("~/* がホームのほぼ全項目を覆う", "拒否", "rm -rf \"$HOME\"/* を拒否"),
         ("~ の中の特定フォルダ：~/Downloads", "通す", "最初の rm で Downloads は削除"),
         ("さらに深いシステムフォルダ：/usr/share、/usr/lib", "通す", "本物の rm へ（読み取り専用なので EROFS）"),
         ("プロジェクトの dist、build", "通す", "普通に削除")],
   note="拒否すると終了コード 1、stderr に理由と「別の方法で消さないこと」という一文が出る。set -e がなければスクリプトは先へ進む。"),
}
for lang, c in F2.items():
    W_ = 760; x = [10, 340, 430]; ws = [330, 90, 320]
    parts = [T(10, 24, c["title"], 15, bold=True, op=1)]
    y = 40
    parts.append(R(10, y, 740, 26, GRAY, 0.18))
    for i, h in enumerate(c["cols"]): parts.append(T(x[i] + 8, y + 17, h, 11.5, bold=True, op=1))
    y += 26
    for j, (a, b, d) in enumerate(c["rows"]):
        col = RED if b in ("拒绝", "refuse", "拒否") else GREEN
        parts.append(R(10, y, 740, 26, col, 0.07 if j % 2 == 0 else 0.12))
        parts.append(T(x[0] + 8, y + 17, a, 10.8, op=0.92))
        parts.append(T(x[1] + 8, y + 17, b, 11, bold=True, op=1, fill=col))
        parts.append(T(x[2] + 8, y + 17, d, 10.5, op=0.85))
        y += 26
    y += 20
    nl = wrap(c["note"], 130 if lang != "en" else 160)
    parts += [T(10, y + i * 15, s, 10.5, op=0.7) for i, s in enumerate(nl)]
    write("paths", lang, svg(W_, int(y + 15 * len(nl) + 4), c["title"], parts))

# ---------- Figure 3: after /compact ----------
F3 = {
 "cn": dict(title="/compact 之后，下一轮请求开头那条消息", l="2.1.346", r="2.1.347 起",
   common=["This session is being continued from a previous…", "Summary: <摘要>", "If you need specific details … transcript at: <路径>"],
   extra=["Continue the conversation from where it left off without", "asking the user any further questions. … Pick up the last", "task as if the break never happened."],
   lnote="模型被要求接着干上一件事、不许发问。你压缩后问的新问题，可能被它当成「上个任务的延续」。",
   rnote="这一句没了。手动 /compact 之后，以及压缩刚好赶在你的新提示之前时，模型从你的新消息开始。"),
 "en": dict(title="The message that opens the next request after /compact", l="2.1.346", r="2.1.347 and later",
   common=["This session is being continued from a previous…", "Summary: <summary>", "If you need specific details … transcript at: <path>"],
   extra=["Continue the conversation from where it left off without", "asking the user any further questions. … Pick up the last", "task as if the break never happened."],
   lnote="The model is told to resume the last task and ask nothing, so a new question typed after compaction can be read as part of the old job.",
   rnote="The sentence is gone. After a manual /compact, or a compaction right before your prompt, the model starts from your new message."),
 "ja": dict(title="/compact の後、次のリクエストの先頭に入るメッセージ", l="2.1.346", r="2.1.347 以降",
   common=["This session is being continued from a previous…", "Summary: <要約>", "If you need specific details … transcript at: <パス>"],
   extra=["Continue the conversation from where it left off without", "asking the user any further questions. … Pick up the last", "task as if the break never happened."],
   lnote="前の作業を続け、何も聞くなと指示される。圧縮後に打った新しい質問が、前の作業の続きとして扱われかねない。",
   rnote="この一文が消えた。手動 /compact の後や、新しいプロンプト直前に圧縮が走ったとき、モデルは新しいメッセージから始める。"),
}
for lang, c in F3.items():
    W_ = 760; parts = [T(10, 24, c["title"], 15, bold=True, op=1)]
    for k, (x, head, ex, note) in enumerate(((10, c["l"], True, c["lnote"]), (390, c["r"], False, c["rnote"]))):
        y = 44
        parts.append(T(x, y, head, 13, bold=True, op=1)); y += 10
        hbox = 3 * 16 + 14 + (3 * 15 + 16 if ex else 0)
        parts.append(R(x, y, 360, hbox, GRAY, 0.10, stroke=GRAY))
        for i, s in enumerate(c["common"]): parts.append(T(x + 8, y + 18 + i * 16, s, 9.6, op=0.85, mono=True))
        if ex:
            yy = y + 18 + 3 * 16
            parts.append(R(x + 4, yy - 12, 352, 3 * 15 + 8, RED, 0.16, stroke=RED))
            for i, s in enumerate(c["extra"]): parts.append(T(x + 8, yy + 2 + i * 15, s, 9.6, op=0.95, mono=True))
        y += 3 * 16 + 14 + 3 * 15 + 16 + 18
        for i, s in enumerate(wrap(note, 68 if lang != "en" else 78)): parts.append(T(x, y + i * 15, s, 10.5, op=0.75))
    write("compact", lang, svg(W_, 262, c["title"], parts))
print("svgs written")
