#!/usr/bin/env python3
"""Inline SVG figures (cn/en/ja) for the OpenCode 2.4 automations report. Output: one-line SVG files."""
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

# ---------- Figure 1: automation lifecycle ----------
F1 = {
 "cn": dict(title="一条 automation 从创建到每次运行（OpenCode 2.4.1 实测）",
   cols=["触发", "动作", "创建时授权", "每次运行"],
   c1=["at：某个时间点一次", "every：间隔，最短 1 分钟", "cron：五段 cron + tz", "event：MCP server 推送"],
   c2=["prompt：发给会话，用模型", "code：Code Mode 脚本，", "  不用模型", "shell：固定命令，不用模型"],
   c3=["shell 规则 ask：弹一次", "  「Allow once」，以后不再问", "shell 规则 deny：拒绝创建", "HTTP 建 shell 要 sessionID"],
   c4=["记 runCount / lastOutcome", "  / lastOutput", "事件内容附在 prompt 后，", "  标注为不可信数据"],
   gov="之后怎么管", g=[("改成 shell deny", "已建的 shell automation 照常每分钟运行，只挡新建", RED),
                     ("automations: false", "列表为空、不再触发，新建返回 403；记录仍在库里", AMBER),
                     ("删掉 false 重启", "有的条目停在过去的 nextDueAt，pause 再 resume 一次才恢复", PURPLE)],
   foot="授权只在创建那一刻检查。要停掉一条已经批准的 shell automation，得 pause 或 delete 它本身。"),
 "en": dict(title="One automation, from creation to each run (tested on OpenCode 2.4.1)",
   cols=["Trigger", "Action", "Authorized at creation", "Each run"],
   c1=["at: one point in time", "every: interval, min 1 minute", "cron: 5-field cron + tz", "event: MCP server push"],
   c2=["prompt: sent to a session,", "  uses the model", "code: Code Mode, no model", "shell: fixed cmd, no model"],
   c3=["shell rule ask: one", "  \u201cAllow once\u201d, never again", "shell rule deny: create fails", "HTTP: shell needs sessionID"],
   c4=["records runCount /", "  lastOutcome / lastOutput", "event payload appended,", "  marked as untrusted data"],
   gov="Managing it later", g=[("switch to shell deny", "existing shell automations keep firing every minute; only new ones are blocked", RED),
                     ("automations: false", "list is empty, nothing fires, create returns 403; rows stay in the DB", AMBER),
                     ("remove false, restart", "some rows stay at a past nextDueAt until paused and resumed once", PURPLE)],
   foot="Authorization is checked only at creation. To stop an approved shell automation, pause or delete that automation."),
 "ja": dict(title="automation の作成から毎回の実行まで（OpenCode 2.4.1 で検証）",
   cols=["トリガー", "アクション", "作成時の許可", "毎回の実行"],
   c1=["at：ある時刻に 1 回", "every：間隔、最短 1 分", "cron：5 フィールド + tz", "event：MCP server のプッシュ"],
   c2=["prompt：セッションへ送る、", "  モデルを使う", "code：Code Mode、モデルなし", "shell：固定コマンド、モデルなし"],
   c3=["shell ルールが ask：一度だけ", "  「Allow once」、以後は聞かない", "shell ルールが deny：作成拒否", "HTTP の shell は sessionID 必須"],
   c4=["runCount / lastOutcome /", "  lastOutput を記録", "イベント内容は prompt の後ろ、", "  信頼できないデータと明記"],
   gov="後からの管理", g=[("shell を deny に変更", "作成済みの shell automation は毎分動き続ける。止まるのは新規作成だけ", RED),
                     ("automations: false", "一覧は空、発火せず、作成は 403。行は DB に残る", AMBER),
                     ("false を消して再起動", "過去の nextDueAt で止まる行があり、pause→resume で復帰", PURPLE)],
   foot="許可を確認するのは作成時だけ。承認済みの shell automation を止めるには、その automation 自体を pause か delete する。"),
}

