#!/usr/bin/env python3
"""Inline SVG figures for the Codex 0.174.0 report. Output: one-line SVG files."""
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

# ---------- Figure 1: bind order with symlink aliases ----------
F1 = {
 "cn": dict(title="Linux 沙箱怎样挂载软链接别名（codex sandbox 实测，bwrap）",
   setup="授权：outer（软链接 → 祖先目录 w5）可写；inner（软链接 → w5/data）可写；data/private 禁读；inner/nested/readonly 只读",
   left="0.172.0：按写出来的路径排序", right="0.174.0：按解析后的真实目录分组",
   ls=["① 可写挂载 …/w5/inner → data（字母序在前）", "② 在 data 上挂 private 遮蔽、readonly 只读", "③ 可写挂载 …/aliases/outer → w5（祖先，在后）", "④ ③ 把整棵 w5 重新挂成可写，盖住了 ②"],
   rs=["① 解析：outer → w5，inner → w5/data", "② 先父后子：先挂 w5，再挂 w5/data", "③ 可写挂载之后，再按真实路径补挂只读和遮蔽", "④ ② 的遮蔽和只读都还在"],
   lres="结果：private/secret 可读，readonly/keep 被追加写入", rres="结果：secret 读不到，keep 写不进，sibling2 照常可写",
   foot="触发条件：某个可写授权是指向祖先目录的软链接，它的路径又排在其他授权之后。普通 workspace-write 加 .git、或 deny 写在别名路径下，0.172 也正常。"),
 "en": dict(title="How the Linux sandbox mounts symlink aliases (codex sandbox, bwrap, tested)",
   setup="Grants: outer (symlink to ancestor w5) write; inner (symlink to w5/data) write; data/private deny; inner/nested/readonly read",
   left="0.172.0: sorted by the path as written", right="0.174.0: grouped by the resolved directory",
   ls=["1 writable bind …/w5/inner → data (sorts first)", "2 mask private, mount readonly read-only on data", "3 writable bind …/aliases/outer → w5 (ancestor, later)", "4 bind 3 remounts all of w5 writable over 2"],
   rs=["1 resolve: outer → w5, inner → w5/data", "2 parents first: bind w5, then w5/data", "3 after the writable binds, reapply read-only and", "   deny mounts on the physical paths. 2 survives"],
   lres="Result: private/secret readable, readonly/keep appended", rres="Result: secret unreadable, keep not writable, sibling2 writable",
   foot="Trigger: a writable grant is a symlink to an ancestor and its path sorts after the other grants. Plain workspace-write with .git, or a deny spelled under the alias, worked on 0.172 too."),
 "ja": dict(title="Linux サンドボックスがシンボリックリンクの別名をマウントする順序（codex sandbox、bwrap で実測）",
   setup="許可：outer（祖先 w5 へのリンク）書込；inner（w5/data へのリンク）書込；data/private 読取禁止；inner/nested/readonly 読取のみ",
   left="0.172.0：書かれたパスの順に並べる", right="0.174.0：解決後の実ディレクトリでまとめる",
   ls=["① 書込 bind …/w5/inner → data（辞書順で先）", "② data に private の遮蔽と readonly の読取専用", "③ 書込 bind …/aliases/outer → w5（祖先、後）", "④ ③ が w5 全体を書込可で再マウントし ② を覆う"],
   rs=["① 解決：outer → w5、inner → w5/data", "② 親を先に：w5、次に w5/data を bind", "③ 書込 bind の後に、実パスで読取専用と遮蔽を再適用", "④ ② の遮蔽と読取専用が残る"],
   lres="結果：private/secret が読める、readonly/keep に追記できる", rres="結果：secret は読めず keep は書けない、sibling2 は書ける",
   foot="条件：書込許可の一つが祖先ディレクトリへのリンクで、そのパスが他の許可より後に並ぶこと。普通の workspace-write と .git、別名側に書いた deny は 0.172 でも問題なし。"),
}
def fig_mount(lang):
    t = F1[lang]; W = 760; b = [T(10, 24, t["title"], 15, bold=True, op=1)]
    b += lines(10, 46, wrap(t["setup"], 118), 10.5, 15, op=0.8)
    pw = 362; y0 = 78
    for i, (head, steps, res, col) in enumerate([(t["left"], t["ls"], t["lres"], RED), (t["right"], t["rs"], t["rres"], GREEN)]):
        x = 10 + i * (pw + 16)
        b.append(R(x, y0, pw, 196, col, 0.08, stroke=col))
        b.append(T(x + 10, y0 + 20, head, 12.5, bold=True, op=1))
        for k, s in enumerate(steps):
            yy = y0 + 36 + k * 30
            b.append(R(x + 10, yy, pw - 20, 24, GRAY, 0.10, rx=4))
            b.append(T(x + 18, yy + 16, s, 10.6, op=0.9))
        b.append(R(x + 10, y0 + 160, pw - 20, 26, col, 0.22, rx=4))
        b.append(T(x + 18, y0 + 177, res, 10.8, bold=True, op=1))
    b += lines(10, 300, wrap(t["foot"], 122), 10.2, 15, op=0.7)
    return svg(W, 300 + 15 * len(wrap(t["foot"], 122)) + 4, t["title"], b)

