# Agent Harness 动态 #7 · Hermes Agent 0.23.6 → 1.0.0（2026-12-09 上海）

slug: hermes-agent-1-0-unattended-guard-subagents-mcp
站点文件：src/content/blog-{cn,en,ja}/<slug>.md + public/assets/<slug>/（8 webp）。SVG 3 张内联（svg/gen.py → matrix/origin/cache-{cn,en,ja}.svg），assemble.py 组装草稿 draft/*.md。
构建：主仓库无 node_modules，在 wt/（基于 master 4ba52c3 的干净 git worktree，只拷入本期文件）pnpm install + npm run build：2173 页；check:locale-links 0 dead。

## 环境
- tools/h0236、tools/h100：tag v0.23.6 / v1.0.0 浅克隆，uv sync --frozen --python 3.14 --extra mcp。全局 hermes 未动。
- env.sh <ver> <sandbox>：隔离 HOME/HERMES_HOME/XDG，清 API key，代理 → 127.0.0.1:18999（sink.py 全回 403）。只在子 shell 里 source。
- mkcfg.sh：provider custom → mock/mock.py（127.0.0.1:18190，指令 RUN:/DELEGATE:/LOOP:）。
- killsb.sh：清掉 chat -q 带起的 gateway --idle-exit 进程。

## 实验索引
- E1 无人值守推送：e1.sh / e1b.sh → e1-h0236.txt、e1-h100.txt、e1b.txt、e1b-deny-runs.txt
- E2 子 agent 250 步：e2.sh → e2-*.txt、e2mig.txt、e2mig-before.yaml
- E3 Gemini 插件：e3.sh / e3b.sh → e3.txt、e3b.txt
- E4 登录自启：e4-svc.txt、shots/svc-*.ansi
- E5 MCP CLI 与选择器：e5.sh → e5.txt、e5-picker-config.txt、shots/mcp100-*.ansi
- E6 cache 经济学：e6_econ.py → e6-econ.txt
- 截图：shots/mk.py、mk_install.sh → shots/png → webp
- 参考：refs/（release notes、PR 正文、pr-ancestry.txt、oc246/cc339/cc340、baseline.txt）
