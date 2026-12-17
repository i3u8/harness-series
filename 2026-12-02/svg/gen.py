#!/usr/bin/env python3
"""Inline SVG figures for the pi 1.7.0 report. Output: one-line SVG files."""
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

# ---------- Figure 1: OSC 7577 flow and token stripping ----------
F1 = {
 "cn": dict(title="OSC 7577：pi 怎样把「恢复命令」交给终端（pi 1.7.0 实测）",
   boxes=[("① 终端", ["启动 shell 时放一个", "随机 token：", "OSC7577_TOKEN=…"], BLUE),
          ("② pi 启动", ["main() 第一件事：", "取出 token 并从", "process.env 删掉", "（所有模式都删）"], AMBER),
          ("③ pi 上报", ["ESC]7577;pid:time:", "argv=b64,…:cwd=b64:", "mac=sha256(正文:token)", "ESC\\"], GREEN),
          ("④ 终端", ["核对 mac", "+ 信任规则匹配 argv", "重启后在 cwd 里", "执行 argv"], BLUE)],
   child=("pi 启动的子进程：bash 工具、编辑器、扩展", ["1.7.0：env 里没有 token（实测 grep -c = 0）", "1.6.1：照样继承（读到 tok-abc123），子进程能拿它自己向终端注册命令"]),
   life=[("上报", "新会话第一条消息后；resume / fork 时更新"), ("清除 clear=1", "/quit、Ctrl+D；带 flag 时从别的目录打开会话"), ("保留", "SIGHUP / SIGTERM（终端关掉或重启时）")],
   foot="命令里只有 argv 和 cwd；pi 的环境变量不会跟过去，所以非默认的配置目录要写成 --agent-dir。"),
 "en": dict(title="OSC 7577: how pi hands its resume command to the terminal (tested on pi 1.7.0)",
   boxes=[("1 Terminal", ["starts the shell with", "a random token:", "OSC7577_TOKEN=…"], BLUE),
          ("2 pi starts", ["first thing in main():", "take the token and", "delete it from env", "(in every mode)"], AMBER),
          ("3 pi reports", ["ESC]7577;pid:time:", "argv=b64,…:cwd=b64:", "mac=sha256(body:token)", "ESC\\"], GREEN),
          ("4 Terminal", ["checks the mac", "+ a trust rule on argv", "after a restart runs", "argv in cwd"], BLUE)],
   child=("Processes pi starts: bash tool, editors, extensions", ["1.7.0: no token in env (tested: grep -c = 0)", "1.6.1: inherited (reads tok-abc123), so a child could register its own command"]),
   life=[("report", "after a new session's first message; updated on resume / fork"), ("clear=1", "/quit, Ctrl+D; opening a session from another dir when flags were given"), ("kept", "SIGHUP / SIGTERM (terminal closes or restarts)")],
   foot="The report carries only argv and cwd. pi's environment does not travel, so a non-default config dir has to become --agent-dir."),
 "ja": dict(title="OSC 7577：pi が再開コマンドを端末に渡す流れ（pi 1.7.0 で実測）",
   boxes=[("① 端末", ["shell 起動時に", "ランダムな token：", "OSC7577_TOKEN=…"], BLUE),
          ("② pi 起動", ["main() の最初で", "token を取り出し", "process.env から削除", "（全モード共通）"], AMBER),
          ("③ pi が報告", ["ESC]7577;pid:time:", "argv=b64,…:cwd=b64:", "mac=sha256(本文:token)", "ESC\\"], GREEN),
          ("④ 端末", ["mac を検証", "+ argv の信頼ルール", "再起動後に cwd で", "argv を実行"], BLUE)],
   child=("pi が起動する子プロセス：bash ツール、エディタ、拡張", ["1.7.0：env に token なし（実測 grep -c = 0）", "1.6.1：そのまま継承（tok-abc123 が読める）。子が自分のコマンドを登録できる"]),
   life=[("報告", "新しいセッションの最初のメッセージ後、resume / fork で更新"), ("clear=1", "/quit、Ctrl+D、flag 付きで別ディレクトリのセッションを開いたとき"), ("残す", "SIGHUP / SIGTERM（端末が閉じる・再起動する）")],
   foot="報告に入るのは argv と cwd だけ。pi の環境変数は引き継がれないので、既定外の設定ディレクトリは --agent-dir になる。"),
}
def fig_flow(lang):
    t = F1[lang]; W = 700; bw = 160; gap = 13; y0 = 44; bh = 100
    b = [T(10, 24, t["title"], 15, bold=True, op=1)]
    for i, (h, items, c) in enumerate(t["boxes"]):
        x = 10 + i * (bw + gap)
        b += box(x, y0, bw, bh, c, h, items, size=10.2, gap=14.5)
        if i < 3: b.append(A(x + bw + 1, y0 + bh / 2, x + bw + gap - 1, y0 + bh / 2))
    # child box under box 2
    cy = y0 + bh + 34; cx = 10 + (bw + gap); cwid = W - 20 - (bw + gap)
    b.append(L(cx + bw / 2, y0 + bh, cx + bw / 2, cy, 0.5, dash=True))
    b += [R(cx, cy, cwid, 58, RED, 0.08, stroke=RED), T(cx + 8, cy + 18, t["child"][0], 11.5, bold=True, op=1)]
    b += lines(cx + 8, cy + 36, t["child"][1], 10.2, 14.5, op=0.85)
    ly = cy + 80
    for i, (k, v) in enumerate(t["life"]):
        y = ly + i * 22
        col = [GREEN, GRAY, AMBER][i]
        b += [R(10, y, 96, 18, col, 0.18), T(58, y + 13, k, 10.2, "middle", bold=True, op=1), T(114, y + 13, v, 10.4, op=0.85)]
    yf = ly + 3 * 22 + 16
    b.append(T(10, yf, t["foot"], 10.2, op=0.65))
    return svg(W, yf + 8, t["title"], b)

