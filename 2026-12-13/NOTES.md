# Agent Harness 动态 2026-12-13 · Codex CLI 0.174.0 → 0.177.4

- slug: codex-cli-0-177-config-flag-cloud-removal-plugin-hooks
- 草稿: draft/{cn,en,ja}.md（含 {{SVG:cfg|rev|hook}} 占位）；`python3 assemble.py [site_root]` 替换内联 SVG 并把 shots/png 转 webp 拷进 public/assets/<slug>/
- 安装: tools/c174 c175 c176a22 c177（npm --prefix，全局 codex 未动）
- 环境: `source env.sh <ver> <sandbox>`（只在子 shell 里用）；mock/mock.py :18190（Responses 兼容），mock/sink.py :18999（出站代理，全拒）；mkcfg.py 写 config；proj/ 是 git 仓库（避免 untrusted directory）
- 实验: e1 -c 键检查；e2/e3/e3e 默认 reviewer 与 resume；e4 cloud/apply 删除；e5/e5b 插件 hook 信任与失效；e7 deny hook 回显；日志 logs/
- 截图: shots/mk.sh 生成 transcript → render.sh / render_term.py / ansi2png.py → shots/png/
- SVG: svg/gen.py → svg/{cfg,rev,hook}-{cn,en,ja}.svg
- 资料: refs/（release notes、PR、diff、help 文本、baseline.txt）
- 验证: wt/（基于 origin/master 659119b 的干净 worktree，只放本期 3 篇 + 9 webp）：npm run build 2202 页通过；check:locale-links 2205 页 0 dead（logs/build.log, logs/locale.log）
- 台账: /workspace/blog-pipeline/series/harness.md 已更新（改前备份 logs/harness.md.bak）
- 未 commit / push。状态：待终审
