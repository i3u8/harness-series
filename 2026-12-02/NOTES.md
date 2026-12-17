# 2026-12-02 Agent Harness 动态 · pi 1.6.1 → 1.7.0 实测索引

- 文章 slug：`pi-1-7-osc-7577-session-resume-telemetry`（series: agent-harness，pubDate 2026-12-02T09:30:00+08:00）
- 站点文件：`/workspace/redreamality.github.io/src/content/blog-{cn,en,ja}/pi-1-7-osc-7577-session-resume-telemetry.md`，图片 `public/assets/pi-1-7-osc-7577-session-resume-telemetry/`（10 webp）；3 张 SVG 内联在正文里
- 草稿源：`draft/{cn,en,ja}.md`（含 `{{SVG:flow|flags|matrix}}` 占位，组装时用 `svg/{name}-{lang}.svg` 替换）
- 字数：cn 4859 汉字；en 正文 3466 词（含参考 3553）；ja 7934 CJK 字符（`python3 count.py`）
- 未用任何真实凭证；mock 和 MITM 代理都只监听 127.0.0.1，代理对所有外发请求回 204，不真正出网

## 环境
- `tools/p161`、`tools/p170`：`npm i --prefix . @earendil-works/pi-coding-agent@1.6.1 / @1.7.0`
- `env.sh <161|170> <sandbox>`：隔离 HOME / XDG_* / PI_CODING_AGENT_DIR 到 `sb/<sandbox>/`；HTTPS_PROXY 指向 `mock/mitm.py`（proxy 用户名作 case 标签），NODE_EXTRA_CA_CERTS=`mock/ca.pem`；清掉各家 API key
- `mkcfg.py`：写 models.json（provider `mock` = anthropic-messages @ 127.0.0.1:18787，模型 claude-mock-plain / -effort（supportsMidConvoEffort）/ -tools（+supportsMidConvoToolChanges）；provider `mockor` 的 baseUrl 带 openrouter.ai 路径，用来看归属头）和 settings.json
- `mock/mock.py`：Anthropic SSE mock（18787），消息含 `CALLBASH:<cmd>` 时回 bash 工具调用；`MOCK_LOG` 记录请求体与头
- `mock/mitm.py`：MITM 代理（18888），记录到 `logs/mitm.jsonl`

## 测试与证据
| 主题 | 脚本 | 证据 |
| --- | --- | --- |
| OSC 7577 上报 / clear / SIGHUP / 无 token / 短 flag | `ptyrun.py` + `osc.sh` | `logs/osc-osc-*.txt`、`logs/pty-osc-*.raw`、`logs/req-osc-*.jsonl`、`shots/t-osc.txt` |
| token 是否进子进程环境 | `toolres.py` | `shots/t-token-child.txt` |
| --agent-dir 恢复（1.6.1 失败 / 1.7.0 恢复 7 条） | tmux 手测 | `shots/t-agentdir.txt`、`shots/tui-161-exit.ansi` |
| 不带 flag 恢复（tools/system prompt 跟会话，-nc 失效） | tmux 手测 | `logs/req-resume*.jsonl`、`logs/req-nc.jsonl`、`shots/t-nc.txt` |
| 安装遥测 / 版本检查 / fd 下载 / PI_OFFLINE | `tel.sh` | `logs/mitm.jsonl`、`shots/tel-*.ansi`、`shots/t-telemetry.txt`、`shots/t-install.txt` |
| 归属头 | print 模式 + mockor | `logs/req-attr.jsonl`、`shots/t-attr.txt` |
| mid-convo effort / 工具增删对请求前缀的影响 | `cache.sh` + `cmpcache.py` | `logs/req-cache-*.jsonl`、`shots/t-cache.txt` |
| 横向对比（OSC 7577 字符串、resume 入口） | grep 安装包 / help | `refs/peers/`、`refs/*-help.txt` |
| 官方依据 | — | `refs/rel-1.7.0.md`、`refs/rel-1.6.1.md`、`refs/terminal-setup.md`、`refs/settings.md`、`refs/codemode.md` |

截图：`shots/mk.sh` 生成 `t-*.txt` 转写，`render_term.py` / `ansi2png.py` 出 PNG，再转 webp 放到站点 assets。SVG：`svg/gen.py`。

## 未测
真实 Rex 终端与信任规则匹配；带 flag 会话换目录打开后的撤销（只看了源码）；Copilot 路由与真实缓存命中、cache warming 计费；Responses API configuration_update；codemode 生图、默认模型更换；其他家的真实会话恢复和遥测请求（只看包内字符串和文档）。

## 校验
- `pnpm build` 通过（2130 页，`logs/build.log`）；`pnpm check:locale-links` 0 dead（`logs/locale-links.log`）
- 未 commit、未 push