# ---------- Figure 2: what each resume command carries ----------
F2 = {
 "cn": dict(title="三种恢复命令各带了什么（PI_CODING_AGENT_DIR 非默认，启动时带 -t / -nc 等）",
   heads=["命令", "--session", "--agent-dir", "限制/资源 flag", "实测：去掉 pi 的环境后执行"],
   rows=[(["1.6.1 退出提示", "pi --session <id>"], "✓", "✗", "✗", ["No session found：", "去默认目录找会话"], RED),
         (["1.7.0 退出提示", "pi --agent-dir … --session <id>"], "✓", "✓", "✗", ["会话找回、历史完整；", "但 -nc 的会话读进了 AGENTS.md"], AMBER),
         (["1.7.0 OSC 7577 上报", "… --session <id> -t read,bash -ne"], "✓", "✓", "✓ 原样", ["和启动时一样：", "工具、skill、system prompt 对得上"], GREEN)],
   foot=["model、thinking level、会话名记在会话文件里，不重复；--api-key 这类密钥从不进命令。", "flag 按输入原样保留：-t 还是 -t，./skills/demo 还是相对路径，所以终端规则要逐个组合写。"]),
 "en": dict(title="What each resume command carries (non-default PI_CODING_AGENT_DIR, started with -t / -nc etc.)",
   heads=["Command", "--session", "--agent-dir", "restriction flags", "Tested: run without pi's env"],
   rows=[(["1.6.1 exit hint", "pi --session <id>"], "✓", "✗", "✗", ["No session found:", "looks in the default dir"], RED),
         (["1.7.0 exit hint", "pi --agent-dir … --session <id>"], "✓", "✓", "✗", ["session and history back,", "but an -nc session loads AGENTS.md"], AMBER),
         (["1.7.0 OSC 7577 report", "… --session <id> -t read,bash -ne"], "✓", "✓", "✓ as typed", ["same as at start:", "tools, skill, system prompt match"], GREEN)],
   foot=["Model, thinking level and session name live in the session file and are not repeated; secrets such as --api-key never go in.", "Flags stay as typed: -t stays -t and ./skills/demo stays relative, so a terminal rule must list each combination."]),
 "ja": dict(title="3 つの再開コマンドに何が入るか（PI_CODING_AGENT_DIR は既定外、-t / -nc などで起動）",
   heads=["コマンド", "--session", "--agent-dir", "制限・リソース flag", "実測：pi の環境なしで実行"],
   rows=[(["1.6.1 終了時の表示", "pi --session <id>"], "✓", "✗", "✗", ["No session found：", "既定ディレクトリを探す"], RED),
         (["1.7.0 終了時の表示", "pi --agent-dir … --session <id>"], "✓", "✓", "✗", ["セッションと履歴は戻るが、", "-nc のセッションが AGENTS.md を読む"], AMBER),
         (["1.7.0 OSC 7577 報告", "… --session <id> -t read,bash -ne"], "✓", "✓", "✓ 入力のまま", ["起動時と同じ：", "ツール・skill・system prompt が一致"], GREEN)],
   foot=["model、thinking level、セッション名はセッションファイルに記録され、繰り返さない。--api-key などの秘密は入らない。", "flag は入力のまま：-t は -t、./skills/demo は相対パスのまま。端末のルールは組み合わせごとに書く。"]),
}
def fig_flags(lang):
    t = F2[lang]; W = 760; cols = [210, 66, 76, 100, 288]; top = 40; rh = 46
    b = [T(10, 24, t["title"], 14, bold=True, op=1)]
    xs = [10]
    for c in cols[:-1]: xs.append(xs[-1] + c)
    for j, h in enumerate(t["heads"]):
        b += [R(xs[j] + 1, top, cols[j] - 2, 24, GRAY, 0.14), T(xs[j] + cols[j] / 2, top + 16, h, 10.5, "middle", bold=True, op=1)]
    for i, (cmd, s, a, f, res, col) in enumerate(t["rows"]):
        y = top + 28 + i * rh
        b.append(R(xs[0] + 1, y, sum(cols) - 2, rh - 4, col, 0.07))
        b += [T(xs[0] + 8, y + 17, cmd[0], 10.8, bold=True, op=1), T(xs[0] + 8, y + 33, cmd[1], 9.2, op=0.8, mono=True)]
        for j, v in ((1, s), (2, a), (3, f)):
            good = v.startswith("✓")
            b.append(T(xs[j] + cols[j] / 2, y + 26, v, 11 if len(v) < 3 else 10, "middle", bold=True, op=1, fill=GREEN if good else RED))
        b += [T(xs[4] + 8, y + 17, res[0], 10.2, op=0.9), T(xs[4] + 8, y + 33, res[1], 10.2, op=0.9)]
    yb = top + 28 + rh * len(t["rows"]) + 14
    b += lines(10, yb, t["foot"], 9.8, 15, op=0.65)
    return svg(W, yb + 15 * len(t["foot"]) - 4, t["title"], b)

