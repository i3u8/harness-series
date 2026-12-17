#!/usr/bin/env python3
"""Inline SVG figures for the Codex 0.177 report. Output: one-line SVG files."""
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

# ---------- Figure 1: how 0.177 checks -c ----------
C = {
 "cn": dict(title="0.177 怎么处理 -c / --config（0.174 全部放行）",
   a=("codex [exec] -c key=value", "命令行上每个 -c 先单独检查，不管写在子命令前还是后"),
   b=("冻结键表 legacy_fields", "0.175 时的配置键名单，以后加的新键不进表。逐段匹配，map 的 key 用 * 通配。app-server 子命令跳过检查"),
   ok=("在表里", "照旧当 TOML 覆盖 config.toml，优先级最高。不打印弃用警告"),
   ng=("不在表里", "Error: unknown configuration field `…` for -c/--config，退出码 1，模型请求一次都不发"),
   ex_ok="例：model、approval_policy、approvals_reviewer、sandbox_mode、shell_environment_policy.inherit、model_providers.<名字>.*",
   ex_ng="例：tui.max_conversation_width（0.175 新键）、sandbox_permissions（0.174 帮助里自己举的例子）、拼错的键",
   old="0.174：任何键都收下，不认识的静默忽略，退出码 0"),
 "en": dict(title="How 0.177 handles -c / --config (0.174 accepted everything)",
   a=("codex [exec] -c key=value", "Each -c is checked on its own, before or after the subcommand"),
   b=("Frozen key list (legacy_fields)", "Config key names as of 0.175. New keys are never added. Matched segment by segment, * stands for a map key. The app-server subcommand skips the check"),
   ok=("Key is on the list", "Applied as a TOML override on top of config.toml, as before. No deprecation warning is printed"),
   ng=("Key is not on the list", "Error: unknown configuration field `…` for -c/--config. Exit code 1, no model request is sent"),
   ex_ok="Examples: model, approval_policy, approvals_reviewer, sandbox_mode, shell_environment_policy.inherit, model_providers.<name>.*",
   ex_ng="Examples: tui.max_conversation_width (new in 0.175), sandbox_permissions (the example in 0.174's own help), typos",
   old="0.174: every key accepted, unknown keys silently ignored, exit code 0"),
 "ja": dict(title="0.177 の -c / --config の扱い（0.174 は何でも通した）",
   a=("codex [exec] -c key=value", "-c はサブコマンドの前後どちらに書いても一つずつ検査される"),
   b=("凍結キー表 legacy_fields", "0.175 時点の設定キー名の一覧で、新しいキーは追加されない。区切りごとに照合し、map のキーは * で受ける。app-server サブコマンドは検査しない"),
   ok=("表にある", "これまで通り TOML として config.toml を上書きする。非推奨の警告は出ない"),
   ng=("表にない", "Error: unknown configuration field `…` for -c/--config。終了コード 1、モデルへのリクエストは一度も送られない"),
   ex_ok="例：model、approval_policy、approvals_reviewer、sandbox_mode、shell_environment_policy.inherit、model_providers.<名前>.*",
   ex_ng="例：tui.max_conversation_width（0.175 の新キー）、sandbox_permissions（0.174 のヘルプ自身の例）、打ち間違い",
   old="0.174：どのキーも受け取り、知らないキーは黙って無視、終了コード 0"),
}
def fig_cfg(lang):
    d = C[lang]; b = [T(10, 24, d["title"], 15, bold=True, op=1)]
    p, h1 = node(10, 40, 360, BLUE, d["a"][0], d["a"][1], mono_head=True); b += p
    p, h2 = node(410, 40, 360, PURPLE, d["b"][0], d["b"][1]); b += p
    b.append(A(370, 40 + h1 / 2, 408, 40 + h1 / 2))
    y = 40 + max(h1, h2) + 30
    b.append(A(590, 40 + h2, 200, y - 2)); b.append(A(590, 40 + h2, 590, y - 2))
    p, h3 = node(10, y, 370, GREEN, d["ok"][0], [d["ok"][1], d["ex_ok"]]); b += p
    p, h4 = node(400, y, 370, RED, d["ng"][0], [d["ng"][1], d["ex_ng"]]); b += p
    y2 = y + max(h3, h4) + 16
    b.append(R(10, y2, 760, 26, AMBER, 0.14)); b.append(T(18, y2 + 17, d["old"], 11, op=0.9))
    return svg(780, int(y2 + 36), d["title"], b)

