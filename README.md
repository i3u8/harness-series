# harness-series：Agent Harness 系列实测工作区

这里是 [redreamality.com](https://redreamality.com/) 上 **Agent Harness 动态**系列 9 篇文章的完整实验工作区，按日期分期。每期都包含当时实际使用的实验脚本、mock 模型服务、隔离沙盒配置、运行日志、截图、SVG 图和中/英/日三语草稿，读者可以照着复现文章里的结论。

所有实验都在隔离的沙盒 HOME / XDG 目录里运行，模型请求打到本机 `127.0.0.1` 上的 mock 服务，外网出口被本地 sink 代理拒绝。**没有使用任何真实 API key**，脚本和日志里出现的 `mock-not-a-real-key`、`FAKE_TOKEN`、`sk-fake-…`、`dummy…` 都是占位假值。

## 各期内容

| 目录 | 文章 | 主要内容 |
| --- | --- | --- |
| `2026-11-18` | [OpenCode 2.3 实测：子 agent、超时命令和上下文压缩都改到后台跑](https://redreamality.com/blog/opencode-2-3-background-subagents-shell-compaction/) | 安装脚本 `install.sh` / `install-v2.sh`，对照目录 `both` `cm-only` `comp*` `shellt` `subt` `noinst`，逐项记录 `t1-install.txt` … `t6-compare.txt`，`timeline.py`，OpenCode 配置 schema，草稿 `drafts/` |
| `2026-11-22` | [OpenCode 2.3.2 实测：GPT-6.2 不缓存 instructions，system prompt 改放开头的 developer 消息](https://redreamality.com/blog/opencode-2-3-2-gpt-6-2-prompt-cache-prefix/) | 本地 mock `mock/`、录制脚本 `rec.sh`、各家请求分析脚本 `analyze_*.py` `dump_inputs.py`，OpenCode 2.3.1/2.3.2 沙盒 `sb/`，Codex / Claude Code / Gemini / Qwen 对照 home，PR 与 release 资料 |
| `2026-11-25` | [OpenCode 2.4 实测：automations 能按 cron 和 MCP 事件跑任务，插件会自己更新](https://redreamality.com/blog/opencode-2-4-automations-mcp-events/) | automations 接口脚本 `api.sh` `startb.sh` `startc.sh` `tui*.sh`，MCP 握手 `mcp/`，本地 verdaccio registry 配置与自建测试包 `reg/`（插件自动升级/回退演示），日志 `logs/` |
| `2026-11-29` | [Claude Code 2.1.332 实测：MCP server 能带 skill 了，skill 里的 shell 有了专门的 hook](https://redreamality.com/blog/claude-code-2-1-332-mcp-skills-pre-skill-shell-hook/) | 索引 `NOTES.md`，`run.sh` `runp.sh` `hooks/` `mkcfg.py`，mock 录到的请求体 `logs/req-*.jsonl`，hook stdin `logs/guard-a.jsonl`，`.claude/plugins` 沙盒状态 |
| `2026-12-02` | [pi 1.7.0 实测：终端重启后会话自己回来，恢复命令带着原来的限制，安装遥测删了](https://redreamality.com/blog/pi-1-7-osc-7577-session-resume-telemetry/) | 索引 `NOTES.md`，`cache.sh` `osc.sh` `tel.sh` `ptyrun.py`，Anthropic SSE mock 与 MITM 代理 `mock/`，30 多个沙盒用例 `sb/` |
| `2026-12-06` | [Codex CLI 0.174 实测：exec 不再把审批改成 never，只读会话 resume 不再变可写，Linux 沙箱补上软链接别名](https://redreamality.com/blog/codex-cli-0-174-exec-approvals-sandbox-reasoning-summaries/) | 索引 `NOTES.md`，`e1.sh` … `e6.sh`、`sbx*.sh` `mksbx*.sh`，mock 与 sink `mock/`，各版本沙盒 `sb/`，请求日志 `logs/req/` |
| `2026-12-09` | [Hermes Agent 1.0 实测：无人值守的轮次推不了 main，子 agent 不再限 250 步，Gemini 和 MCP 目录搬出核心](https://redreamality.com/blog/hermes-agent-1-0-unattended-guard-subagents-mcp/) | 索引 `NOTES.md`，`e1.sh` `e1b.sh` `e2.sh` `e3.sh` `e3b.sh` `e5.sh` `e6_econ.py`，mock 与 MCP server `mock/`，Hermes 0.23.6 / 1.0.0 沙盒 `sb/` |
| `2026-12-13` | [Codex CLI 0.177 实测：-c 只认旧配置键，codex cloud 和 apply 已删除，插件 hook 按内容哈希信任](https://redreamality.com/blog/codex-cli-0-177-config-flag-cloud-removal-plugin-hooks/) | 索引 `NOTES.md`，`e1.sh` … `e7.sh` `mkplugin.sh` `slash.sh` `status.sh`，沙盒 `sb/`，日志 `logs/` |
| `2026-12-16` | [Claude Code 2.1.348 实测：脚本里的 rm -rf ~ 也会被拦，/compact 后不再催模型「别问直接干」](https://redreamality.com/blog/claude-code-2-1-348-rm-home-guard-compact-hooks/) | 索引 `NOTES.md`（E0–E12 实验表），`e1.sh` `e2.sh` `e2scripts/` `e5.sh` `e7.sh` … `e9.sh` `runp.sh`（bwrap 隔离），rm 替身脚本 `refs/rm-stand-in-*.sh` |

每期目录的常见结构：

- `NOTES.md`：该期实验索引（脚本 → 输出 → 结论）
- `env.sh` / `envoc.sh`：把 HOME、XDG、各家 API key 隔离到 `sb/<用例>/` 的环境脚本
- `mock/`：本地 mock 模型服务、MITM 代理或出站 sink
- `sb/`、`sbx/`：各实验用例的沙盒状态（配置、会话记录、数据库）
- `logs/`：运行日志和 mock 录到的原始请求
- `shots/`：终端截图（png/webp）和文本 transcript（txt/ansi）；`render_term.py` `ansi2png.py` 负责渲染
- `svg/`：文章插图及生成脚本 `gen.py`
- `draft/` 或 `drafts/`：中/英/日草稿，`assemble.py` 把 SVG 和截图组装进站点
- `refs/`：release notes、文档、`--help` 输出、二进制 strings 等参考资料
- `tools/`：只保留各版本 CLI 的 `package.json` / `package-lock.json`，用来还原当时安装的版本

## 复现步骤

### 1. 克隆

脚本里写死了原始路径 `/workspace/harness-series`，最省事的做法是克隆到同一路径（没有权限时可以建软链接）：

```bash
git clone https://github.com/redreamality/harness-series.git /workspace/harness-series
# 或者：
# git clone https://github.com/redreamality/harness-series.git ~/harness-series
# sudo mkdir -p /workspace && sudo ln -s ~/harness-series /workspace/harness-series
cd /workspace/harness-series
```

移交前的旧地址 `github.com/i3u8/harness-series` 会自动跳转到新地址。

### 2. 准备环境

- Linux x86_64，Node.js + npm（安装各版本 CLI），Python 3（mock 服务、分析与渲染脚本）
- 需要时：`tmux`、`bubblewrap`（`bwrap`，2026-12-16 用）、`verdaccio`（2026-11-25 本地 registry）、`uv` + Python 3.14（2026-12-09 Hermes）
- 截图渲染用到 Pillow 等 Python 包时按报错补装即可

### 3. 安装当期被测工具

进入对应日期目录，在每个 `tools/<名字>/` 下执行 `npm install`（有 `package-lock.json` 时用 `npm ci`），例如：

```bash
cd 2026-12-16
for t in tools/cc346 tools/cc347 tools/cc348; do (cd $t && npm ci); done
```

各期 `tools/` 里锁定的版本：

| 期 | 安装目录与版本 |
| --- | --- |
| 2026-11-18 | `tools/`：claude-code 2.1.327、gemini-cli 0.68.0、codex 0.169.1、qwen-code 0.28.0；OpenCode 2.3.x 用 `install.sh` 安装 |
| 2026-11-22 | `tools/oc231`：@opencode/cli 2.3.1；`tools/oc232`：2.3.2；`tools/others`：claude-code 2.1.330、gemini-cli 0.70.0、codex 0.171.0、qwen-code 0.28.3 |
| 2026-11-25 | `tools/oc241`：@opencode/cli 2.4.1；`tools/cmp`：claude-code 2.1.331、gemini-cli 0.71.1、codex 0.172.0、qwen-code 0.28.4、amp |
| 2026-11-29 | `tools/cc330`、`tools/cc332`：claude-code 2.1.330 / 2.1.332；`tools/peers`：pi 1.7.0、gemini-cli 0.71.1、codex 0.172.0、opencode 2.4.2、qwen-code 0.29.0 |
| 2026-12-02 | `tools/p161`、`tools/p170`：@earendil-works/pi-coding-agent 1.6.1 / 1.7.0 |
| 2026-12-06 | `tools/c172` `c173` `c174`：@openai/codex 0.172.0 / 0.173.0 / 0.174.0；`tools/peers`：claude-code 2.1.337、pi 1.8.0、gemini-cli 0.72.0、opencode 2.4.5 |
| 2026-12-09 | Hermes Agent 源码克隆（未随仓库发布）：`git clone --depth 1 --branch v0.23.6 https://github.com/NousResearch/hermes-agent tools/h0236`，`v1.0.0` 同理放到 `tools/h100`，然后 `uv sync --frozen --python 3.14 --extra mcp` |
| 2026-12-13 | `tools/c174` `c175` `c176a22` `c177`：@openai/codex 0.174.0 / 0.175.0 / 0.176.0-alpha.22 / 0.177.4 |
| 2026-12-16 | `tools/cc346` `cc347` `cc348`：claude-code 2.1.346 / 2.1.347 / 2.1.348 |

### 4. 启动 mock，按索引跑实验

1. 先看该期的 `NOTES.md`（前三期没有 NOTES，直接看脚本名和 `t*.txt` 记录）。
2. 启动 `mock/` 里的 mock 服务（以及 sink / MITM 代理），端口见 `env.sh` 和 mock 脚本。
3. 在子 shell 里 `source env.sh <版本> <沙盒名>`，再运行对应的 `e*.sh`、`runp.sh` 等脚本。
4. 对照 `logs/`、`shots/` 里保存的原始输出。

`2026-12-02/mock/` 的 MITM 代理原本用自签 CA 和 `github.com` / `pi.dev` 的测试证书；这些 `*.key` / `*.pem` 文件出于安全考虑没有发布，需要时用 openssl 自行生成同名文件，例如：

```bash
cd 2026-12-02/mock
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.pem -days 365 -subj "/CN=harness-mock-ca"
```

`2026-11-25/reg/` 本地 verdaccio 的 `htpasswd` 和 `.npmrc-pub` 同样没有发布；registry 只监听 `127.0.0.1:4873`，需要发布测试包时自行 `npm adduser --registry http://127.0.0.1:4873`。

### 5. 下载大文件（Release v1.0.0）

以下实验产物体积较大，没有放进 Git，而是打包在 [Release v1.0.0](https://github.com/redreamality/harness-series/releases/tag/v1.0.0) 的 `harness-series-large-artifacts.tar.gz` 里，内部路径与仓库一致：

- `2026-11-18`、`2026-11-22`、`2026-11-25`、`2026-11-29` 各沙盒里的 OpenCode 会话数据库 `opencode.db`
- `2026-11-22/codex-home2/sessions/2026/11/22/rollout-*.jsonl`：Codex 会话记录（213 MB）
- `2026-11-29/refs/strings-330.txt`、`strings-332.txt`：Claude Code 2.1.330 / 2.1.332 二进制 strings

```bash
cd /workspace/harness-series
gh release download v1.0.0 --repo redreamality/harness-series
sha256sum -c SHA256SUMS.txt
tar -xzf harness-series-large-artifacts.tar.gz
```

不下载也不影响阅读脚本、日志和截图，只是少了这些原始数据库和 strings 文件。

## 没有包含的内容

为了让仓库干净、可直接浏览，以下内容没有发布：

- 可重建的安装产物：各期 `tools/*/node_modules`、Codex / Claude Code / OpenCode 二进制、`2026-11-18/opencode-linux-x64.tar.gz`、`2026-12-09/tools/uvcache` `uvpy`、Hermes Agent 源码克隆 `tools/h0236` `tools/h100`
- 缓存：npm `_cacache`、pnpm store、各沙盒 `cache/` 目录、Codex 自动下载的 `.codex/packages/`
- 站点构建用的 git worktree `2026-12-13/wt/`（redreamality.com 站点源码副本）
- `2026-11-25/reg/storage/`：verdaccio 缓存的 npm 包
- 嵌套的 `.git` 目录
- 凭据类文件：`*.key`、`*.pem`、`auth.json`（内容只是空对象 `{}` 或 `mock-not-a-real-key`）、`secrets/.env`（内容 `TOKEN=abc`）、`reg/htpasswd`、`reg/.npmrc-pub`

## 许可

实验脚本、日志、截图和草稿版权归 redreamality 所有。`refs/` 和沙盒中包含的第三方 CLI 文档、插件、skills 片段版权归各自项目所有，仅作实验记录引用。