def fig_lifecycle(lang):
    t = F1[lang]; W = 680; H = 352
    b = [T(10, 24, t["title"], 15, bold=True, op=1)]
    cw, gap, x0, y0 = 152, 14, 10, 44
    colors = [BLUE, GREEN, AMBER, GRAY]
    for i, (name, items) in enumerate(zip(t["cols"], [t["c1"], t["c2"], t["c3"], t["c4"]])):
        x = x0 + i * (cw + gap)
        b += [R(x, y0, cw, 112, colors[i], 0.12, stroke=colors[i]), T(x + 8, y0 + 18, name, 12.5, bold=True, op=1)]
        b += lines(x + 8, y0 + 38, items, 10.5, 17, op=0.85)
        if i < 3: b.append(A(x + cw + 1, y0 + 56, x + cw + gap - 1, y0 + 56, op=0.7))
    y = 186
    b.append(T(10, y, t["gov"], 13, bold=True, op=1))
    for j, (k, v, c) in enumerate(t["g"]):
        yy = y + 14 + j * 40
        b += [R(10, yy, 660, 32, c, 0.1, stroke=c), T(20, yy + 20, k, 11.5, bold=True, mono=True, op=1), T(200, yy + 20, v, 11, op=0.9)]
    b.append(T(10, 340, t["foot"], 10.5, op=0.65))
    return svg(W, H, t["title"], b)

# ---------- Figure 2: MCP protocol negotiation ----------
F2 = {
 "cn": dict(title="同一个 stdio MCP server，各家客户端第一句话说什么（实测）",
   rows=[("OpenCode 未设 protocol", ["server/discover 2026-07-28", "不支持 → initialize 2025-11-25"], BLUE, "默认就探测；不回 -32601 的老 server 会多等约 6 秒"),
         ("OpenCode protocol: legacy", ["initialize 2025-11-25"], GRAY, "只在 mcp.servers 写法下生效；v1 扁平写法会被忽略"),
         ("OpenCode protocol: 2026-07-28", ["server/discover 2026-07-28", "不支持 → 连接失败"], RED, "pin 模式不回退"),
         ("Claude Code 2.1.331", ["server/discover 2026-07-28", "不支持 → initialize 2025-11-25"], PURPLE, "不声明 events 扩展"),
         ("Codex 0.172.0", ["initialize 2025-06-18"], GREEN, "会话里真实连接"),
         ("Gemini CLI 0.71.1 / Qwen Code 0.28.4", ["initialize 2025-11-25"], AMBER, "mcp list 健康检查的握手")],
   foot="OpenCode 在两种握手里都声明了 io.modelcontextprotocol/events 扩展。官方 MCP 文档页仍写「legacy 为默认」，和 2.4.0 release notes 及实测不一致。"),
 "en": dict(title="Same stdio MCP server: the first thing each client says (tested)",
   rows=[("OpenCode, no protocol set", ["server/discover 2026-07-28", "else → initialize 2025-11-25"], BLUE, "probes by default; silent servers cost ~6 s"),
         ("OpenCode protocol: legacy", ["initialize 2025-11-25"], GRAY, "ignored in the v1 flat config form"),
         ("OpenCode protocol: 2026-07-28", ["server/discover 2026-07-28", "else → connection fails"], RED, "pin mode, no fallback"),
         ("Claude Code 2.1.331", ["server/discover 2026-07-28", "else → initialize 2025-11-25"], PURPLE, "no events extension declared"),
         ("Codex 0.172.0", ["initialize 2025-06-18"], GREEN, "real connection inside a session"),
         ("Gemini CLI 0.71.1 / Qwen Code 0.28.4", ["initialize 2025-11-25"], AMBER, "from the mcp list health check")],
   foot="OpenCode declares the io.modelcontextprotocol/events extension in both handshakes. The MCP docs page still says legacy is the default, which disagrees with the 2.4.0 release notes and with what we saw."),
 "ja": dict(title="同じ stdio MCP server に、各クライアントが最初に送るもの（実測）",
   rows=[("OpenCode protocol 未設定", ["server/discover 2026-07-28", "非対応 → initialize 2025-11-25"], BLUE, "既定で探る。応答しない server は約 6 秒待つ"),
         ("OpenCode protocol: legacy", ["initialize 2025-11-25"], GRAY, "mcp.servers 形式でだけ効く。v1 のフラット形式では無視"),
         ("OpenCode protocol: 2026-07-28", ["server/discover 2026-07-28", "非対応 → 接続失敗"], RED, "pin モード、フォールバックなし"),
         ("Claude Code 2.1.331", ["server/discover 2026-07-28", "非対応 → initialize 2025-11-25"], PURPLE, "events 拡張は宣言しない"),
         ("Codex 0.172.0", ["initialize 2025-06-18"], GREEN, "セッション内の実接続"),
         ("Gemini CLI 0.71.1 / Qwen Code 0.28.4", ["initialize 2025-11-25"], AMBER, "mcp list のヘルスチェック")],
   foot="OpenCode はどちらのハンドシェイクでも io.modelcontextprotocol/events 拡張を宣言する。MCP の公式ドキュメントは今も「legacy が既定」と書いており、2.4.0 のリリースノートや実測と食い違う。"),
}

