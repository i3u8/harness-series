# Agent Harness #9 — Claude Code 2.1.346 → 2.1.348 (2026-12-16 上海)
slug: claude-code-2-1-348-rm-home-guard-compact-hooks
tools: tools/cc346, cc347, cc348（npm @anthropic-ai/claude-code，各自目录，全局 claude 未动；均为原生二进制 claude.exe）
隔离：runp.sh / tui.sh 都在 bwrap 里跑：--ro-bind / /（含所有子挂载，已验证不可写）、--tmpfs /tmp、仅 sb/<case> 可写；HOME=sb/<case>/home（假家目录，含 Documents/Downloads/projects）；
      ANTHROPIC_BASE_URL=本地 mock（mock/mock.py，127.0.0.1:8853，按 "CALLBASH: <cmd>" 回 Bash tool_use，记录请求体到 logs/req*.jsonl）；HTTPS_PROXY 指向死端口，外网全拒；无真实凭证。
      e2 脚本另加 HOME 守卫（HOME 不是 sb/e2-*/home 就 exit 99）；2.1.346 不跑 rm -rf /usr 脚本。managed settings 用 bwrap --tmp-overlay /etc 临时写入。

| 实验 | 命令/脚本 | 输出 | 结论 |
| --- | --- | --- | --- |
| E0 替身探测 | runp.sh … 'CALLBASH: type -a rm; echo PATH=$PATH' | logs/probe.txt, refs/rm-stand-in-347.sh / -348.sh, refs/strings-*.txt | 346 第一个 rm=/usr/bin/rm；347/348 PATH 首位 ~/.claude/rm-guard/<hash>/rm（~350 行 sh，注释指向 src/utils/shell/rmGuard.ts）。346 包内已有 rm-stand-in-*.sh 资产但未上 PATH。347 记录固定代码词到 rm-guard/home/words，348 words='' |
| E1 命令行矩阵 | e1.sh（20 种写法 × 346/347/348，bypassPermissions） | logs/e1-346.txt, e1-347.txt, e1-348.txt | 静态检查 346 就有（rm -rf ~、bash -c、command/\rm、/bin/rm、PATH= 前缀、空变量 "/"、/usr、/home、..）；差别只在脚本(#13)和 xargs(#14)：346 删光，347/348 拒（exit 1 / 123）。find -delete、python rmtree 三版都删。cd ~ && rm -rf ./* 三版都要审批。/usr/share 三版都交给真 rm。347=348 |
| E2 脚本矩阵 | e2.sh + e2scripts/（11 个，346 vs 348） | logs/e2.txt | 348 拒：$HOME、$HOME/*、空变量、/usr、python subprocess rm；放行（删光）：/bin/rm 绝对路径、PATH 重设、env -i、shutil.rmtree；dist 正常；两条 rm 只拒第二条，脚本继续、exit 0（e2-348-12b 复核）。346 全部照删（空变量那条被 GNU rm 自己的 / 保护挡） |
| E3 临时配置目录 | CFGDIR=… runp.sh 348 e2-cfg | logs/e3.txt | CLAUDE_CONFIG_DIR 在 /tmp 下：无替身，家目录被删；放在 sb/…/cfg：替身照装照拒 |
| E4 auto mode | runp.sh … --permission-mode auto；tui.sh … auto | （终端输出见下） | 自定义 BASE_URL 下 346/347/348 一样：-p 报 auto_mode_unchecked 全拒；TUI 弹 "Auto mode can't check actions in this session"。ctrl+x y/o 放行提示未能触发（需服务端检查） |
| E5 /compact | e5.sh 346 / 348（TUI） | logs/req-compact-346.jsonl, -348.jsonl, shots/compact-*.ansi | 346 摘要消息末尾有 "Continue the conversation … without asking the user any further questions …"；348 无。自动压缩未测（mock 设大 input_tokens 未触发） |
| E7 UserPromptSubmit attachments | e7.sh（stream-json 输入带 2x2 PNG） | logs/hook-ups-346.jsonl, -348.jsonl | 348 多 attachments[{type:image, media_type, file_path}]，路径 tool-results/image-<sha256>.png（=内容 sha256），hook 时已落盘；346 无 |
| E8 managed hook 告警 | e8.sh + 手动补充（hooks/bad.sh, bad2.sh） | logs/e8.txt, logs/e8b.txt | 348：超时、命令不存在、schema 不符、hookEventName 错 → stderr Warning；exit 1、不可解析 JSON → 不告警；用户级 hook 不告警；346 一律无 |
| E9 配置恢复 | e9.sh | logs/e9.txt | 默认两版都 exit 1（坏文件移到 backups/*.corrupted.*）；348 + CLAUDE_CODE_RESTORE_CONFIG_FROM_BACKUP=1 从最新 backup 恢复并正常回复；346 设了也退出 |
| E10 MCP tasks | runp/tui + CLAUDE_CODE_DISABLE_MCP_TASKS | （终端输出） | TUI：347/348 deferred 工具多 McpTaskCheck，=1 时消失；346 无；-p 三版都无。真实 MCP tasks 未测 |
| E11 xargs 与 allow 规则 | settings allow Bash(rm *), Bash(ls *)；默认模式 -p | logs/e11.txt | 346 xargs rm 放行；347/348 要审批（-p 拒）；348 多一句改写建议 |
| E12 beta header | 直连 mock 比对 anthropic-beta | （终端输出） | 三版相同（新增 beta header 只在 Bedrock/GCP/网关路径，未测） |

截图：shots/mk.py（日志→t-*.txt，仅缩写路径与 mock 前缀）、shots/render.sh（render_term.py / ansi2png.py → shots/png/）。10 张 webp 进站点。
SVG：svg/gen.py → layers / paths / compact × cn/en/ja（3 张内联）。
草稿：draft/{cn,en,ja}.md；assemble.py 把草稿 + SVG + webp 装进 /tmp/cc348-wt（origin/master 14fc9f1 的干净 worktree），再拷入主工作区（只新增文件）。
验证：/tmp/cc348-wt npm run build 通过 2226 页；check:locale-links 2229 页扫描，0 dead；三语页各 3 SVG、10 图、hreflang zh/en/ja/x-default、外链 10 个全走 /go/，站内链接全部存在。
字数：cn 4060 汉字；en 约 4030 词（含参考）；ja 约 6500 CJK。
横向参考：refs/codex-is_dangerous_command.rs、refs/codex-0.178.0.md、refs/qwen-0.30.0.md、refs/gemini-0.74.0.md、refs/rn-34{6,7,8}.md。
