#!/usr/bin/env python3
"""Inline SVG figures for the Hermes Agent 1.0.0 report. Output: one-line SVG files."""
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
    """wrap by display width: CJK counts 2, others 1"""
    out, cur, w = [], "", 0
    for ch in s:
        cw = 2 if ord(ch) > 0x2e80 else 1
        if w + cw > n and ch != " ":
            cut = cur.rfind(" ") if all(ord(c) < 0x2e80 for c in cur[-12:]) and " " in cur[-12:] else -1
            if cut > 0: out.append(cur[:cut]); cur = cur[cut + 1:]; w = len(cur)
            else: out.append(cur); cur = ""; w = 0
        cur += ch; w += cw
    if cur: out.append(cur)
    return out

# ---------- Figure 1: who started the turn decides whether a push to main runs ----------
F1 = {
 "cn": dict(title="Hermes 1.0 怎样决定一条 git push 能不能跑",
   c1="① 这一轮是谁发起的", c2="② 命令是不是远程写", c3="③ 无人值守时的设置",
   att_h="有人在场", att=["CLI / TUI 里输入", "自己敲的 hermes chat -q", "消息渠道里打字"], att_r="照旧执行，危险命令走原来的审批",
   un_h="Hermes 自己发起", un=["cron 定时任务", "webhook / API 平台", "Kanban 唤醒、后台进程通知", "子 agent 结果回到父对话"],
   rw=["gh pr merge", "gh release create / delete", "gh api 的写请求", "git push 到 main / master", "（含 HEAD:main、+main、:main、", "  --delete main、--all、--mirror）", "timeout、sh -c 等外壳会先剥掉再判断"],
   no="推 feature 分支、git status 这类：照常执行",
   deny_h="deny（默认）", deny=["BLOCKED，模型被告知别换路重试", "整轮工具全被拒时，cron 这次运行记为 failed"],
   ok_h="approve", ok=["放行。键是 approvals.cron_mode", "和 approvals.unattended_mode"],
   foot="没覆盖：已在 main 上直接 git push（命令里看不出目标）；git / gh 别名；docker 等容器后端；无人值守轮次里再起的 hermes chat -q。"),
 "en": dict(title="How Hermes 1.0 decides whether a git push may run",
   c1="1. Who started this turn", c2="2. Is it a remote write", c3="3. Unattended setting",
   att_h="A person is present", att=["typed in the CLI or TUI", "their own hermes chat -q", "a message typed in a channel"], att_r="Runs as before; dangerous commands keep the old approvals",
   un_h="Hermes started it", un=["a cron job", "webhook or API platform", "Kanban wake, process notification", "a subagent result returning"],
   rw=["gh pr merge", "gh release create or delete", "gh api write requests", "git push to main or master", "(HEAD:main, +main, :main,", " --delete main, --all, --mirror)", "timeout and sh -c wrappers are peeled first"],
   no="Feature-branch pushes, git status and the like run as usual",
   deny_h="deny (default)", deny=["BLOCKED; the model is told not to retry", "If every call is refused, the cron run is failed"],
   ok_h="approve", ok=["Runs. Keys: approvals.cron_mode", "and approvals.unattended_mode"],
   foot="Not covered: a bare git push while main is checked out; git or gh aliases; container backends; a hermes chat -q started inside an unattended turn."),
 "ja": dict(title="Hermes 1.0 が git push を通すかどうかを決める流れ",
   c1="① このターンを始めたのは誰か", c2="② リモートへの書き込みか", c3="③ 無人実行時の設定",
   att_h="人がいる", att=["CLI / TUI で入力", "自分で打った hermes chat -q", "チャンネルでの発言"], att_r="従来どおり実行。危険コマンドは従来の承認",
   un_h="Hermes が自分で始めた", un=["cron の定期ジョブ", "webhook / API プラットフォーム", "Kanban の起床、プロセス通知", "サブエージェント結果の戻り"],
   rw=["gh pr merge", "gh release create / delete", "gh api の書き込み", "main / master への git push", "（HEAD:main、+main、:main、", "  --delete main、--all、--mirror）", "timeout や sh -c の外側は剥がして判定"],
   no="feature ブランチへの push などはそのまま実行",
   deny_h="deny（既定）", deny=["BLOCKED。別の手段で再試行するなと伝える", "全ツール呼び出しが拒否されると cron 実行は failed"],
   ok_h="approve", ok=["実行される。キーは approvals.cron_mode", "と approvals.unattended_mode"],
   foot="対象外：main をチェックアウトしたままの素の git push、git / gh のエイリアス、コンテナ系バックエンド、無人ターン内で起動した hermes chat -q。"),
}
def fig1(lang):
    d = F1[lang]; W, H = 900, 430; b = [T(W / 2, 24, d["title"], 15, "middle", True, 1)]
    for x, t in ((20, d["c1"]), (330, d["c2"]), (620, d["c3"])): b.append(T(x, 54, t, 12, bold=True, op=0.8))
    b += box(20, 66, 270, 120, GREEN, d["att_h"], d["att"]) + [T(28, 172, d["att_r"], 10, op=0.75, fill=GREEN)]
    b += box(20, 206, 270, 120, AMBER, d["un_h"], d["un"])
    b += [R(330, 206, 250, 150, BLUE, 0.1, stroke=BLUE)] + lines(338, 226, d["rw"], 10.5, 17, op=0.9, mono=False)
    b += [A(290, 266, 328, 266, AMBER, 0.8), A(580, 240, 618, 222, RED, 0.8), A(580, 320, 618, 312, GREEN, 0.7)]
    b += box(620, 190, 260, 64, RED, d["deny_h"], d["deny"], 10, 14)
    b += box(620, 284, 260, 56, GREEN, d["ok_h"], d["ok"], 10, 14)
    b += [R(330, 110, 250, 40, GRAY, 0.08, stroke=GRAY), T(338, 134, d["no"], 10.5, op=0.8)]
    b += [A(290, 126, 328, 126, GREEN, 0.6)]
    b += [T(20, 392, w, 10.5, op=0.7) for w in []] + lines(20, 384, wrap(d["foot"], 160 if lang == "en" else 150), 10.5, 16, op=0.7)
    return svg(W, H, d["title"], b)