# ---------- Figure 2: codex exec approvals, 0.172 vs 0.174 ----------
F2 = {
 "cn": dict(title="codex exec 用哪个审批策略（0.172.0 与 0.174.0 实测）",
   cols=["场景", "0.172.0", "0.174.0"],
   rows=[("新会话，config 没写或写 on-request，审批人是你", "强制 never：模型被告知不能申请提权", "on-request，stderr 打 WARNING；提权请求当场被拒"),
         ("on-request + approvals_reviewer = auto_review", "on-request，交给 reviewer 子 agent", "同左"),
         ("命令行 -c approval_policy=…", "用命令行的值", "用命令行的值，并存进会话"),
         ("exec resume，不带覆盖", "不沿用会话里存的策略（实测跟着 config 变成 never）", "沿用会话保存的策略和 reviewer"),
         ("exec resume -c approval_policy=never", "never", "never，之后的 resume 继续 never")],
   foot="两版里提权都没有真的执行。区别在模型拿到的规则：0.174 的系统提示多了一段 约 3.6 KB 的「Escalation Requests」，模型会先申请再被拒。"),
 "en": dict(title="Which approval policy codex exec uses (tested on 0.172.0 and 0.174.0)",
   cols=["Case", "0.172.0", "0.174.0"],
   rows=[("New thread, config unset or on-request, you are the reviewer", "forced to never: the model is told not to ask", "on-request with a stderr WARNING; escalations rejected at once"),
         ("on-request + approvals_reviewer = auto_review", "on-request, reviewed by the reviewer subagent", "same"),
         ("-c approval_policy=… on the command line", "the flag value", "the flag value, saved on the thread"),
         ("exec resume, no override", "saved policy not reused (followed config: never)", "saved policy and reviewer reused"),
         ("exec resume -c approval_policy=never", "never", "never, and later resumes stay never")],
   foot="Neither version ran the escalated command. The difference is what the model is told: 0.174 adds a ~3.6 KB Escalation Requests section, so the model asks first and gets rejected."),
 "ja": dict(title="codex exec はどの承認ポリシーを使うか（0.172.0 と 0.174.0 で実測）",
   cols=["ケース", "0.172.0", "0.174.0"],
   rows=[("新規スレッド、config 未設定か on-request、承認者は人", "never に強制：昇格を求めるなと指示", "on-request、stderr に WARNING。昇格要求は即拒否"),
         ("on-request + approvals_reviewer = auto_review", "on-request、reviewer サブエージェントが審査", "同じ"),
         ("コマンドラインの -c approval_policy=…", "フラグの値", "フラグの値をスレッドに保存"),
         ("exec resume、上書きなし", "保存済みポリシーを使わない（config の never に従う）", "保存済みのポリシーと reviewer を引き継ぐ"),
         ("exec resume -c approval_policy=never", "never", "never。以降の resume も never")],
   foot="どちらの版でも昇格コマンドは実行されない。違いはモデルへの指示で、0.174 は約 3.6 KB の Escalation Requests 節を足すので、モデルは申請してから拒否される。"),
}
def fig_exec(lang):
    t = F2[lang]; W = 780; cw = [250, 250, 260]; b = [T(10, 24, t["title"], 15, bold=True, op=1)]
    y = 40; b.append(R(10, y, sum(cw), 24, BLUE, 0.16, rx=3)); x = 10
    for c, w in zip(t["cols"], cw): b.append(T(x + 8, y + 16, c, 11.5, bold=True, op=1)); x += w
    y += 26
    for i, row in enumerate(t["rows"]):
        cells = [wrap(s, int(w / 6.3)) for s, w in zip(row, cw)]
        h = 10 + 14 * max(len(c) for c in cells)
        b.append(R(10, y, sum(cw), h, GRAY if i % 2 else BLUE, 0.06, rx=2))
        x = 10
        for k, (c, w) in enumerate(zip(cells, cw)):
            col = "currentColor"
            if k > 0 and i in (0, 3) and k == 2: b.append(R(x + 2, y + 2, w - 4, h - 4, GREEN, 0.14, rx=3))
            if k == 1 and i in (0, 3): b.append(R(x + 2, y + 2, w - 4, h - 4, AMBER, 0.14, rx=3))
            b += lines(x + 8, y + 15, c, 10.4, 14, op=0.9)
            x += w
        y += h + 2
    fl = wrap(t["foot"], 126); b += lines(10, y + 18, fl, 10.2, 15, op=0.7)
    return svg(W, int(y + 18 + 15 * len(fl)), t["title"], b)

