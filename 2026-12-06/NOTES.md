# 2026-12-06 Agent Harness 动态 · Codex CLI 0.172.0 → 0.174.0 实测索引

- 文章 slug：`codex-cli-0-174-exec-approvals-sandbox-reasoning-summaries`（series: agent-harness，pubDate 2026-12-06T09:30:00+08:00）
- 站点文件：`/workspace/redreamality.github.io/src/content/blog-{cn,en,ja}/codex-cli-0-174-exec-approvals-sandbox-reasoning-summaries.md`；图片 `public/assets/codex-cli-0-174-exec-approvals-sandbox-reasoning-summaries/`（9 webp）；3 张 SVG（exec / ro / mount）内联
- 草稿源：`draft/{cn,en,ja}.md`（含 `{{SVG:exec|ro|mount}}` 占位），`python3 assemble.py` 组装写入站点
- 字数（`python3 count.py`）：cn 4157 汉字；en 正文 3665 词（含参考 3903）；ja 6539 CJK
- 0.173.0 也是正式版（GitHub 2026-12-02T02:16Z / npm 02:23Z），所以三版都测了，文章按 0.172→0.174 写、覆盖 0.173
- 未用任何真实凭证（MOCK_KEY 假 key）；mock 只监听 127.0.0.1；所有外发连接被 sink 拒绝（403），未出网。全局 codex 未动

## 环境
- `tools/c172`、`tools/c173`、`tools/c174`：`npm i --prefix . @openai/codex@0.172.0 / 0.173.0 / 0.174.0`
- `tools/peers`：claude-code 2.1.337、gemini-cli 0.72.0、@opencode/cli 2.4.5、pi 1.8.0（只读 --help，`refs/peer-*-help.txt`）
- `env.sh <ver> <sandbox>`：HOME / CODEX_HOME / XDG_* 隔离到 `sb/<sandbox>/`，清空各家 API key，HTTPS_PROXY→127.0.0.1:18899（sink），NO_PROXY=127.0.0.1
- `mkcfg.py <home> <tag> custom|openai [额外行]`：写 config.toml，mock URL `http://127.0.0.1:18090/t/<tag>/v1`，关更新检查/analytics/feedback，信任 proj
- `mock/mock.py`：Responses SSE mock（18090），请求落 `logs/req/<tag>/`；prompt 含 `RUN:<cmd>` 回 exec_command，`ESC` 要 require_escalated，`THINK` 回推理摘要
- `mock/sink.py`：出站 sink（18899），每个 CONNECT 记 `logs/sink.jsonl` 并回 403（共拦下 github.com 55、api.github.com 38、chatgpt.com 37、raw.githubusercontent.com 9）
- `an.py`：逐请求一行分析（UA、reasoning、stream_options、exclude 头、工具数、approval、sandbox_mode、写路径）

## 测试与证据
| 主题 | 脚本 | 证据 |
| --- | --- | --- |
| banner / 请求矩阵（版本 × provider） | `e1.sh` | `logs/e1-*.out`、`logs/req/` |
| 显式推理摘要 detailed / none | `e2.sh` | `logs/e2-*.out` |
| exec 默认审批：0.172/0.173 never，0.174 on-request + WARNING；提权被拒文案 | `e3.sh`、`e6.sh` | `logs/e3.txt`、`logs/e6-*.txt`、`shots/t-exec-approval.txt` |
| auto_review（Guardian 4 次请求、非 JSON 判失败不执行） | `e6.sh` | `logs/e6-174.txt`、`logs/req/` |
| resume 继承审批（0.172 回落 never，0.174 保持 on-request；-c never 持久化） | `e4.sh` | `logs/e4-*.txt`、`shots/t-resume-inherit.txt` |
| 只读 resume（perm 档 0.172/0.173 第二次翻成 workspace-write；0.174 四次都只读；ws 默认不复现） | `e5.sh <ver> ws\|perm` | `logs/e5-*.txt`、`shots/t-readonly.txt` |
| Linux 沙箱符号链接别名（sbx5/sbx2 复现，0.174 拒绝；sbx/sbx3/sbx4 不复现） | `mksbx*.sh`、`sbx*.sh` | `logs/sbx*-*.txt`、`shots/t-sandbox.txt` |
| 请求头 x-codex-exclude / exclude-stream-fields、sequential_cutoff | `e1.sh`、`an.py` | `shots/t-request.txt` |
| TUI：/config Sessions、摘要选择器、/status 三页签、--cloud | `tui.sh`、`drive.sh`（每次独立 `tmux -L <tag>` + `env -i`） | `shots/tui174-*.ansi`、`logs/cloud.txt`、`shots/t-install.txt` |
| 官方依据 | — | `refs/pr-*.md`、`refs/files-*.txt`、`refs/patch-*.diff`、`refs/doc-*.md`、`refs/cfgref.txt`、`refs/*-help-*.txt`、`codex173.md`、`codex174.md` |
| 基线核对 | gh / npm | `refs/baseline.txt` |

截图：`shots/mk.sh` 生成 `t-*.txt` 转写，`render_term.py` / `ansi2png.py` 出 PNG（`shots/png/`），转 webp 放站点 assets。SVG：`svg/gen.py` 生成 `{exec,ro,mount}-{cn,en,ja}.svg`（PNG 预览同目录）。

## 未测
Cloud 会话 / Agent Command Center / /diff 与重连（需 ChatGPT 登录）；真实服务端对 sequential_cutoff 与 exclude 头的处理、TUI 摘要的实际渲染；HTTPS /models 发现、插件签名、异步子代理消息；Windows junction 修复；codex fork。

## 校验
- `pnpm build` 通过（2158 页，`logs/build.log`）；`npm run check:locale-links` 0 dead（2161 页扫描，`logs/locale-links.log`）
- 站内链接与 assets 路径逐条对 dist / public 校验无缺失；ja 只链 ja 已有页面，其余链英文版
- `check-prose-rhythm.mjs`：cn 短句串 0、bookkeeping 0；en 0/0；ja 该脚本按汉字计长，误报与上期同量级（22），bookkeeping 0
- 无破折号；en 无裸 `$` 金额
- 未 commit、未 push
