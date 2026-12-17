#!/usr/bin/env python3
"""Inline SVG figures (cn/en/ja) for the OpenCode 2.3.2 prompt-cache report. Output: one-line SVG files."""
import html, os
OUT = os.path.dirname(os.path.abspath(__file__))
BLUE, GREEN, AMBER, GRAY, RED, PURPLE = "#3b82f6", "#10b981", "#f59e0b", "#64748b", "#ef4444", "#8b5cf6"
MONO = 'font-family="ui-monospace,SFMono-Regular,Menlo,monospace"'

def T(x, y, s, size=12, anchor="start", bold=False, op=0.95, mono=False, fill="currentColor"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{"bold" if bold else "normal"}" '
            f'fill="{fill}" fill-opacity="{op}"{" " + MONO if mono else ""}>{html.escape(s)}</text>')

def R(x, y, w, h, color, op=0.2, rx=4, dash=False, stroke=None):
    s = ""
    if dash: s = f' stroke="{color}" stroke-opacity="0.95" stroke-width="1.5" stroke-dasharray="4 3"'
    elif stroke: s = f' stroke="{stroke}" stroke-opacity="0.5"'
    return f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{rx}" fill="{color}" fill-opacity="{op}"{s}/>'

def L(x1, y1, x2, y2, op=0.6, dash=False, color="currentColor", w=1.5):
    d = ' stroke-dasharray="3 3"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1}" x2="{x2:.1f}" y2="{y2}" stroke="{color}" stroke-opacity="{op}" stroke-width="{w}"{d}/>'

def mark(x, y, color, kind):
    # kind: "star" explicit cache_control, "tri" implicit lookup boundary
    if kind == "tri":
        return f'<path d="M{x-6:.1f},{y} L{x+6:.1f},{y} L{x:.1f},{y+9} z" fill="{color}" fill-opacity="0.95"/>'
    return T(x, y + 10, "★", 14, "middle", fill=color, op=1)

def foot(y, text):
    import re
    parts = [p for p in re.split(r"(?<=。)|(?<=\.)\s+", text) if p]
    return [T(10, y + 14 * i, p, 10.5, op=0.6) for i, p in enumerate(parts)]

def svg(w, h, label, body):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}" xmlns="http://www.w3.org/2000/svg" '
            f'style="width:100%;height:auto;max-width:{w}px;display:block;margin:0 auto;font-family:inherit;color:inherit" fill="currentColor">'
            + "".join(body) + "</svg>")

# ---------- Figure 1: where GPT-6.2 puts the system prompt ----------
F1 = {
 "cn": dict(title="同一份 system prompt，在 GPT-6.2 上的位置不同，计费就不同",
   a="OpenCode 2.3.1", a_sub="请求里：instructions 字段", b="OpenCode 2.3.2", b_sub="请求里：input[0] developer 消息",
   tools="tools", sys="system prompt", hist="对话历史（逐步追加）", user="新输入",
   a_note="GPT-6.2 把 instructions 接在 input 之后，落在缓存断点外面：每步按未缓存价重算",
   b_note="system prompt 在开头，和 tools、历史一起成为可复用前缀：第 2 步起读缓存",
   brk="缓存可复用的前缀", unc="每步未缓存",
   foot="工具定义和开头的 developer 消息都排在对话之前，两者的先后由服务端渲染决定，图中只作示意。字符数来自本地 mock 抓到的 OpenCode 请求（tools 约 15.0k，system prompt 11.3k 字符）。"),
 "en": dict(title="Same system prompt, different place, different bill on GPT-6.2",
   a="OpenCode 2.3.1", a_sub="request: instructions field", b="OpenCode 2.3.2", b_sub="request: input[0] developer message",
   tools="tools", sys="system prompt", hist="conversation history (appended)", user="new input",
   a_note="GPT-6.2 appends instructions after input, past the cache breakpoints: re-billed uncached every step",
   b_note="The system prompt leads, so it joins tools and history in the reusable prefix: cached from step 2",
   brk="reusable cached prefix", unc="uncached every step",
   foot="Tool definitions and the leading developer message both come before the conversation. Their relative order is up to the server, so the figure is schematic. Sizes come from OpenCode requests captured by the local mock (tools about 15.0k chars, system prompt 11.3k chars)."),
 "ja": dict(title="同じ system prompt でも、GPT-6.2 では置き場所で課金が変わる",
   a="OpenCode 2.3.1", a_sub="リクエスト：instructions フィールド", b="OpenCode 2.3.2", b_sub="リクエスト：input[0] の developer メッセージ",
   tools="tools", sys="system prompt", hist="会話履歴（追記）", user="新しい入力",
   a_note="GPT-6.2 は instructions を input の後ろに置く。キャッシュ境界の外なので毎ステップ未キャッシュ料金",
   b_note="system prompt が先頭に来て、tools・履歴と一緒に再利用できる接頭辞になる：2 ステップ目から読み出し",
   brk="再利用できるキャッシュ接頭辞", unc="毎ステップ未キャッシュ",
   foot="ツール定義と先頭の developer メッセージはどちらも会話より前に来る。両者の前後はサーバー側の描画しだいなので、図は模式図。文字数はローカル mock が受け取った OpenCode のリクエストから（tools 約 15.0k、system prompt 11.3k 文字）。"),
}