def fig_handshake(lang):
    t = F2[lang]; W = 680; rh = 46; H = 52 + rh * len(t["rows"]) + 40
    b = [T(10, 24, t["title"], 15, bold=True, op=1)]
    for i, (name, steps, c, note) in enumerate(t["rows"]):
        y = 40 + i * rh
        b += [R(10, y, 660, rh - 6, c, 0.08, stroke=c), T(18, y + 17, name, 11.5, bold=True, op=1), T(18, y + 33, note, 10, op=0.65)]
        x = 292
        for j, s in enumerate(steps):
            w = 180
            b += [R(x, y + 7, w, 26, c, 0.22 if j == 0 else 0.12), T(x + w / 2, y + 24, s, 9.5, "middle", mono=True, op=0.95)]
            if j < len(steps) - 1: b.append(A(x + w + 1, y + 20, x + w + 9, y + 20, op=0.7))
            x += w + 10
    yb = 40 + rh * len(t["rows"]) + 10
    import re
    parts = [p for p in re.split(r"(?<=。)|(?<=\.)\s+", t["foot"]) if p]
    b += lines(10, yb, parts, 10.5, 14, op=0.65)
    return svg(W, yb + 14 * len(parts), t["title"], b)

# ---------- Figure 3: MCP event push timeline ----------
F3 = {
 "cn": dict(title="一次 MCP 事件推送，从订阅到写进文件（实测时间线，北京时间）",
   left="MCP server（stdio）", right="OpenCode 2.4.1", sess="会话 / 模型",
   ev=[("14:51:19", "→", "events/list", "建 automation 时先查事件类型"),
       ("14:51:19", "←", "ticket.created  delivery=push", ""),
       ("14:51:19", "→", "events/stream {name, cursor: null}", "每个订阅一条长请求"),
       ("14:51:19", "←", "notifications/events/active  heartbeatMs 30000", "订阅生效"),
       ("14:51:44", "←", "notifications/events/heartbeat", "没事也要定时发"),
       ("14:51:46", "←", "notifications/events/event  {ticket: T-1}", "触发 automation"),
       ("14:51:46", "⇢", "prompt + 「External MCP event (untrusted data)」", "发进创建它的会话"),
       ("14:51:58", "⇢", "模型把 T-1 写进 tickets.md", "")],
   foot="事件内容作为附在 prompt 后面的数据交给模型，并明确标成「不是用户指令」。是否照做仍取决于模型和权限规则。"),
 "en": dict(title="One MCP event push, from subscription to a file write (tested, UTC+8)",
   left="MCP server (stdio)", right="OpenCode 2.4.1", sess="session / model",
   ev=[("14:51:19", "→", "events/list", "looked up when the automation is created"),
       ("14:51:19", "←", "ticket.created  delivery=push", ""),
       ("14:51:19", "→", "events/stream {name, cursor: null}", "one long-lived request per subscription"),
       ("14:51:19", "←", "notifications/events/active  heartbeatMs 30000", "subscription confirmed"),
       ("14:51:44", "←", "notifications/events/heartbeat", "sent even when idle"),
       ("14:51:46", "←", "notifications/events/event  {ticket: T-1}", "fires the automation"),
       ("14:51:46", "⇢", "prompt + \u201cExternal MCP event (untrusted data)\u201d", "sent to the creating session"),
       ("14:51:58", "⇢", "model appends T-1 to tickets.md", "")],
   foot="The payload reaches the model as data appended after the prompt and explicitly labeled as not user instructions. Whether the model acts on it still depends on the model and the permission rules."),
 "ja": dict(title="MCP イベント 1 件のプッシュ：購読からファイル書き込みまで（実測、UTC+8）",
   left="MCP server（stdio）", right="OpenCode 2.4.1", sess="セッション / モデル",
   ev=[("14:51:19", "→", "events/list", "automation 作成時にイベント型を確認"),
       ("14:51:19", "←", "ticket.created  delivery=push", ""),
       ("14:51:19", "→", "events/stream {name, cursor: null}", "購読ごとに長寿命リクエスト 1 本"),
       ("14:51:19", "←", "notifications/events/active  heartbeatMs 30000", "購読が有効に"),
       ("14:51:44", "←", "notifications/events/heartbeat", "何もなくても定期送信"),
       ("14:51:46", "←", "notifications/events/event  {ticket: T-1}", "automation が発火"),
       ("14:51:46", "⇢", "prompt +「External MCP event (untrusted data)」", "作成したセッションへ"),
       ("14:51:58", "⇢", "モデルが T-1 を tickets.md に追記", "")],
   foot="イベント内容は prompt の後ろに付いたデータとしてモデルに渡り、「ユーザーの指示ではない」と明記される。従うかどうかは結局モデルと権限ルールしだい。"),
}

