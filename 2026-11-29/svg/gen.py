#!/usr/bin/env python3
"""Inline SVG figures for the Claude Code 2.1.332 report. Output: one-line SVG files."""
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

# ---------- Figure 1: injected shell command on skill load ----------
F1 = {
 "cn": dict(title="skill 加载时，一条 !`cmd` 要过的关（Claude Code 2.1.332 实测）",
   cols=[("触发", ["你输入 /stamp", "或 Claude 调 Skill 工具", "invoked_by：", "  user / claude / other"], BLUE),
         ("权限检查", ["只读命令直接过", "需要批准的命令：", "  skill 加载失败，", "  hook 根本收不到"], GRAY),
         ("PreSkillShellCommand", ["先收齐全部 hook 答复", "  再跑第一条命令", "exit 2 / deny / ask：不跑", "continue:false：整条失败"], AMBER),
         ("展开进消息", ["输出替换 !`cmd`", "被拦的那条换成", "  [not run: blocked", "  by hook: 原因]"], GREEN)],
   notes=[("PreToolUse 不会触发", "注入命令不是工具调用。想统一管，同一个脚本挂在两个事件上", RED),
          ("MCP skill / MCP prompt", "!`cmd` 原样作为文字交给模型，不执行，也不经过这个 hook", PURPLE),
          ("2.1.331 及更早", "不认识这个事件：启动弹 Settings Warning，跳过它，命令照跑", GRAY)],
   foot="hook 只能拦，不能放行或改写命令。ask、defer、updatedInput 一律按拒绝处理。"),
 "en": dict(title="What a !`cmd` passes through as a skill loads (tested on Claude Code 2.1.332)",
   cols=[("Trigger", ["you type /stamp", "or Claude calls Skill", "invoked_by:", "  user / claude / other"], BLUE),
         ("Permission check", ["read-only cmds pass", "a cmd needing approval:", "  the skill fails to load;", "  the hook never sees it"], GRAY),
         ("PreSkillShellCommand", ["all hook answers collected", "  before the first cmd runs", "exit 2 / deny / ask: skip", "continue:false: skill fails"], AMBER),
         ("Expanded into message", ["output replaces !`cmd`", "a blocked one becomes", "  [not run: blocked", "  by hook: reason]"], GREEN)],
   notes=[("PreToolUse does not fire", "injected commands are not tool calls; put the same script on both events", RED),
          ("MCP skill / MCP prompt", "!`cmd` reaches the model as literal text; not run, never hits this hook", PURPLE),
          ("2.1.331 and older", "unknown event: Settings Warning at start, event skipped, commands still run", GRAY)],
   foot="The hook can only block. It cannot approve or rewrite a command; ask, defer and updatedInput all count as deny."),
 "ja": dict(title="skill の読み込み時に !`cmd` が通る関門（Claude Code 2.1.332 で検証）",
   cols=[("きっかけ", ["/stamp と入力", "または Claude が Skill を呼ぶ", "invoked_by：", "  user / claude / other"], BLUE),
         ("権限チェック", ["読み取り専用は通過", "承認が要るコマンド：", "  skill の読み込みが失敗、", "  hook には届かない"], GRAY),
         ("PreSkillShellCommand", ["全 hook の答えを先に集め", "  それから最初のコマンド", "exit 2 / deny / ask：実行せず", "continue:false：全体が失敗"], AMBER),
         ("メッセージに展開", ["出力が !`cmd` を置き換え", "止めたものは", "  [not run: blocked", "  by hook: 理由]"], GREEN)],
   notes=[("PreToolUse は発火しない", "注入コマンドはツール呼び出しではない。同じスクリプトを両方に登録する", RED),
          ("MCP skill / MCP prompt", "!`cmd` は文字列のままモデルへ。実行されず、この hook も通らない", PURPLE),
          ("2.1.331 以前", "未知のイベント：起動時に Settings Warning、無視してコマンドは実行", GRAY)],
   foot="hook にできるのは止めることだけ。許可や書き換えはできず、ask・defer・updatedInput は拒否扱い。"),
}
def fig_flow(lang):
    t = F1[lang]; W = 680; bw = 152; b = [T(10, 24, t["title"], 15, bold=True, op=1)]
    for i, (h, it, c) in enumerate(t["cols"]):
        x = 10 + i * (bw + 14); b += box(x, 44, bw, 112, c, h, it, 10.2)
        if i < 3: b.append(A(x + bw + 1, 100, x + bw + 13, 100, op=0.7))
    y = 178
    for i, (k, v, c) in enumerate(t["notes"]):
        yy = y + i * 40
        b += [R(10, yy, 660, 32, c, 0.1, stroke=c), T(20, yy + 20, k, 11.5, bold=True, op=1), T(200, yy + 20, v, 10.5, op=0.9)]
    yb = y + 40 * len(t["notes"]) + 18
    b.append(T(10, yb, t["foot"], 10.5, op=0.65))
    return svg(W, yb + 12, t["title"], b)

