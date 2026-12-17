#!/usr/bin/env python3
"""Generate the inline SVG figures (cn/en/ja) for the OpenCode 2.3 harness report. Output: one-line SVG files."""
import html, os
OUT = os.path.dirname(os.path.abspath(__file__))
BLUE, GREEN, AMBER, GRAY, RED = "#3b82f6", "#10b981", "#f59e0b", "#64748b", "#ef4444"
MONO = 'font-family="ui-monospace,SFMono-Regular,Menlo,monospace"'

def T(x, y, s, size=12.5, anchor="start", bold=False, op=0.95, mono=False, fill="currentColor"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{"bold" if bold else "normal"}" '
            f'fill="{fill}" fill-opacity="{op}"{" " + MONO if mono else ""}>{html.escape(s)}</text>')

def R(x, y, w, h, color, op=0.18, rx=5, dash=False):
    d = f' stroke="{color}" stroke-opacity="0.9" stroke-dasharray="4 3" fill-opacity="{op}"' if dash else f' fill-opacity="{op}"'
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{color}"{d}/>'

def L(x1, y1, x2, y2, op=0.6, arrow=False, dash=False, color="currentColor"):
    a = ' marker-end="url(#ah)"' if arrow else ""
    d = ' stroke-dasharray="3 3"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-opacity="{op}" stroke-width="1.5"{d}{a}/>'

def svg(w, h, label, body):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}" xmlns="http://www.w3.org/2000/svg" '
            f'style="width:100%;height:auto;max-width:{w}px;display:block;margin:0 auto;font-family:inherit;color:inherit" fill="currentColor">'
            '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" fill="currentColor" fill-opacity="0.6"/></marker></defs>' + "".join(body) + "</svg>")

# ---------- Figure 1: measured timelines ----------
TL = {
 "cn": dict(title="2.3.1 里的三处后台化（箱子上实测的时间）", sec="秒",
   a="子 agent", a1="父会话：task 立即返回，09:04:55 写 parent.txt", a2="子 agent：sleep 15 后写 sub.txt（09:05:10）", a3="idle 时报告送回父会话",
   b="Shell 超时", b1="前台，timeout 5 s", b2="转到后台继续跑，输出写进文件", b3="跑完后 <shell state=completed> 唤醒会话",
   c="自动压缩", cbox="后台写摘要", cnote="（不按上方时间轴）", c1="background 默认开：摘要已提前写好", c2="压缩后 0.03 s 开始回答", c3="background: false：到阈值才写摘要", c4="等了 5.3 s",
   foot="时间来自本文的三次 opencode run；压缩一行是同一组输入在两种配置下的对比。"),
 "en": dict(title="Three things that now run in the background (timed on the test box)", sec="s",
   a="Subagent", a1="Parent: task returns at once, writes parent.txt at 09:04:55", a2="Child: sleep 15, then writes sub.txt (09:05:10)", a3="report delivered when the child goes idle",
   b="Shell timeout", b1="foreground, timeout 5 s", b2="moved to the background, output streams to a file", b3="<shell state=completed> wakes the session",
   c="Compaction", cbox="summary in background", cnote="(not on the time axis)", c1="background on (default): summary already written", c2="answer starts 0.03 s after compaction", c3="background: false: summary written at the threshold", c4="5.3 s wait",
   foot="Times come from the three opencode run sessions in this post. The compaction rows replay the same inputs under both settings."),
 "ja": dict(title="2.3.1 でバックグラウンドに移った 3 つの処理（テスト機での実測）", sec="秒",
   a="サブエージェント", a1="親：task はすぐ戻り、09:04:55 に parent.txt を書く", a2="子：sleep 15 の後に sub.txt を書く（09:05:10）", a3="子が idle になると報告が親に届く",
   b="シェルのタイムアウト", b1="フォアグラウンド、timeout 5 秒", b2="バックグラウンドへ移って実行継続、出力はファイルへ", b3="<shell state=completed> がセッションを起こす",
   c="自動圧縮", cbox="裏で要約を作成", cnote="（上の時間軸とは別）", c1="background 既定オン：要約は先に書き終わっている", c2="圧縮から 0.03 秒で回答開始", c3="background: false：しきい値で要約を書く", c4="5.3 秒待ち",
   foot="時刻は本文の 3 回の opencode run から。圧縮の 2 行は同じ入力を 2 つの設定で流した比較。"),
}