def fig_events(lang):
    t = F3[lang]; W = 680; rh = 27; top = 64
    H = top + rh * len(t["ev"]) + 44
    b = [T(10, 24, t["title"], 15, bold=True, op=1), T(70, 50, t["left"], 11.5, bold=True, op=0.9), T(400, 50, t["right"] + " → " + t["sess"], 11.5, bold=True, op=0.9)]
    for i, (ts, d, msg, note) in enumerate(t["ev"]):
        y = top + i * rh
        c = BLUE if d == "→" else (GREEN if d == "←" else PURPLE)
        b += [T(10, y + 16, ts, 10.5, mono=True, op=0.7), R(70, y + 2, 360, 22, c, 0.14), T(78, y + 17, d + "  " + msg, 10.5, mono=all(ord(ch) < 0x2E80 for ch in msg), op=0.95)]
        if note: b.append(T(440, y + 17, note, 10.5, op=0.75))
    import re
    parts = [p for p in re.split(r"(?<=。)|(?<=\.)\s+", t["foot"]) if p]
    yb = top + rh * len(t["ev"]) + 14
    b += lines(10, yb, parts, 10.5, 14, op=0.65)
    return svg(W, yb + 14 * len(parts), t["title"], b)

# ---------- Figure 4: plugin auto-update timeline ----------
F4 = {
 "cn": dict(title="oc-ver-probe@^1.0.0 在本地 registry 上的更新过程（实测，北京时间）",
   reg="registry 发布", run="正在运行的版本",
   pubs=[("15:02", "1.0.0"), ("15:02:4x", "1.1.0、2.0.0"), ("15:05", "1.2.0（加载即抛错）")],
   runs=[("15:02:24", "1.0.0", GREEN, "首次安装"), ("15:02:59", "1.1.0", GREEN, "检查后自动装上并热加载，没重启"),
         ("15:03:14", "1.1.0", GRAY, "重启后仍是 1.1.0；2.0.0 不在 ^1 范围内"), ("15:05:34", "1.1.0", RED, "1.2.0 加载失败，保留 1.1.0")],
   pin="同时配置的 oc-ver-pinned@1.0.0 一直停在 1.0.0，但每次热加载它的 setup 也会再跑一遍。",
   foot="检查发生在启动时、每 24 小时一次，以及手动触发 check 时。失败的新版本会在插件列表里留下一条 status: failed。"),
 "en": dict(title="oc-ver-probe@^1.0.0 updating from a local registry (tested, UTC+8)",
   reg="published to registry", run="version running",
   pubs=[("15:02", "1.0.0"), ("15:02:4x", "1.1.0, 2.0.0"), ("15:05", "1.2.0 (throws on load)")],
   runs=[("15:02:24", "1.0.0", GREEN, "first install"), ("15:02:59", "1.1.0", GREEN, "installed after a check and hot-reloaded, no restart"),
         ("15:03:14", "1.1.0", GRAY, "still 1.1.0 after restart; 2.0.0 is outside ^1"), ("15:05:34", "1.1.0", RED, "1.2.0 fails to load, 1.1.0 kept")],
   pin="oc-ver-pinned@1.0.0, configured alongside, stays on 1.0.0, but its setup runs again on every hot reload.",
   foot="Checks happen at startup, every 24 hours, and when a check is triggered by hand. A failed new version leaves a status: failed row in the plugin list."),
 "ja": dict(title="oc-ver-probe@^1.0.0 がローカル registry から更新される流れ（実測、UTC+8）",
   reg="registry に公開", run="動いているバージョン",
   pubs=[("15:02", "1.0.0"), ("15:02:4x", "1.1.0、2.0.0"), ("15:05", "1.2.0（読み込み時に例外）")],
   runs=[("15:02:24", "1.0.0", GREEN, "初回インストール"), ("15:02:59", "1.1.0", GREEN, "チェック後に自動で入り、再起動なしでホットリロード"),
         ("15:03:14", "1.1.0", GRAY, "再起動後も 1.1.0。2.0.0 は ^1 の範囲外"), ("15:05:34", "1.1.0", RED, "1.2.0 の読み込みに失敗、1.1.0 を維持")],
   pin="一緒に設定した oc-ver-pinned@1.0.0 は 1.0.0 のまま。ただしホットリロードのたびに setup はもう一度走る。",
   foot="チェックは起動時、24 時間ごと、手動で check したとき。失敗した新バージョンはプラグイン一覧に status: failed の行を残す。"),
}