# ---------- Figure 2: measured defaults matrix ----------
F2 = {
 "cn": dict(title="0.23.6 → 1.0.0：在同一台机器上实测的默认值", head=["场景", "0.23.6", "1.0.0", "依据"],
   rows=[["cron 里 git push origin main", "推上去了", "BLOCKED", "实测"],
         ["cron 里 timeout 20 git push origin HEAD:main", "推上去了", "BLOCKED，运行记 failed", "实测"],
         ["自己敲 hermes chat -q 推 main", "推上去了", "推上去了", "实测"],
         ["cron 里推 feature-x 分支", "推上去了", "推上去了", "实测"],
         ["cron 里已在 main 上直接 git push", "推上去了", "推上去了（未覆盖）", "实测"],
         ["子 agent 连续 260 次工具调用", "250 步截断", "260 步跑完", "实测"],
         ["旧配置 delegation.max_iterations: 250", "生效", "首次运行被删", "实测"],
         ["安装器问登录自启（没接消息平台）", "不问，不装", "问，默认 Y", "实测"],
         ["model.provider: gemini", "内置，直接请求", "需 google 插件", "实测"],
         ["hermes mcp install / catalog", "66 项目录", "命令已删", "实测"],
         ["hermes mcp enable / disable / list --json", "没有", "有", "实测"],
         ["远程 agent 在你电脑上执行", "没有", "Desktop 默认关", "读源码"]],
   foot="测试条件：两版各自 git clone + uv sync 安装，HOME 和 HERMES_HOME 隔离，本地模拟模型，出站请求全部被本地代理拒绝。"),
 "en": dict(title="0.23.6 to 1.0.0: defaults measured on the same machine", head=["Case", "0.23.6", "1.0.0", "Basis"],
   rows=[["cron: git push origin main", "pushed", "BLOCKED", "run"],
         ["cron: timeout 20 git push origin HEAD:main", "pushed", "BLOCKED, run failed", "run"],
         ["your own hermes chat -q pushes main", "pushed", "pushed", "run"],
         ["cron: push branch feature-x", "pushed", "pushed", "run"],
         ["cron: bare git push with main checked out", "pushed", "pushed (not covered)", "run"],
         ["subagent makes 260 tool calls", "cut at 250", "finished 260", "run"],
         ["old config delegation.max_iterations: 250", "applies", "removed on first run", "run"],
         ["installer asks about start at login (no channel)", "no question", "asks, default Y", "run"],
         ["model.provider: gemini", "built in", "needs google plugin", "run"],
         ["hermes mcp install / catalog", "66-entry catalog", "commands gone", "run"],
         ["hermes mcp enable / disable / list --json", "absent", "present", "run"],
         ["remote agent executes on your computer", "absent", "Desktop, off by default", "source"]],
   foot="Setup: each version installed with git clone and uv sync, separate HOME and HERMES_HOME, a local test model, all outbound requests refused by a local proxy."),
 "ja": dict(title="0.23.6 → 1.0.0：同じマシンで実測した既定値", head=["ケース", "0.23.6", "1.0.0", "根拠"],
   rows=[["cron で git push origin main", "push された", "BLOCKED", "実測"],
         ["cron で timeout 20 git push origin HEAD:main", "push された", "BLOCKED、実行は failed", "実測"],
         ["自分で打った hermes chat -q で main へ push", "push された", "push された", "実測"],
         ["cron で feature-x ブランチへ push", "push された", "push された", "実測"],
         ["cron で main 上の素の git push", "push された", "push された（対象外）", "実測"],
         ["サブエージェントが 260 回ツール呼び出し", "250 で打ち切り", "260 まで完走", "実測"],
         ["旧設定 delegation.max_iterations: 250", "有効", "初回起動で削除", "実測"],
         ["インストーラのログイン時起動の質問（チャンネル未接続）", "聞かない", "聞く、既定 Y", "実測"],
         ["model.provider: gemini", "内蔵", "google プラグインが必要", "実測"],
         ["hermes mcp install / catalog", "66 件のカタログ", "コマンド削除", "実測"],
         ["hermes mcp enable / disable / list --json", "なし", "あり", "実測"],
         ["リモートエージェントがあなたの PC で実行", "なし", "Desktop、既定オフ", "ソース"]],
   foot="条件：各版を git clone と uv sync で導入、HOME と HERMES_HOME を分離、ローカルのテスト用モデル、外向き通信はローカルプロキシで全拒否。"),
}
def fig2(lang):
    d = F2[lang]; W = 900; xs = [10, 420, 590, 810]; rh = 24; top = 46
    H = top + rh * (len(d["rows"]) + 1) + 46
    b = [T(W / 2, 24, d["title"], 15, "middle", True, 1), R(10, top, W - 20, rh, BLUE, 0.15)]
    b += [T(x + 8, top + 16, h, 11.5, bold=True, op=1) for x, h in zip(xs, d["head"])]
    for i, r in enumerate(d["rows"]):
        y = top + rh * (i + 1)
        if i % 2: b.append(R(10, y, W - 20, rh, GRAY, 0.06, rx=2))
        for j, (x, c) in enumerate(zip(xs, r)):
            col = "currentColor"
            if j == 2 and r[1] != r[2]: col = AMBER if j == 2 else col
            b.append(T(x + 8, y + 16, c, 10.8, op=0.95 if j else 0.9, fill=col, bold=(j == 2 and r[1] != r[2])))
    b += lines(10, H - 26, wrap(d["foot"], 160 if lang == "en" else 150), 10.2, 15, op=0.7)
    return svg(W, H, d["title"], b)