def fig_prefix(lang):
    t = F1[lang]; W = 680; x0 = 20; scale = 0.0138  # px per char
    tw, sw, hw, uw = 14976 * scale, 11325 * scale, 170, 56
    b = [T(10, 24, t["title"], 15, bold=True, op=1)]
    def row(y, name, sub, order, note, color_note):
        out = [T(x0, y, name, 13, bold=True, op=1), T(x0 + 120, y, sub, 11.5, op=0.7, mono=False)]
        x = x0; yb = y + 12
        cached_end = None
        for kind in order:
            if kind == "tools": out += [R(x, yb, tw, 30, GRAY, 0.25), T(x + tw / 2, yb + 19, t["tools"], 11.5, "middle")]; x += tw
            elif kind == "sys": out += [R(x, yb, sw, 30, BLUE, 0.3), T(x + sw / 2, yb + 19, t["sys"], 11.5, "middle")]; x += sw
            elif kind == "sys_unc": out += [R(x, yb, sw, 30, RED, 0.12, dash=True), T(x + sw / 2, yb + 19, t["sys"], 11.5, "middle")]; x += sw
            elif kind == "hist": out += [R(x, yb, hw, 30, GREEN, 0.25), T(x + hw / 2, yb + 19, t["hist"], 11.5, "middle")]; x += hw
            elif kind == "user": out += [R(x, yb, uw, 30, AMBER, 0.3), T(x + uw / 2, yb + 19, t["user"], 10.5, "middle")]; x += uw
            elif kind == "|": cached_end = x
        # bracket for cached prefix
        if cached_end:
            out += [L(x0, yb + 38, cached_end, yb + 38, 0.85, color=GREEN, w=2.5), T(x0 + 4, yb + 52, t["brk"], 11, fill=GREEN, op=1)]
        out.append(T(x0, yb + 70, note, 11.5, fill=color_note, op=1))
        return out
    b += row(52, t["a"], t["a_sub"], ["tools", "hist", "|", "user", "sys_unc"], t["a_note"], RED)
    # uncached label for row A
    xa = x0 + tw + hw + uw
    b.append(T(xa + sw / 2, 52 + 12 + 52, t["unc"], 11, "middle", fill=RED, op=1))
    b += row(160, t["b"], t["b_sub"], ["tools", "sys", "hist", "|", "user"], t["b_note"], GREEN)
    b += foot(266, t["foot"])
    return svg(W, 320, t["title"], b)

# ---------- Figure 2: request prefix layout and cache breakpoints by harness ----------
F2 = {
 "cn": dict(title="五家 harness 的请求前缀：放了什么、断点在哪（本地 mock 实测）",
   rows=[("OpenCode 2.3.2", "Responses · gpt-6.2-sol"), ("Codex CLI 0.171.0", "Responses · gpt-6.2-sol"), ("Claude Code 2.1.330", "Messages · claude-opus-5-5"),
         ("Gemini CLI 0.70.0", "generateContent"), ("Qwen Code 0.28.3", "Chat Completions")],
   seg=dict(tools="tools 15.0k", sys="system 11.3k", at="additional_tools 26.1k", dev="4 条 developer 32.8k", env="env",
            ctools="tools 31.1k", csys="system 3 块 7.2k", cenv="system 消息 9.4k", gsys="systemInstruction 30.7k", gtools="tools 16.0k",
            qsys="system 消息 22.4k", qtools="tools 19.8k", hist="历史"),
   leg_star="显式 cache_control 断点", leg_tri="服务端隐式查找边界（文档规则）", leg_none="请求里没有缓存标记，靠服务端隐式缓存",
   foot="数字是请求 JSON 里的字符数（k = 千）。Qwen Code 走 OpenAI 兼容接口，后端怎么缓存取决于服务商。"),
 "en": dict(title="What each harness puts in the request prefix, and where the breakpoints sit (local mock)",
   rows=[("OpenCode 2.3.2", "Responses · gpt-6.2-sol"), ("Codex CLI 0.171.0", "Responses · gpt-6.2-sol"), ("Claude Code 2.1.330", "Messages · claude-opus-5-5"),
         ("Gemini CLI 0.70.0", "generateContent"), ("Qwen Code 0.28.3", "Chat Completions")],
   seg=dict(tools="tools 15.0k", sys="system 11.3k", at="additional_tools 26.1k", dev="4 developer msgs 32.8k", env="env",
            ctools="tools 31.1k", csys="system, 3 blocks 7.2k", cenv="system msg 9.4k", gsys="systemInstruction 30.7k", gtools="tools 16.0k",
            qsys="system msg 22.4k", qtools="tools 19.8k", hist="history"),
   leg_star="explicit cache_control breakpoint", leg_tri="server-side implicit lookup boundary (per docs)", leg_none="no cache markers in the request; relies on implicit caching",
   foot="Numbers are characters in the request JSON (k = thousand). Qwen Code uses an OpenAI-compatible API, so caching depends on the backend."),
 "ja": dict(title="各 harness のリクエスト接頭辞：何を入れ、境界はどこか（ローカル mock で計測）",
   rows=[("OpenCode 2.3.2", "Responses · gpt-6.2-sol"), ("Codex CLI 0.171.0", "Responses · gpt-6.2-sol"), ("Claude Code 2.1.330", "Messages · claude-opus-5-5"),
         ("Gemini CLI 0.70.0", "generateContent"), ("Qwen Code 0.28.3", "Chat Completions")],
   seg=dict(tools="tools 15.0k", sys="system 11.3k", at="additional_tools 26.1k", dev="developer 4 件 32.8k", env="env",
            ctools="tools 31.1k", csys="system 3 ブロック 7.2k", cenv="system メッセージ 9.4k", gsys="systemInstruction 30.7k", gtools="tools 16.0k",
            qsys="system メッセージ 22.4k", qtools="tools 19.8k", hist="履歴"),
   leg_star="明示的な cache_control ブレークポイント", leg_tri="サーバー側の暗黙の参照境界（ドキュメントの規則）", leg_none="リクエストにキャッシュ指定なし、暗黙キャッシュ頼み",
   foot="数値はリクエスト JSON の文字数（k は千）。Qwen Code は OpenAI 互換 API を使うので、キャッシュの扱いは接続先しだい。"),
}