def fig_plugin(lang):
    t = F4[lang]; W = 680
    b = [T(10, 24, t["title"], 15, bold=True, op=1), T(10, 50, t["reg"], 11.5, bold=True, op=0.85)]
    x = 10
    for ts, v in t["pubs"]:
        w = 205
        b += [R(x, 58, w, 26, AMBER, 0.18), T(x + 8, 75, ts, 10.5, mono=True, op=0.7), T(x + 78, 75, v, 11, op=0.95)]
        x += w + 12
    b.append(T(10, 108, t["run"], 11.5, bold=True, op=0.85))
    for i, (ts, v, c, note) in enumerate(t["runs"]):
        y = 116 + i * 32
        b += [R(10, y, 660, 26, c, 0.12, stroke=c), T(18, y + 17, ts, 10.5, mono=True, op=0.7), T(92, y + 17, "v" + v, 11.5, bold=True, mono=True, op=1), T(160, y + 17, note, 11, op=0.9)]
    y = 116 + 4 * 32 + 14
    b.append(T(10, y, t["pin"], 10.5, op=0.8))
    import re
    parts = [p for p in re.split(r"(?<=。)|(?<=\.)\s+", t["foot"]) if p]
    b += lines(10, y + 18, parts, 10.5, 14, op=0.65)
    return svg(W, y + 18 + 14 * len(parts), t["title"], b)