def fig_timeline(lang):
    t = TL[lang]; W = 640; x0, x1 = 120, 620; S = 21.0  # px per second, 0..22 s
    X = lambda s: x0 + s * (x1 - x0) / 22
    b = [T(10, 24, t["title"], 15.5, bold=True, op=1)]
    # axis
    ay = 46
    b.append(L(x0, ay, x1, ay, 0.35))
    for s in range(0, 23, 5):
        b.append(L(X(s), ay - 4, X(s), ay + 4, 0.35)); b.append(T(X(s), ay - 8, f"{s} {t['sec']}", 10.5, "middle", op=0.6))
    # lane A
    y = 62
    b.append(T(10, y + 30, t["a"], 13, bold=True, op=1))
    b.append(R(X(0), y, X(22) - X(0), 22, BLUE, 0.16)); b.append(T(X(0) + 6, y + 15, t["a1"], 11.5))
    b.append(R(X(0), y + 28, X(15) - X(0), 22, GREEN, 0.22)); b.append(T(X(0) + 6, y + 43, t["a2"], 11.5))
    b.append(L(X(15), y + 28, X(15), y + 22, 0.7, True)); b.append(T(X(15) - 6, y + 64, t["a3"], 11, "end", op=0.75))
    # lane B
    y = 146
    b.append(T(10, y + 30, t["b"], 13, bold=True, op=1))
    b.append(R(X(0), y, X(5) - X(0), 22, BLUE, 0.22)); b.append(T(X(0) + 4, y + 15, t["b1"], 11))
    b.append(L(X(5), y + 22, X(5), y + 28, 0.7, True))
    b.append(R(X(5), y + 28, X(20) - X(5), 22, GREEN, 0.22)); b.append(T(X(5) + 6, y + 43, t["b2"], 11.5))
    b.append(L(X(20), y + 28, X(20), y + 2, 0.7, True)); b.append(T(X(5) + 6, y + 66, t["b3"], 11, op=0.75))
    # lane C (not to scale: separate mini-axis around the threshold)
    y = 232
    b.append(T(10, y + 34, t["c"], 13, bold=True, op=1))
    th = X(6)
    b.append(L(th, y - 4, th, y + 74, 0.5, dash=True)); b.append(T(th, y - 7, "threshold", 10.5, "middle", op=0.6, mono=True))
    b.append(T(10, y + 50, t["cnote"], 10.5, op=0.6))
    b.append(R(X(0), y + 2, th - X(0) - 2, 20, GREEN, 0.18, dash=True)); b.append(T(X(0) + 6, y + 16, t["cbox"], 11))
    b.append(T(th + 8, y + 16, t["c1"], 11.5)); b.append(T(th + 8, y + 31, t["c2"], 11, op=0.75))
    b.append(R(th, y + 44, X(11.3) - th, 20, AMBER, 0.28)); b.append(T(th + 4, y + 58, t["c4"], 11))
    b.append(T(X(11.3) + 8, y + 58, t["c3"], 11.5))
    b.append(T(10, 330, t["foot"], 11, op=0.7))
    return svg(W, 342, t["title"], b)

# ---------- Figure 2: where background compaction starts ----------
CP = {
 "cn": dict(title="后台压缩在上下文里的位置", win="模型上下文窗口", buf="buffer：默认 15%，至少 16k", th="阈值 = 窗口 − buffer",
   start="提前 60k 开始在后台写摘要", held="摘要写好后先放在内存里，会话照常往下走", swap="到阈值：直接换上摘要，近 15k token 原样保留",
   f1="摘要之后又长了超过阈值的约 40%，或开头变了 → 退回普通压缩", f2="小窗口：起点不早于「上次压缩后第一次回答」到阈值的中点", f3="重启会丢掉内存里的摘要；没用上的摘要照样计费",
   ex="例：128k 窗口，buffer 19.2k → 约 108.8k 触发，约 48.8k 起开始写"),
 "en": dict(title="Where background compaction sits in the context window", win="model context window", buf="buffer: 15% by default, at least 16k", th="threshold = window − buffer",
   start="summary starts 60k before the threshold", held="the finished summary is held in memory while the session continues", swap="at the threshold the held summary is swapped in; ~15k recent tokens stay verbatim",
   f1="growth past ~40% of the threshold since the summary, or a changed prefix → normal compaction", f2="small windows: start no earlier than halfway from the first post-compaction reply to the threshold", f3="a restart drops held summaries; an unused summary is still billed",
   ex="Example: 128k window, 19.2k buffer → compacts at ~108.8k, starts writing at ~48.8k"),
 "ja": dict(title="バックグラウンド圧縮がコンテキストのどこで動くか", win="モデルのコンテキストウィンドウ", buf="buffer：既定 15%、最低 16k", th="しきい値 = ウィンドウ − buffer",
   start="しきい値の 60k 手前で要約を書き始める", held="書き終えた要約はメモリに保持し、セッションはそのまま進む", swap="しきい値で要約に差し替え、直近約 15k トークンはそのまま残す",
   f1="要約後にしきい値の約 40% を超えて伸びた、または先頭が変わった → 通常の圧縮", f2="小さいウィンドウ：開始は「前回圧縮後の最初の応答」としきい値の中間より早くならない", f3="再起動でメモリ上の要約は消える。使われなかった要約にも課金される",
   ex="例：128k ウィンドウ、buffer 19.2k → 約 108.8k で圧縮、約 48.8k から書き始める"),
}