# ---------- Figure 2: default reviewer timeline ----------
V = {
 "cn": dict(title="approvals_reviewer 没写时，谁来批（内置 openai provider + workspace-write + on-request）",
   rows=[("0.174.0（12-04）", "user", "提权请求交给你；exec 里打 WARNING 后直接拒", GREEN),
         ("main 12-02 合入 #65236", "auto_review", "alpha 版（如 0.176.0-alpha.22）默认交给审查子 agent，exec 里不再打 WARNING", AMBER),
         ("main 12-08 合入 #66480", "user", "改回默认交给你。两个 PR 都进了 0.175.0，正式版没有发过 auto_review 默认", GREEN),
         ("0.175.0 / 0.176.x / 0.177.4", "user", "和 0.174 一样；auto_review 只在显式配置或托管要求时启用", GREEN)],
   h1="版本", h2="默认 reviewer", h3="结果",
   note=["会话会存下自己的 reviewer：alpha 时期新建的会话，用 0.177.4 resume 仍走 auto_review，",
         "直到 resume 时显式写 -c 'approvals_reviewer=\"user\"'，新值会存回会话。"]),
 "en": dict(title="Who reviews when approvals_reviewer is unset (built-in openai provider, workspace-write, on-request)",
   rows=[("0.174.0 (Dec 4)", "user", "Escalations go to you. exec prints a WARNING and rejects them", GREEN),
         ("main, Dec 2: #65236", "auto_review", "Alphas such as 0.176.0-alpha.22 send them to the reviewer subagent. No WARNING in exec", AMBER),
         ("main, Dec 8: #66480", "user", "Back to you. Both PRs landed in 0.175.0, so no stable release shipped the auto_review default", GREEN),
         ("0.175.0 / 0.176.x / 0.177.4", "user", "Same as 0.174. auto_review only when configured or required by managed policy", GREEN)],
   h1="Version", h2="Default reviewer", h3="Result",
   note=["Each thread stores its reviewer. A thread created on an alpha still uses auto_review when 0.177.4 resumes it,",
         "until you pass -c 'approvals_reviewer=\"user\"' on resume. The new value is saved back to the thread."]),
 "ja": dict(title="approvals_reviewer 未設定のとき誰が承認するか（組み込み openai provider、workspace-write、on-request）",
   rows=[("0.174.0（12-04）", "user", "昇格リクエストはあなたへ。exec では WARNING を出して即拒否", GREEN),
         ("main 12-02 #65236", "auto_review", "0.176.0-alpha.22 などの alpha はレビュー用サブエージェントへ回す。exec の WARNING も出ない", AMBER),
         ("main 12-08 #66480", "user", "あなたに戻す。二つの PR はどちらも 0.175.0 に入り、正式版で auto_review が既定になったことはない", GREEN),
         ("0.175.0 / 0.176.x / 0.177.4", "user", "0.174 と同じ。auto_review は明示設定か管理ポリシーの要求がある時だけ", GREEN)],
   h1="バージョン", h2="既定の reviewer", h3="結果",
   note=["スレッドは自分の reviewer を保存する。alpha で作ったスレッドは 0.177.4 で resume しても auto_review のまま。",
         "resume 時に -c 'approvals_reviewer=\"user\"' を付ければ、その値がスレッドに保存し直される。"]),
}
def fig_rev(lang):
    d = V[lang]; b = []
    tl = wrap(d["title"], 104); b += [T(10, 22 + i * 18, s, 14, bold=True, op=1) for i, s in enumerate(tl)]
    y = 22 + len(tl) * 18 + 6
    b += [R(10, y, 760, 24, BLUE, 0.16, rx=3), T(18, y + 16, d["h1"], 11.5, bold=True, op=1), T(220, y + 16, d["h2"], 11.5, bold=True, op=1), T(340, y + 16, d["h3"], 11.5, bold=True, op=1)]
    y += 26
    for i, (v, r, res, col) in enumerate(d["rows"]):
        rl = wrap(res, 70); h = max(1, len(rl)) * 14 + 12
        b.append(R(10, y, 760, h, GRAY, 0.06 if i % 2 else 0.03, rx=2))
        b.append(T(18, y + 16, v, 10.5, op=0.95))
        b.append(R(214, y + 4, 112, 18, col, 0.22, rx=3)); b.append(T(220, y + 17, r, 10.5, bold=True, op=1, mono=True))
        b += [T(340, y + 16 + j * 14, s, 10.4, op=0.9) for j, s in enumerate(rl)]
        y += h + 2
    y += 10
    nl = []
    for s in d["note"]: nl += wrap(s, 120)
    b.append(R(10, y, 760, len(nl) * 15 + 12, PURPLE, 0.1, stroke=PURPLE))
    b += [T(18, y + 18 + i * 15, s, 10.6, op=0.92) for i, s in enumerate(nl)]
    y += len(nl) * 15 + 22
    return svg(780, int(y), d["title"], b)