# ---------- Figure 5: scheduling matrix ----------
F5 = {
 "cn": dict(title="六家 harness 的「无人值守」能力对照（2026-11-25）",
   heads=["", "OpenCode 2.4.1", "Claude Code 2.1.331", "Codex 0.172.0", "Gemini CLI 0.71.1", "Qwen Code 0.28.4", "Amp"],
   rows=[("定时", ["at/every/cron", "/loop + CronCreate", "App 里的 automation", "未见", "cron_create", "线程 schedule"]),
         ("事件触发", ["MCP Events 推送", "Channels 推进会话", "—", "—", "—", "事件订阅/webhook"]),
         ("跑在哪", ["本机后台服务", "开着的会话", "App 开着", "—", "开着的会话", "Amp 云端"]),
         ("最短间隔", ["1 分钟", "1 分钟", "按分钟", "—", "按 cron", "按 RRULE"]),
         ("循环过期", ["可设 expires", "30 天", "—", "—", "默认 7 天", "到暂停/删除"]),
         ("总开关", ["automations:false", "DISABLE_CRON=1", "App 设置", "—", "DISABLE_CRON=1", "暂停/删除"]),
         ("MCP 首次握手", ["探测 2026-07-28", "探测 2026-07-28", "2025-06-18", "2025-11-25", "2025-11-25", "未测"])],
   foot="Claude Code、Qwen Code 的环境变量分别是 CLAUDE_CODE_DISABLE_CRON、QWEN_CODE_DISABLE_CRON。Codex 的定时在 Codex App 里，CLI 本身没有管理命令。Amp 未登录，只按官方文档列出。"),
 "en": dict(title="Unattended runs across six harnesses (2026-11-25)",
   heads=["", "OpenCode 2.4.1", "Claude Code 2.1.331", "Codex 0.172.0", "Gemini CLI 0.71.1", "Qwen Code 0.28.4", "Amp"],
   rows=[("Schedule", ["at/every/cron", "/loop + CronCreate", "app automations", "none found", "cron_create", "thread schedule"]),
         ("Event trigger", ["MCP Events push", "Channels", "—", "—", "—", "subscriptions/webhook"]),
         ("Runs in", ["local service", "open session", "app running", "—", "open session", "Amp cloud"]),
         ("Min interval", ["1 minute", "1 minute", "minutes", "—", "per cron", "per RRULE"]),
         ("Recurring expiry", ["optional expires", "30 days", "—", "—", "7 days default", "until paused"]),
         ("Kill switch", ["automations:false", "DISABLE_CRON=1", "app settings", "—", "DISABLE_CRON=1", "pause/delete"]),
         ("First MCP message", ["probe 2026-07-28", "probe 2026-07-28", "2025-06-18", "2025-11-25", "2025-11-25", "not tested"])],
   foot="The variables are CLAUDE_CODE_DISABLE_CRON and QWEN_CODE_DISABLE_CRON. Codex schedules live in the Codex app; the CLI has no command to manage them. Amp was not signed in, so its column comes from the docs."),
 "ja": dict(title="6 つの harness の「無人実行」機能の比較（2026-11-25）",
   heads=["", "OpenCode 2.4.1", "Claude Code 2.1.331", "Codex 0.172.0", "Gemini CLI 0.71.1", "Qwen Code 0.28.4", "Amp"],
   rows=[("定期実行", ["at/every/cron", "/loop + CronCreate", "アプリの automation", "見当たらず", "cron_create", "スレッド schedule"]),
         ("イベント", ["MCP Events プッシュ", "Channels", "—", "—", "—", "購読/webhook"]),
         ("実行場所", ["ローカルの常駐サービス", "開いたセッション", "アプリ起動中", "—", "開いたセッション", "Amp クラウド"]),
         ("最短間隔", ["1 分", "1 分", "分単位", "—", "cron しだい", "RRULE しだい"]),
         ("繰り返しの期限", ["expires を任意設定", "30 日", "—", "—", "既定 7 日", "停止/削除まで"]),
         ("無効化", ["automations:false", "DISABLE_CRON=1", "アプリ設定", "—", "DISABLE_CRON=1", "停止/削除"]),
         ("MCP 最初の要求", ["2026-07-28 を探る", "2026-07-28 を探る", "2025-06-18", "2025-11-25", "2025-11-25", "未検証"])],
   foot="環境変数はそれぞれ CLAUDE_CODE_DISABLE_CRON と QWEN_CODE_DISABLE_CRON。Codex の定期実行は Codex アプリ側にあり、CLI には管理コマンドがない。Amp は未ログインのため公式ドキュメントから。"),
}

def fig_matrix(lang):
    t = F5[lang]; W = 680; c0 = 78; cw = (W - 10 - c0) / 6; rh = 30; top = 40
    b = [T(10, 24, t["title"], 15, bold=True, op=1)]
    for j, h in enumerate(t["heads"][1:]):
        x = 10 + c0 + j * cw
        b += [R(x + 1, top, cw - 2, 26, BLUE if j == 0 else GRAY, 0.22 if j == 0 else 0.12), T(x + cw / 2, top + 17, h, 9.5, "middle", bold=True, op=1)]
    for i, (name, cells) in enumerate(t["rows"]):
        y = top + 30 + i * rh
        b.append(T(12, y + 18, name, 10.5, bold=True, op=0.9))
        for j, c in enumerate(cells):
            x = 10 + c0 + j * cw
            dim = c in ("—", "未见", "none found", "見当たらず", "未测", "not tested", "未検証")
            b += [R(x + 1, y + 2, cw - 2, rh - 4, BLUE if j == 0 else GRAY, 0.10 if j == 0 else (0.03 if dim else 0.07)), T(x + cw / 2, y + 18, c, 9.5, "middle", op=0.5 if dim else 0.95)]
    import re
    parts = [p for p in re.split(r"(?<=。)|(?<=\.)\s+", t["foot"]) if p]
    yb = top + 30 + rh * len(t["rows"]) + 14
    b += lines(10, yb, parts, 10.5, 14, op=0.65)
    return svg(W, yb + 14 * len(parts), t["title"], b)

for lang in ("cn", "en", "ja"):
    for name, fn in [("lifecycle", fig_lifecycle), ("handshake", fig_handshake), ("events", fig_events), ("plugin", fig_plugin), ("matrix", fig_matrix)]:
        open(os.path.join(OUT, f"{name}-{lang}.svg"), "w").write(fn(lang))
print("ok")