def fig_compaction(lang):
    t = CP[lang]; W = 640
    x0, x1 = 20, 620; y = 64; h = 34
    X = lambda k: x0 + k / 128 * (x1 - x0)
    b = [T(10, 24, t["title"], 15.5, bold=True, op=1), T(x0, y - 8, t["win"] + " (128k)", 11.5, op=0.75)]
    b.append(R(x0, y, x1 - x0, h, GRAY, 0.10))
    b.append(R(x0, y, X(48.8) - x0, h, BLUE, 0.20))
    b.append(R(X(48.8), y, X(108.8) - X(48.8), h, GREEN, 0.22))
    b.append(R(X(108.8), y, x1 - X(108.8), h, AMBER, 0.25))
    b.append(T(X(24), y + 22, "0 – 48.8k", 11, "middle", mono=True))
    b.append(T((X(48.8) + X(108.8)) / 2, y + 22, "60k", 11, "middle", mono=True))
    b.append(T((X(108.8) + x1) / 2, y + 22, "buffer", 11, "middle", mono=True))
    b.append(L(X(48.8), y + h, X(48.8), y + h + 18, 0.6)); b.append(T(X(48.8), y + h + 32, t["start"], 11.5, "middle"))
    b.append(L(X(108.8), y + h, X(108.8), y + h + 48, 0.6)); b.append(T(X(108.8), y + h + 62, t["th"], 11.5, "end"))
    b.append(T(x1, y + h + 78, t["buf"], 11, "end", op=0.7))
    yy = 196
    rows = [(GREEN, t["held"]), (BLUE, t["swap"]), (AMBER, t["f1"]), (GRAY, t["f2"]), (RED, t["f3"])]
    for i, (c, s) in enumerate(rows):
        b.append(R(20, yy + i * 28, 6, 20, c, 0.9, rx=2)); b.append(T(34, yy + i * 28 + 14, s, 12))
    b.append(T(20, yy + 5 * 28 + 18, t["ex"], 11, op=0.7, mono=False))
    return svg(W, yy + 5 * 28 + 30, t["title"], b)