# ---------- Figure 2: MCP skill path ----------
F2 = {
 "cn": dict(title="一个 MCP skill 从 server 到上下文（Skills 扩展 + Claude Code 2.1.332）",
   steps=[("握手", ["server/discover", "声明 extensions：", "io.modelcontextprotocol", "  /skills"], BLUE),
          ("资格检查", ["feature flag 打开", "Pro/Max/Ultra 登录或", "  长期 token", "已拉到组织策略", "不是自定义 BASE_URL、", "  不是 claude -p"], RED),
          ("列出", ["skills/list", "返回 frontmatter", "  + 文件清单(digest)", "菜单里叫", "  /server:skill"], AMBER),
          ("加载", ["auto 模式：分类器决定", "手动模式：弹窗", "  Allow this version", "resources/read SKILL.md", "  校验大小和 digest"], GREEN)],
   m=[("实测 Claude Code 2.1.332（API key + 自定义 ANTHROPIC_BASE_URL）", "停在资格检查：只发了 server/discover、tools/list、prompts/list、resources/list，从未发 skills/list；/mcp 显示 1 tool · 1 prompt"),
      ("实测 OpenCode 2.4.2", "默认同样不发 skills/list；加 OPENCODE_FLAGS=mcp_skills 后发出，/skills 里出现 relkit:release-check")],
   foot="内容进上下文后，!`cmd` 不执行，@ 引用不附文件，allowed-tools / hooks 等 frontmatter 字段被忽略。"),
 "en": dict(title="An MCP skill from server to context (Skills extension + Claude Code 2.1.332)",
   steps=[("Handshake", ["server/discover", "declares extensions:", "io.modelcontextprotocol", "  /skills"], BLUE),
          ("Eligibility", ["feature flag on", "Pro/Max/Ultra login or", "  long-lived token", "org policy fetched", "no custom BASE_URL,", "  not claude -p"], RED),
          ("List", ["skills/list", "frontmatter + file", "  manifest (digests)", "menu name:", "  /server:skill"], AMBER),
          ("Load", ["auto mode: classifier", "manual mode: prompt", "  Allow this version", "resources/read SKILL.md", "  size + digest check"], GREEN)],
   m=[("Tested: Claude Code 2.1.332 (API key + custom ANTHROPIC_BASE_URL)", "stops at eligibility: server/discover, tools/list, prompts/list, resources/list only; never skills/list; /mcp shows 1 tool · 1 prompt"),
      ("Tested: OpenCode 2.4.2", "no skills/list by default; with OPENCODE_FLAGS=mcp_skills it sends one and /skills lists relkit:release-check")],
   foot="Once loaded, !`cmd` does not run, @ references attach nothing, and allowed-tools, hooks and similar frontmatter are ignored."),
 "ja": dict(title="MCP skill が server からコンテキストに入るまで（Skills 拡張 + Claude Code 2.1.332）",
   steps=[("ハンドシェイク", ["server/discover", "extensions で宣言：", "io.modelcontextprotocol", "  /skills"], BLUE),
          ("利用条件", ["feature flag が有効", "Pro/Max/Ultra ログイン", "  または長期トークン", "組織ポリシー取得済み", "独自 BASE_URL でない、", "  claude -p でない"], RED),
          ("一覧", ["skills/list", "frontmatter と", "  ファイル一覧(digest)", "メニュー名：", "  /server:skill"], AMBER),
          ("読み込み", ["auto：分類器が判断", "手動：確認ダイアログ", "  Allow this version", "resources/read SKILL.md", "  サイズと digest を検証"], GREEN)],
   m=[("検証 Claude Code 2.1.332（API キー + 独自 ANTHROPIC_BASE_URL）", "利用条件で止まる：server/discover・tools/list・prompts/list・resources/list のみ、skills/list は送らない。/mcp は 1 tool · 1 prompt"),
      ("検証 OpenCode 2.4.2", "既定では skills/list を送らない。OPENCODE_FLAGS=mcp_skills で送り、/skills に relkit:release-check が出る")],
   foot="読み込み後も !`cmd` は実行されず、@ 参照は添付されず、allowed-tools や hooks などの frontmatter は無視される。"),
}
def fig_mcp(lang):
    t = F2[lang]; W = 680; bw = 152; b = [T(10, 24, t["title"], 14.5, bold=True, op=1)]
    for i, (h, it, c) in enumerate(t["steps"]):
        x = 10 + i * (bw + 14); b += box(x, 44, bw, 136, c, h, it, 10.2, 15)
        if i < 3: b.append(A(x + bw + 1, 112, x + bw + 13, 112, op=0.7))
    y = 198
    for i, (k, v) in enumerate(t["m"]):
        yy = y + i * 52
        b += [R(10, yy, 660, 44, PURPLE if i == 0 else GRAY, 0.1, stroke=PURPLE if i == 0 else GRAY), T(20, yy + 18, k, 11, bold=True, op=1), T(20, yy + 35, v, 9.8, op=0.9)]
    yb = y + 52 * len(t["m"]) + 16
    b.append(T(10, yb, t["foot"], 10.2, op=0.65))
    return svg(W, yb + 12, t["title"], b)