# ---------- Figure 3: session resume across harnesses ----------
HEADS = ["pi 1.7.0", "Claude Code 2.1.332", "Codex 0.172.0", "OpenCode 2.4.2", "Gemini CLI 0.71.1", "Qwen Code 0.29.0"]
F3 = {
 "cn": dict(title="六家 harness 的会话恢复（2026-12-02 核对安装包与 --help）",
   rows=[("恢复入口", [["--session <id>", "-c / -r"], ["-r [id] / -c", "--fork-session"], ["codex resume", "[id] / --last"], ["-s <id> / -c", "--fork"], ["--resume latest", "/ 序号"], ["-r <id> / -c", "--fork-session"]]),
         ("终端重启后", [["OSC 7577", "（终端要支持）"], ["无"], ["无"], ["无"], ["无"], ["无"]]),
         ("限制 flag 谁带", [["上报命令自动", "原样带上"], ["你自己再写", "system prompt 有快照"], ["你自己再写", "-s / -a / --add-dir"], ["你自己再写", "--agent 等"], ["你自己再写"], ["你自己再写", "--core-tools 等"]]),
         ("用量统计默认", [["安装上报已删", "版本检查仍在"], ["有 DISABLE_", "TELEMETRY 开关"], ["app-server", "analytics 默认关"], ["未核对"], ["usageStatistics", "默认 true"], ["usageStatistics", "默认开"]])],
   foot=["「你自己再写」：这些 CLI 的恢复命令都接受限制类 flag，但没有机制替你记住并在终端重启时带上。", "五个对照安装包里都搜不到 OSC 7577 / OSC7577_TOKEN。用量统计一行依据各包自带文档或二进制里的说明文字。"]),
 "en": dict(title="Session resume in six harnesses (packages and --help checked 2026-12-02)",
   rows=[("Resume entry", [["--session <id>", "-c / -r"], ["-r [id] / -c", "--fork-session"], ["codex resume", "[id] / --last"], ["-s <id> / -c", "--fork"], ["--resume latest", "/ index"], ["-r <id> / -c", "--fork-session"]]),
         ("After terminal restart", [["OSC 7577", "(terminal support)"], ["none"], ["none"], ["none"], ["none"], ["none"]]),
         ("Who re-adds limits", [["report repeats", "flags as typed"], ["you do;", "system prompt snapshot"], ["you do:", "-s / -a / --add-dir"], ["you do:", "--agent etc."], ["you do"], ["you do:", "--core-tools etc."]]),
         ("Usage stats default", [["install report gone", "version check stays"], ["DISABLE_TELEMETRY", "switch exists"], ["app-server", "analytics off"], ["not checked"], ["usageStatistics", "default true"], ["usageStatistics", "on by default"]])],
   foot=["\"You do\": these resume commands accept restriction flags, but nothing remembers them for you or replays them after a terminal restart.", "None of the five other packages contains OSC 7577 / OSC7577_TOKEN. The usage-stats row comes from docs or help text shipped in each package."]),
 "ja": dict(title="6 つの harness のセッション再開（2026-12-02 にパッケージと --help を確認）",
   rows=[("再開の入口", [["--session <id>", "-c / -r"], ["-r [id] / -c", "--fork-session"], ["codex resume", "[id] / --last"], ["-s <id> / -c", "--fork"], ["--resume latest", "/ 番号"], ["-r <id> / -c", "--fork-session"]]),
         ("端末の再起動後", [["OSC 7577", "（端末の対応が必要）"], ["なし"], ["なし"], ["なし"], ["なし"], ["なし"]]),
         ("制限 flag は誰が", [["報告コマンドが", "入力のまま付ける"], ["自分で付け直す", "system prompt は保存"], ["自分で付け直す", "-s / -a / --add-dir"], ["自分で付け直す", "--agent など"], ["自分で付け直す"], ["自分で付け直す", "--core-tools など"]]),
         ("利用統計の既定", [["インストール報告は削除", "バージョン確認は残る"], ["DISABLE_TELEMETRY", "スイッチあり"], ["app-server", "analytics は既定オフ"], ["未確認"], ["usageStatistics", "既定 true"], ["usageStatistics", "既定オン"]])],
   foot=["「自分で付け直す」：再開コマンドは制限 flag を受け付けるが、覚えておいて端末再起動時に付け直す仕組みはない。", "他の 5 パッケージには OSC 7577 / OSC7577_TOKEN の文字列がない。利用統計の行は各パッケージ同梱の文書・ヘルプ文による。"]),
}
DIM = {"无", "none", "なし", "未核对", "not checked", "未確認"}
def fig_matrix(lang):
    t = F3[lang]; W = 780; c0 = 108; cw = (W - 10 - c0) / 6; rh = 40; top = 40
    b = [T(10, 24, t["title"], 15, bold=True, op=1)]
    for j, h in enumerate(HEADS):
        x = 10 + c0 + j * cw; name, ver = h.rsplit(" ", 1)
        b += [R(x + 1, top, cw - 2, 32, BLUE if j == 0 else GRAY, 0.22 if j == 0 else 0.12), T(x + cw / 2, top + 14, name, 10, "middle", bold=True, op=1), T(x + cw / 2, top + 27, ver, 9, "middle", op=0.75)]
    for i, (name, cells) in enumerate(t["rows"]):
        y = top + 36 + i * rh
        b.append(T(12, y + 23, name, 10.2, bold=True, op=0.9))
        for j, c in enumerate(cells):
            x = 10 + c0 + j * cw; dim = c[0] in DIM
            b.append(R(x + 1, y + 2, cw - 2, rh - 4, BLUE if j == 0 else GRAY, 0.10 if j == 0 else (0.03 if dim else 0.07)))
            if len(c) == 1: b.append(T(x + cw / 2, y + 23, c[0], 9.4, "middle", op=0.5 if dim else 0.95))
            else: b += [T(x + cw / 2, y + 17, c[0], 9.2, "middle", op=0.95), T(x + cw / 2, y + 30, c[1], 9.2, "middle", op=0.8)]
    yb = top + 36 + rh * len(t["rows"]) + 16
    b += lines(10, yb, t["foot"], 9.6, 15, op=0.65)
    return svg(W, yb + 15 * len(t["foot"]) - 4, t["title"], b)

for lang in ("cn", "en", "ja"):
    for name, fn in [("flow", fig_flow), ("flags", fig_flags), ("matrix", fig_matrix)]:
        open(os.path.join(OUT, f"{name}-{lang}.svg"), "w").write(fn(lang))
print("ok")