# ---------- Figure 3: plugin hook trust ----------
H = {
 "cn": dict(title="plugin.json 里声明的 hook 怎么被信任、什么时候不跑（0.177.4）",
   s1=("plugin.json", "extensions.com.openai.hooks 指向包内文件（不许跟软链接出包）"),
   s2=("hooks.json", "事件 + matcher + 命令，例如 PreToolUse ^Bash$"),
   s3=("/hooks 里审核", "新的或改过的 hook 先列为 review，不跑。按 t 信任后写入 config.toml"),
   st=("[hooks.state.\"sample@test:…:pre_tool_use:0:0\"]", ["trusted_hash = 声明的哈希", "trusted_content_hash = 整个插件包内容的哈希"]),
   q="每次要跑时：两个哈希都对得上？",
   yes=("对得上", "运行 hook，环境变量 PLUGIN_DATA 指向插件独立的数据目录"),
   no=("对不上（比如插件更新改了 record.py）", "hook 不运行，exec 里显示 PreToolUse Failed；工具调用照常执行，不会因此被拦"),
   foot="0.174 不读 plugin.json 里的 hooks：同一个插件、加 --dangerously-bypass-hook-trust 也不会触发"),
 "en": dict(title="How a hook declared in plugin.json gets trusted, and when it stops running (0.177.4)",
   s1=("plugin.json", "extensions.com.openai.hooks points at a file inside the bundle (no symlinks out of it)"),
   s2=("hooks.json", "Event, matcher and command, for example PreToolUse ^Bash$"),
   s3=("Review in /hooks", "New or changed hooks are listed for review and do not run. Press t to trust; the trust goes into config.toml"),
   st=("[hooks.state.\"sample@test:…:pre_tool_use:0:0\"]", ["trusted_hash = hash of the declaration", "trusted_content_hash = hash of the whole plugin bundle"]),
   q="Each time the hook would run: do both hashes match?",
   yes=("They match", "The hook runs. PLUGIN_DATA points at the plugin's own data directory"),
   no=("They differ (a plugin update changed record.py)", "The hook does not run and exec shows PreToolUse Failed. The tool call still goes ahead"),
   foot="0.174 ignores hooks in plugin.json: the same plugin never fires, even with --dangerously-bypass-hook-trust"),
 "ja": dict(title="plugin.json で宣言した hook の信頼と、動かなくなる条件（0.177.4）",
   s1=("plugin.json", "extensions.com.openai.hooks がバンドル内のファイルを指す（シンボリックリンクで外へ出られない）"),
   s2=("hooks.json", "イベント、matcher、コマンド。例：PreToolUse ^Bash$"),
   s3=("/hooks でレビュー", "新規・変更された hook はレビュー待ちで動かない。t で信頼すると config.toml に書かれる"),
   st=("[hooks.state.\"sample@test:…:pre_tool_use:0:0\"]", ["trusted_hash = 宣言のハッシュ", "trusted_content_hash = プラグインバンドル全体のハッシュ"]),
   q="実行のたびに：二つのハッシュは一致するか",
   yes=("一致", "hook を実行。PLUGIN_DATA はプラグイン専用のデータディレクトリ"),
   no=("不一致（プラグイン更新で record.py が変わった等）", "hook は動かず、exec には PreToolUse Failed と出る。ツール呼び出しはそのまま実行される"),
   foot="0.174 は plugin.json の hooks を読まない。同じプラグインに --dangerously-bypass-hook-trust を付けても発火しない"),
}
def fig_hook(lang):
    d = H[lang]; b = [T(10, 24, d["title"], 15, bold=True, op=1)]
    w = 240; xs = [10, 270, 530]; hs = []
    for x, (hd, tx), col in zip(xs, (d["s1"], d["s2"], d["s3"]), (BLUE, BLUE, PURPLE)):
        p, h = node(x, 40, w, col, hd, tx, n=40); b += p; hs.append(h)
    hm = max(hs)
    b.append(A(250, 40 + hs[0] / 2, 268, 40 + hs[0] / 2)); b.append(A(510, 40 + hs[1] / 2, 528, 40 + hs[1] / 2))
    y = 40 + hm + 26; b.append(A(650, 40 + hs[2], 650, y - 2))
    p, h = node(290, y, 480, GRAY, d["st"][0], d["st"][1], mono_head=True); b += p
    y += h + 24; b.append(A(530, y - 24, 530, y - 2))
    b.append(R(10, y, 760, 26, AMBER, 0.16, rx=3)); b.append(T(18, y + 17, d["q"], 11.5, bold=True, op=1))
    y += 40; b.append(A(200, y - 14, 200, y - 2)); b.append(A(580, y - 14, 580, y - 2))
    p, h1 = node(10, y, 370, GREEN, d["yes"][0], d["yes"][1]); b += p
    p, h2 = node(400, y, 370, RED, d["no"][0], d["no"][1]); b += p
    y += max(h1, h2) + 14
    fl = wrap(d["foot"], 124); b += [T(10, y + 12 + i * 15, s, 10.4, op=0.72) for i, s in enumerate(fl)]
    y += len(fl) * 15 + 12
    return svg(780, int(y), d["title"], b)

for lang in ("cn", "en", "ja"):
    for name, fn in (("cfg", fig_cfg), ("rev", fig_rev), ("hook", fig_hook)):
        open(os.path.join(OUT, f"{name}-{lang}.svg"), "w").write(fn(lang))
print("ok")