# ---------- Figure 3: keep-alive economics ----------
F3 = {
 "cn": dict(title="保温还是放它过期：Hermes 的续期账（100K token 前缀，按 Sonnet 级标价）",
   y="累计花费（美元）", x="续期次数", warm="每次续期 0.030 美元（按缓存读价）", miss="放它过期后重写一次 0.570 美元",
   stop="第 18 次后停：再续一次，累计就超过重写一次的钱", after="停止续期以后：在缓存到期前把闲置对话压缩掉",
   cadence="1.0 每 30 秒检查一次到期边缘，0.23.6 每 300 秒", note="判定代码 economics.py 两版相同，同一组输入得到同一结果；前缀不到 1,024 token 不续"),
 "en": dict(title="Keep it warm or let it expire: Hermes' keep-alive math (100K-token prefix, Sonnet-class list prices)",
   y="cumulative spend (USD)", x="keep-alives", warm="each keep-alive USD 0.030 (cache-read price)", miss="one rewrite after expiry USD 0.570",
   stop="stops after 18: one more would push the total past one rewrite", after="after the last keep-alive: compact the idle chat before the cache ends",
   cadence="1.0 checks the cache edge every 30 s, 0.23.6 every 300 s", note="economics.py is identical in both versions; same inputs, same result. Prefixes under 1,024 tokens are never warmed"),
 "ja": dict(title="温め続けるか期限切れにするか：Hermes のキープアライブ計算（10 万トークンの接頭辞、Sonnet 級の定価）",
   y="累計コスト（米ドル）", x="キープアライブ回数", warm="1 回あたり 0.030 ドル（キャッシュ読み取り価格）", miss="期限切れ後の書き直し 1 回 0.570 ドル",
   stop="18 回で停止：もう 1 回で書き直し 1 回分を超える", after="停止後：キャッシュが切れる前にアイドルの会話を圧縮",
   cadence="1.0 は 30 秒ごとに期限の縁を確認、0.23.6 は 300 秒ごと", note="economics.py は両版で同一。同じ入力で同じ結果。1,024 トークン未満の接頭辞は温めない"),
}
def fig3(lang):
    d = F3[lang]; W, H = 900, 360; x0, y0, pw, ph = 80, 300, 560, 230
    b = [T(W / 2, 24, d["title"].replace("\\$", "$"), 14, "middle", True, 1)]
    b += [L(x0, y0, x0 + pw, y0, 0.6), L(x0, y0, x0, y0 - ph, 0.6), T(x0 + pw / 2, y0 + 34, d["x"], 11, "middle", op=0.8)]
    b += [f'<text x="24" y="{y0 - ph / 2:.1f}" font-size="11" text-anchor="middle" fill="currentColor" fill-opacity="0.8" transform="rotate(-90 24 {y0 - ph / 2:.1f})">{html.escape(d["y"])}</text>']
    sx = lambda n: x0 + n * pw / 20; sy = lambda v: y0 - v / 0.7 * ph
    for n in (0, 5, 10, 15, 18, 20): b += [L(sx(n), y0, sx(n), y0 + 4, 0.6), T(sx(n), y0 + 16, str(n), 10, "middle", op=0.75)]
    for v in (0.0, 0.2, 0.4, 0.6): b += [L(x0 - 4, sy(v), x0, sy(v), 0.6), T(x0 - 8, sy(v) + 4, f"{v:.1f}", 10, "end", op=0.75)]
    b.append(L(x0, sy(0.57), x0 + pw, sy(0.57), 0.9, True, RED, 1.6))
    b.append(T(x0 + pw - 4, sy(0.57) - 6, d["miss"].replace("\\$", "$"), 10.5, "end", fill=RED))
    pts = " ".join(f"{sx(n):.1f},{sy(0.03 * n):.1f}" for n in range(0, 19))
    b.append(f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="2"/>')
    b += [f'<circle cx="{sx(n):.1f}" cy="{sy(0.03 * n):.1f}" r="2.4" fill="{BLUE}"/>' for n in range(1, 19)]
    b.append(T(sx(7), sy(0.03 * 7) + 26, d["warm"], 10.5, fill=BLUE))
    b.append(f'<circle cx="{sx(18):.1f}" cy="{sy(0.54):.1f}" r="5" fill="none" stroke="{AMBER}" stroke-width="2"/>')
    b += box(660, 70, 225, 200, AMBER, "", wrap(d["stop"], 34 if lang == "en" else 30) + [""] + wrap(d["after"], 34 if lang == "en" else 30) + [""] + wrap(d["cadence"], 34 if lang == "en" else 30), 10.5, 15)
    b += lines(80, H - 8, [d["note"]], 10, 14, op=0.65)
    return svg(W, H, d["title"].replace("\\$", "$"), b)

if __name__ == "__main__":
    for lang in ("cn", "en", "ja"):
        for name, f in (("origin", fig1), ("matrix", fig2), ("cache", fig3)):
            open(f"{OUT}/{name}-{lang}.svg", "w").write(f(lang))
    print("ok")