# ---------- Figure 3: harness matrix ----------
MX = {
 "cn": dict(title="同一类机制，五家 harness 的默认做法", cols=["Shell 命令超时", "子 agent", "自动压缩"],
   legend=[(GREEN, "默认后台，完成后通知"), (AMBER, "部分后台或靠轮询"), (GRAY, "阻塞、结束命令或前台压缩")],
   rows=[("OpenCode 2.3.1", [(GREEN, "转后台，跑完通知", "默认 120 s"), (GREEN, "总在后台", "idle 时汇报"), (GREEN, "提前 60k 后台写摘要", "到阈值直接换上")]),
         ("Claude Code 2.1.327", [(GREEN, "转后台，默认 2 分钟", "sleep 开头的除外"), (GREEN, "默认后台", "fork mode，可关"), (AMBER, "到上下文上限才压", "另有空闲约 1 小时预压")]),
         ("Codex CLI 0.169.1", [(AMBER, "先交回会话 ID", "模型用 write_stdin 轮询"), (AMBER, "按需 spawn", "主线程等结果汇总"), (GRAY, "按模型默认阈值", "async_compaction 未开")]),
         ("Gemini CLI 0.68.0", [(GRAY, "300 s 无输出就杀", "后台要 is_background"), (GRAY, "作为工具调用", "等它返回"), (GRAY, "用到 50% 就压", "前台执行")]),
         ("Qwen Code 0.28.0", [(GRAY, "120 s 超时结束", "后台要 is_background"), (GREEN, "默认后台", "完成后通知"), (GRAY, "约 85% 触发", "前台执行")])],
   foot="依据各家官方文档、发布说明和本机安装包里的默认值，见文末参考来源。"),
 "en": dict(title="Same three mechanisms, five harnesses, default behavior", cols=["Shell command timeout", "Subagents", "Auto-compaction"],
   legend=[(GREEN, "background by default, notifies"), (AMBER, "partly background or polled"), (GRAY, "blocks, kills, or compacts inline")],
   rows=[("OpenCode 2.3.1", [(GREEN, "moves to background", "120 s default"), (GREEN, "always background", "reports when idle"), (GREEN, "summary 60k early", "swapped in at threshold")]),
         ("Claude Code 2.1.327", [(GREEN, "moves to background", "except sleep-first"), (GREEN, "background default", "fork mode, can turn off"), (AMBER, "at the context limit", "plus idle compaction")]),
         ("Codex CLI 0.169.1", [(AMBER, "returns a session ID", "model polls write_stdin"), (AMBER, "spawn on request", "main thread waits"), (GRAY, "model default limit", "async_compaction off")]),
         ("Gemini CLI 0.68.0", [(GRAY, "killed after 300 s quiet", "is_background to detach"), (GRAY, "called as a tool", "parent waits"), (GRAY, "at 50% of context", "inline")]),
         ("Qwen Code 0.28.0", [(GRAY, "ends at 120 s", "is_background to detach"), (GREEN, "background default", "notifies on finish"), (GRAY, "at about 85%", "inline")])],
   foot="Based on each project's docs, release notes, and defaults in the installed packages. Sources at the end."),
 "ja": dict(title="同じ 3 つの仕組み、5 つの harness の既定動作", cols=["シェルのタイムアウト", "サブエージェント", "自動圧縮"],
   legend=[(GREEN, "既定でバックグラウンド、完了を通知"), (AMBER, "一部バックグラウンド／ポーリング"), (GRAY, "待つ・終了させる・その場で圧縮")],
   rows=[("OpenCode 2.3.1", [(GREEN, "バックグラウンドへ移す", "既定 120 秒"), (GREEN, "常にバックグラウンド", "idle 時に報告"), (GREEN, "60k 手前で要約を先に", "しきい値で差し替え")]),
         ("Claude Code 2.1.327", [(GREEN, "バックグラウンドへ移す", "sleep で始まるものは除く"), (GREEN, "既定でバックグラウンド", "fork mode、オフ可"), (AMBER, "上限に達してから圧縮", "放置 1 時間で事前圧縮")]),
         ("Codex CLI 0.169.1", [(AMBER, "セッション ID を返す", "write_stdin でポーリング"), (AMBER, "依頼時に spawn", "メインが結果を待つ"), (GRAY, "モデル既定のしきい値", "async_compaction はオフ")]),
         ("Gemini CLI 0.68.0", [(GRAY, "出力なし 300 秒で終了", "is_background で分離"), (GRAY, "ツール呼び出し扱い", "戻るまで待つ"), (GRAY, "50% で圧縮", "その場で実行")]),
         ("Qwen Code 0.28.0", [(GRAY, "120 秒で終了", "is_background で分離"), (GREEN, "既定でバックグラウンド", "完了を通知"), (GRAY, "約 85% で圧縮", "その場で実行")])],
   foot="各プロジェクトの公式ドキュメント、リリースノート、インストールしたパッケージの既定値による。出典は末尾。"),
}

def fig_matrix(lang):
    t = MX[lang]; W = 640; lx = 10; cx = 146; cw = 160; gap = 2; rh = 44; y0 = 66
    b = [T(10, 24, t["title"], 15.5, bold=True, op=1)]
    for j, c in enumerate(t["cols"]):
        b.append(T(cx + j * (cw + gap) + cw / 2, 54, c, 12.5, "middle", bold=True, op=0.85))
    for i, (name, cells) in enumerate(t["rows"]):
        y = y0 + i * (rh + gap)
        b.append(T(lx, y + 26, name, 12, bold=True, op=1))
        for j, (col, l1, l2) in enumerate(cells):
            x = cx + j * (cw + gap)
            b.append(R(x, y, cw, rh, col, 0.18)); b.append(R(x, y, 5, rh, col, 0.9, rx=2))
            b.append(T(x + 12, y + 18, l1, 11.5, op=1)); b.append(T(x + 12, y + 35, l2, 10.5, op=0.75))
    y = y0 + 5 * (rh + gap) + 12
    x = 10
    for col, s in t["legend"]:
        b.append(R(x, y - 10, 12, 12, col, 0.7, rx=2)); b.append(T(x + 18, y, s, 11, op=0.8)); x += 18 + len(s) * (11 if lang != "en" else 6.2) + 22
    b.append(T(10, y + 22, t["foot"], 11, op=0.65))
    return svg(W, y + 34, t["title"], b)

for lang in ("cn", "en", "ja"):
    for name, f in (("timeline", fig_timeline), ("compaction", fig_compaction), ("matrix", fig_matrix)):
        open(os.path.join(OUT, f"{name}-{lang}.svg"), "w").write(f(lang))
print("ok")