# ---------- Figure 3: read-only thread across cold resumes ----------
F3 = {
 "cn": dict(title="只读会话连续冷启动 resume（default_permissions 指向自定义可写 profile）",
   runs=["exec -s read-only", "resume ①", "resume ②", "resume ③"],
   r172=["只读", "只读", "可写 ✗", "可写 ✗"], r174=["只读", "只读", "只读", "只读"],
   notes=["resume ① 把只读 profile 连同从当前配置算出的具体读路径一起存进会话。",
          "0.172 在 resume ② 判断这份带具体路径的 profile 不能直接复用，退回默认的可写 profile：touch 成功，文件真的写进了项目。",
          "0.174 遇到同样的情况，按当前配置重建读权限，写入保持关闭，网络保持受限，保存的和当前配置里的 deny 都保留。",
          "只用 sandbox_mode = \"workspace-write\" 做默认时，0.172 四轮都保持只读，没有复现。"]),
 "en": dict(title="A read-only thread across cold resumes (default_permissions is a custom writable profile)",
   runs=["exec -s read-only", "resume 1", "resume 2", "resume 3"],
   r172=["read-only", "read-only", "writable ✗", "writable ✗"], r174=["read-only", "read-only", "read-only", "read-only"],
   notes=["Resume 1 saves the read-only profile together with concrete read paths computed from the current config.",
          "On resume 2, 0.172 decides that profile cannot be reused as-is and falls back to the writable default: touch succeeds and the file lands in the project.",
          "0.174 rebuilds the read grants from the current config, keeps writes off and network restricted, and keeps denies from both sources.",
          "With plain sandbox_mode = \"workspace-write\" as the default, 0.172 stayed read-only on all four runs."]),
 "ja": dict(title="読取専用スレッドを続けてコールド resume（default_permissions が書込可のカスタム profile）",
   runs=["exec -s read-only", "resume ①", "resume ②", "resume ③"],
   r172=["読取専用", "読取専用", "書込可 ✗", "書込可 ✗"], r174=["読取専用", "読取専用", "読取専用", "読取専用"],
   notes=["resume ① は読取専用 profile を、現在の設定から計算した具体的な読取パスと一緒に保存する。",
          "0.172 は resume ② でその profile をそのまま使えないと判断し、書込可の既定に戻る。touch が成功し、ファイルが本当にできる。",
          "0.174 は現在の設定から読取許可を作り直し、書込は無効、ネットワークは制限のまま、両方の deny も残す。",
          "既定が sandbox_mode = \"workspace-write\" だけのときは、0.172 でも 4 回とも読取専用のままだった。"]),
}
def fig_ro(lang):
    t = F3[lang]; W = 760; b = [T(10, 24, t["title"], 15, bold=True, op=1)]
    x0 = 90; cw = 160; y = 44
    for i, r in enumerate(t["runs"]):
        b.append(T(x0 + i * cw + cw / 2, y + 12, r, 11, anchor="middle", bold=True, mono=True))
        if i: b.append(A(x0 + i * cw - 12, y + 40, x0 + i * cw + 6, y + 40, op=0.4))
    for j, (lab, vals) in enumerate([("0.172.0", t["r172"]), ("0.174.0", t["r174"])]):
        yy = y + 24 + j * 44
        b.append(T(10, yy + 22, lab, 12, bold=True, op=1))
        for i, v in enumerate(vals):
            c = RED if "✗" in v else GREEN
            b.append(R(x0 + i * cw + 6, yy, cw - 18, 32, c, 0.18, stroke=c))
            b.append(T(x0 + i * cw + cw / 2 - 6, yy + 21, v, 11.5, anchor="middle", bold=True, op=1))
    yy = y + 124
    for n in t["notes"]:
        for k, s in enumerate(wrap(n, 122)):
            b.append(T(10 if k == 0 else 22, yy, ("• " if k == 0 else "") + s, 10.6, op=0.85)); yy += 15
        yy += 3
    return svg(W, yy, t["title"], b)

for lang in ("cn", "en", "ja"):
    for name, fn in (("mount", fig_mount), ("exec", fig_exec), ("ro", fig_ro)):
        open(os.path.join(OUT, f"{name}-{lang}.svg"), "w").write(fn(lang))
print("ok")