def fig_matrix(lang):
    t = F2[lang]; s = t["seg"]; W = 680; x0 = 170; sc = 0.0062; fig_matrix._n = 0
    b = [T(10, 24, t["title"], 14.5, bold=True, op=1)]
    rows = [
      [("tools", 14976, GRAY), ("sys", 11325, BLUE), "tri", ("hist", 9000, GREEN), "tri"],
      [("at", 26071, GRAY), ("dev", 32823, BLUE), "tri", ("env", 1086, AMBER), ("hist", 9000, GREEN), "tri"],
      [("ctools", 31072, GRAY), ("csys", 7213, BLUE), "star", ("hist", 700, GREEN), ("cenv", 9416, PURPLE), ("hist", 6000, GREEN), "star"],
      [("gsys", 30747, BLUE), ("gtools", 16002, GRAY), ("hist", 9000, GREEN), "none"],
      [("qsys", 22432, BLUE), ("qtools", 19838, GRAY), ("hist", 9000, GREEN), "none"],
    ]
    y = 48
    for (name, sub), segs in zip(t["rows"], rows):
        b += [T(10, y + 14, name, 12.5, bold=True, op=1), T(10, y + 29, sub, 10.5, op=0.65)]
        x = x0
        for sgm in segs:
            if sgm == "tri": b.append(mark(x, y - 2, RED, "tri"))
            elif sgm == "star": b.append(mark(x, y - 6, RED, "star"))
            elif sgm == "none": pass
            else:
                k, n, c = sgm; w = max(n * sc, 22)
                b += [R(x, y + 6, w, 26, c, 0.28, stroke=c)]
                lab = s[k]
                if w > len(lab) * 5.6 or k == "hist":
                    b.append(T(x + w / 2, y + 23, lab if w > len(lab) * 5.6 else "…", 10.5, "middle"))
                else:
                    below = getattr(fig_matrix, "_n", 0); fig_matrix._n = below + 1
                    b.append(L(x + w / 2, y + 33, x + w / 2, y + 37 + 11 * (below % 2), 0.4))
                    b.append(T(x + w / 2, y + 46 + 11 * (below % 2), lab, 9.5, "middle", op=0.8))
                x += w
        if segs[-1] == "none":
            b.append(T(x + 8, y + 23, "—", 12, op=0.6))
        y += 62
    # Claude extra: system[1] and system[2] both carry breakpoints; draw second star inside csys
    yl = y + 4
    b += [mark(20, yl - 8, RED, "star"), T(32, yl + 4, t["leg_star"], 11), mark(250, yl - 4, RED, "tri"), T(262, yl + 4, t["leg_tri"], 11)]
    b += [T(14, yl + 24, "—", 12, op=0.6), T(32, yl + 24, t["leg_none"], 11)]
    b += foot(yl + 46, t["foot"])
    return svg(W, yl + 72, t["title"], b)

for lang in ("cn", "en", "ja"):
    for name, fn in (("prefix", fig_prefix), ("matrix", fig_matrix)):
        open(os.path.join(OUT, f"{name}-{lang}.svg"), "w").write(fn(lang))
print("ok")