# ---------- Figure 3: matrix ----------
HEADS = ["Claude Code 2.1.332", "OpenCode 2.4.2", "Codex 0.172.0", "Gemini CLI 0.71.1", "Qwen Code 0.29.0", "Goose 1.61.1", "pi 1.7.0"]
F3 = {
 "cn": dict(title="skill 从哪来、skill 里的 shell 谁来拦（2026-11-29）",
   rows=[("本地目录", [".claude/skills", ".opencode/skills", ".agents/skills", ".gemini/skills", ".qwen/skills", ".agents/skills", ".pi/skills"]),
         ("", ["+ commands/", "+ .claude, .agents", "+ /etc/codex", "+ .agents", "+ .agents", "+ .goose, .claude", "+ .agents"]),
         ("插件/远程", ["plugin", "HTTP 目录", "plugin", "extension", "extension", "plugin", "pi package"]),
         ("MCP skill", ["beta，有门槛", "实验开关", "未发现", "未发现", "未发现", "未查到", "未发现"]),
         ("加载时跑 shell", ["skill+command", "仅 command", "无", "仅 command", "仅 command", "无", "无"]),
         ("写法", ["!`cmd`", "!`cmd`", "—", "!{cmd}", "!{cmd}", "—", "—"]),
         ("谁来拦", ["权限检查+hook", "不过权限流程", "sandbox+审批", "执行前确认", "执行前确认", "权限模式", "默认不问"])],
   foot=["「无」指官方文档没写 skill 加载时执行 shell；这些家的 skill 脚本由模型通过 shell 工具去跑，走各自工具调用的拦截。",
         "Codex、Goose 的拦截针对工具调用；pi 默认不确认，靠扩展的 tool_call 事件拦。OpenCode 的开关是 OPENCODE_FLAGS=mcp_skills。"]),
 "en": dict(title="Where skills come from, and who stops the shell inside them (2026-11-29)",
   rows=[("Local dirs", [".claude/skills", ".opencode/skills", ".agents/skills", ".gemini/skills", ".qwen/skills", ".agents/skills", ".pi/skills"]),
         ("", ["+ commands/", "+ .claude, .agents", "+ /etc/codex", "+ .agents", "+ .agents", "+ .goose, .claude", "+ .agents"]),
         ("Plugin/remote", ["plugin", "HTTP catalog", "plugin", "extension", "extension", "plugin", "pi package"]),
         ("MCP skills", ["beta, gated", "experimental flag", "none found", "none found", "none found", "not found", "none found"]),
         ("Shell at load", ["skill+command", "command only", "no", "command only", "command only", "no", "no"]),
         ("Syntax", ["!`cmd`", "!`cmd`", "—", "!{cmd}", "!{cmd}", "—", "—"]),
         ("Who stops it", ["perm check+hook", "outside perms", "sandbox+approval", "confirm dialog", "confirm dialog", "permission mode", "no prompt"])],
   foot=["\u201cno\u201d means the docs describe no shell execution at skill load; skill scripts run through the shell tool and its tool-call checks.",
         "Codex and Goose gate tool calls; pi asks nothing by default and leaves blocking to an extension's tool_call event. OpenCode's flag is OPENCODE_FLAGS=mcp_skills."]),
 "ja": dict(title="skill の出どころと、skill 内の shell を誰が止めるか（2026-11-29）",
   rows=[("ローカル", [".claude/skills", ".opencode/skills", ".agents/skills", ".gemini/skills", ".qwen/skills", ".agents/skills", ".pi/skills"]),
         ("", ["+ commands/", "+ .claude, .agents", "+ /etc/codex", "+ .agents", "+ .agents", "+ .goose, .claude", "+ .agents"]),
         ("プラグイン等", ["plugin", "HTTP カタログ", "plugin", "extension", "extension", "plugin", "pi package"]),
         ("MCP skill", ["beta・条件あり", "実験フラグ", "見当たらず", "見当たらず", "見当たらず", "確認できず", "見当たらず"]),
         ("読込時 shell", ["skill+command", "command のみ", "なし", "command のみ", "command のみ", "なし", "なし"]),
         ("書き方", ["!`cmd`", "!`cmd`", "—", "!{cmd}", "!{cmd}", "—", "—"]),
         ("止める仕組み", ["権限+hook", "権限の外", "sandbox+承認", "実行前に確認", "実行前に確認", "権限モード", "確認なし"])],
   foot=["「なし」は skill 読み込み時の shell 実行がドキュメントにないという意味。skill のスクリプトは shell ツール経由で、ツール呼び出しの検査を通る。",
         "Codex と Goose はツール呼び出しを検査。pi は既定で確認せず、拡張の tool_call で止める。OpenCode のフラグは OPENCODE_FLAGS=mcp_skills。"]),
}
DIM = {"—", "未发现", "未查到", "无", "none found", "not found", "no", "見当たらず", "確認できず", "なし"}
def fig_matrix(lang):
    t = F3[lang]; W = 760; c0 = 84; cw = (W - 10 - c0) / 7; rh = 28; top = 40
    b = [T(10, 24, t["title"], 15, bold=True, op=1)]
    for j, h in enumerate(HEADS):
        x = 10 + c0 + j * cw; name, ver = h.rsplit(" ", 1)
        b += [R(x + 1, top, cw - 2, 32, BLUE if j == 0 else GRAY, 0.22 if j == 0 else 0.12), T(x + cw / 2, top + 14, name, 9.5, "middle", bold=True, op=1), T(x + cw / 2, top + 27, ver, 8.8, "middle", op=0.75)]
    for i, (name, cells) in enumerate(t["rows"]):
        y = top + 36 + i * rh
        if name: b.append(T(12, y + 17, name, 10.2, bold=True, op=0.9))
        for j, c in enumerate(cells):
            x = 10 + c0 + j * cw; dim = c in DIM
            b += [R(x + 1, y + 2, cw - 2, rh - 4, BLUE if j == 0 else GRAY, 0.10 if j == 0 else (0.03 if dim else 0.07)), T(x + cw / 2, y + 17, c, 9.2, "middle", op=0.5 if dim else 0.95, mono=c.startswith(("!", ".")))]
    yb = top + 36 + rh * len(t["rows"]) + 16
    b += lines(10, yb, t["foot"], 9.8, 15, op=0.65)
    return svg(W, yb + 15 * len(t["foot"]), t["title"], b)

for lang in ("cn", "en", "ja"):
    for name, fn in [("flow", fig_flow), ("mcp", fig_mcp), ("matrix", fig_matrix)]:
        open(os.path.join(OUT, f"{name}-{lang}.svg"), "w").write(fn(lang))
print("ok")
