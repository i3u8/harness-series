---
title: "Hermes Agent 1.0 tested: unattended turns can't push to main, subagents lose the 250-step cap, Gemini and the MCP catalog leave core"
description: "Nous Research shipped Hermes Agent v1.0.0, The Olympus Release, on 2026-12-08. Coming from 0.23.6, what actually changes is a handful of defaults: turns nobody is watching (cron, webhooks, Kanban wakes) refuse to merge PRs or push to main; subagents have no step cap; the installer's start-at-login question now defaults to Yes; the Gemini provider becomes the google plugin; the built-in MCP catalog and hermes mcp install are gone. I installed 0.23.6 and 1.0.0 side by side, compared them case by case against a local test model, and lined the results up against Codex CLI, OpenCode and Claude Code."
author: Remy
pubDate: 2026-12-09T09:30:00+08:00
lang: en
translatedFrom: hermes-agent-1-0-unattended-guard-subagents-mcp
tags:
  - ai-agents
  - agent-harness
  - ai-coding
  - security
  - developer-tools
series: agent-harness
---

**The short answer:** Hermes Agent v1.0.0 came out on 2026-12-08 at 12:23 UTC. [1] The release notes are long, but several headline items (self-managing prompt cache, continuing subagents after a crash, a one-question `hermes setup`, restarts that wait for your work) already shipped in the 0.23.x patch tags. If you run 0.23.6 today, upgrading to 1.0 changes five behaviors. First, turns that Hermes starts by itself (cron, webhooks, Kanban wakes, a subagent result returning to its parent chat) can no longer merge PRs, publish releases, or push to `main` or `master`. Commands you type yourself are unaffected. Second, subagents no longer stop at 250 steps, and a `max_iterations: 250` line in your old config is deleted on first run. Third, on a new install the installer asks "Run Hermes in the background at login?" and the default answer flips from No to Yes. Fourth, `provider: gemini` now needs a separate `google` plugin. Fifth, the 66-entry built-in MCP catalog and `hermes mcp install` are gone, replaced by `hermes mcp add` and a new `/mcp` picker.

Should you upgrade? If Hermes touches Git repositories from cron or webhooks, yes. That guard is the most useful change in this release. If you depend on Gemini, script `hermes mcp install`, or run on an offline machine, prepare with the table below first.

| Your situation | What to do |
| --- | --- |
| You want to upgrade | Existing installs: `hermes update`. New installs: `curl -fsSL https://hermes-agent.nousresearch.com/install.sh \| bash`, or Docker `nousresearch/hermes-agent:stable`. Afterwards `hermes --version` should print `Hermes Agent v1.0.0` |
| A cron or webhook job needs to push to `main` | It is blocked by default. To allow it, set `approvals.cron_mode: approve` in `config.yaml` (webhooks, API platforms and wake turns use `approvals.unattended_mode`) |
| Subagents bill per token and you fear runaways | Put a positive integer in `delegation.max_iterations`. The migration deletes the line only when the value is exactly 250, so pick another number if you want to keep a cap |
| New install, and you don't want Hermes resident at login | Answer `n` at the prompt, or pass `--no-gateway-service` to the install script. If it is already installed, run `hermes gateway uninstall --decline` |
| `model.provider` is `gemini` | Run `hermes plugins install google` first. With default settings Hermes fetches the plugin from GitHub on first start; an offline machine just fails with `Unknown provider 'gemini'` |
| Your scripts call `hermes mcp install <name>` | Switch to `hermes mcp add <name> <url>` or `hermes mcp add <name> -- <command>`. Servers installed earlier from the catalog keep working |
| You use Desktop with Hermes Cloud and want the cloud agent to act on this computer | Turn it on under Settings → Machines → Your computer, choosing Ask every time or Always allow. It is off by default |

{{SVG:matrix}}

## What 1.0 adds on top of 0.23.6

The v1.0.0 notes cover everything since v0.23.0 and say the release rolls up and fully documents the v0.23.1 through v0.23.6 patch tags. [1] The 0.23.6 notes themselves were short: Feishu, QQ Bot, DingTalk and Weixin became plugins, two memory providers were removed, and the rest was deferred to the curated notes for v0.24.0. [2] The next version number turned out to be 1.0.0. So when you read the 1.0 highlights, separate what you already have on 0.23.6.

Comparing each PR's merge commit with the v0.23.6 tag, these were already in 0.23.6: the prompt cache's `cache_ttl: auto` and keep-alive decision (#156101), continuing an interrupted subagent with `delegate_task(action="continue")` (#154163), the one-question `hermes setup` with a free start (#157746), restart-when-idle (#155532), and most of adding a messaging channel without restarting the gateway (#160180). The `delegation.auto_resume` setting and `hermes update --force` also exist in 0.23.6's default config and CLI.

The changes merged after 0.23.6 that affect harness behavior are these:

- **Unattended turns cannot write to remote repositories (#163453, #163681, #163433).** The first section below covers this.
- **Subagents have no step cap by default (#164764).** A config migration deletes the old 250.
- **The installer sets up a start-at-login service by default (#165216).** There is a new `hermes gateway service-status --json`.
- **The Gemini provider moved to the `google` plugin.** The 1.0 notes do not list it in the body. It appears only in the test-waiver note at the top of the release page (#166103).
- **The MCP catalog is deleted and the CLI trimmed (#148223, #163637), plus a new `/mcp` picker (#163891).** The first two PRs are not in the notes' upgrade section.
- **A remote agent can execute on your computer (#165743).** Desktop only, off by default.
- **The check for compacting before the cache expires runs every 30 seconds instead of every 300 (#164246).**

The redesigned Desktop and Webapp are on by default, and the plugin catalog grew from 1,051 to 2,918 entries. Those are part of 1.0 too, but they don't change how the agent behaves in a terminal, so this post skips them. [1]

![Both versions installed in separate folders: version output for 0.23.6 and 1.0.0, and the difference in hermes mcp subcommands](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/install.webp)

## Turns nobody watches can no longer push to main

Start with how Hermes is used. It is a coding agent in a terminal, but it also sits in channels like Telegram and Discord, runs scheduled jobs, receives webhooks, and hands work to itself through Kanban cards. Many turns begin without a person: a cron job fires, a finished Kanban card wakes the chat subscribed to it, or a background subagent's result comes back to its parent chat. Nobody is there to press "approve" in those turns.

0.23.6 already had one layer of protection. `approvals.cron_mode` defaults to `deny`, so a command flagged as dangerous in a cron job is refused at once. The gap was that remote repository writes matched no dangerous-command rule. `git push origin main` and `gh pr merge` were not dangerous by any rule, so they ran with nobody watching. The description of #163453 includes a live repro: a finished Kanban card woke a DM, and in that woken turn the agent ran `gh pr merge 60 --squash --delete-branch` with no prompt at all. [3]

1.0 records where each turn came from (`turn_origin`). Cron, webhooks and API platforms were already unattended contexts. This release adds three more origins: Kanban wakes, background process notifications, and subagent results. In any of those contexts, when `approvals.cron_mode` or `approvals.unattended_mode` is `deny` (the default), these commands are refused:

- `gh pr merge`
- `gh release create` and `gh release delete`
- `gh api` write requests (`-X POST` and similar methods, REST field flags, GraphQL mutations)
- `git push` to `main` or `master`, including `HEAD:main`, `+main`, `:main`, `--delete main`, `--all` and `--mirror`

Wrappers such as `timeout 5` and `sh -c "..."` are peeled before the check. Feature-branch pushes still run. Sessions with a person present behave exactly as before, and your own `hermes chat -q` counts as a person being present. [3]

{{SVG:origin}}

I used a local bare repository as `origin` and had the test model request four commands in turn inside one cron job, once per version. The control was the same `git push origin main` through `hermes chat -q`.

![The same commands: 0.23.6's cron pushed main; 1.0.0 blocked push origin main and the sh -c wrapped HEAD:main, pushed feature-x, and still pushed with a bare git push](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/unattended-push.webp)

The results match the PR description, with one gap you should know about:

- `hermes chat -q` pushing `main`: both versions pushed.
- `git push origin main` in cron: 0.23.6 pushed. 1.0.0 returned `BLOCKED: Command writes to a remote repository (git push to main/master (default branch)) but cron jobs run without a user present to approve it.` and told the model not to retry by another route.
- `sh -c 'git push origin HEAD:main'` in cron: both blocked it, and both said "shell command via -c/-lc flag", meaning `sh -c` itself counts as dangerous. With a wrapper that isn't dangerous, `timeout 20 git push origin HEAD:main`, 0.23.6 pushed and 1.0.0 recognized the remote write inside and blocked it.
- Pushing `feature-x` in cron: both pushed.
- A bare `git push` in cron while `main` is checked out: both pushed. The target branch is not visible in the command, and the PR lists this as not covered. [3]

One more detail helps with operations. When every tool call in a cron run is refused, 1.0 marks the run as failed. `hermes cron runs` shows `failed` and "Every tool call in this run was refused before it ran". A blocked job does not quietly show up as a success.

There are two ways to allow these writes. The broad one is `approvals.cron_mode: approve` in `config.yaml`. I tested it, and with that line the same `timeout 20 git push origin HEAD:main` went through. The narrow one is to put the rule description from the parentheses of the block message, for example `git push to main/master (default branch)`, into `command_allowlist`. The source comments say each kind of write has its own key, so allowing a merge does not allow a push to main. I did not test this one.

The PR's other not-covered cases are worth noting too: aliases set with `git config alias.*` or `gh alias set`, the glued `git --git-dir=/x` form, `gh api graphql --input file.json` (the mutation is in the file), container backends such as Docker (they skip every command guard by design), and a `hermes chat -q` started inside an unattended turn. The last one is the easiest to abuse. If the woken turn runs `hermes chat -q "..."`, the child process counts as having a person present. [3]

I think the design is right. Hermes decides by who started the turn, not by a flag you must remember on each entry point. An agent that lives in messaging channels and schedules its own jobs would eventually miss an entry point under the flag approach. But this is command-text detection. It stops a model overstepping by accident, not a deliberate bypass. What actually keeps `main` safe is still branch protection on the remote and a token scoped to the repositories and permissions the job needs.

The previous post in this series covered [Codex CLI 0.174's exec approvals](/blog/codex-cli-0-174-exec-approvals-sandbox-reasoning-summaries/). Side by side:

| Harness | What happens when nobody is watching |
| --- | --- |
| Hermes Agent 1.0.0 | Decided by turn origin. Cron, webhook and wake turns refuse dangerous commands by default, and also refuse PR merges, releases, `gh api` writes and pushes to `main` or `master` |
| Codex CLI 0.174.0 | Decided by approval policy. `codex exec` follows the configured `on-request` and rejects escalation requests on the spot. No rule targets Git remote writes |
| OpenCode 2.4 | An automation's shell permission is checked when it is created. After the rule changes to deny, new ones are refused and existing ones keep running (tested on 2.4.1, see [OpenCode 2.4 automations](/blog/opencode-2-4-automations-mcp-events/)) |
| Claude Code | `claude -p` follows `--permission-mode` and `--permission-prompts`. With `none`, anything that would prompt is refused |

OpenCode and Hermes differ the most. One checks when the job is created, the other checks every command as it runs. The cost of the second is one more check per command. The benefit is that when you change the rules, jobs already scheduled follow the new rules at once.

## Subagents no longer stop at 250 steps

0.23.6 subagents had a hard cap of 250 steps (one model call plus the tool calls it makes counts as one step). The main agent lost its cap months ago. #164764 gives subagents the same default: no cap unless you set a positive integer in `delegation.max_iterations`. [4]

To test it, the parent delegates one subagent, and the test model makes the subagent call `terminal` 260 times before it answers.

![0.23.6 cut the subagent at 250 steps and the parent got status=completed with exit_reason=max_iterations; 1.0.0 ran all 260; the old 250 in config became null after the first run](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/subagent-step-cap.webp)

0.23.6 printed "Iteration budget exhausted (250/250)" at step 250, asked the model for a summary, and returned the result to the parent when the summary failed. Note that the returned `status` is `completed`. Only `exit_reason: max_iterations` and `truncated: true` say the job was not finished. If your parent prompt only looks at `status`, it will think the work is done. 1.0.0 ran all 260 steps and returned `exit_reason: completed`.

The upgrade includes a config migration. If `delegation.max_iterations` equals the old default of exactly 250, the first run deletes it, and any other value is kept. I ran `hermes chat -q` once on 1.0 with a config at `_config_version: 56` that set 250. Afterwards `hermes config get delegation.max_iterations` returned `null` and the version became 57. If 250 was a deliberate choice, change it to 249 or 300 before upgrading and the migration leaves it alone.

No step cap does not mean no safety net. The PR lists the guards that remain: the heartbeat monitor steps in when a subagent is idle for 450 seconds or stuck in one tool for 1,200 seconds, and `delegation.child_timeout_seconds` adds an inactivity timeout (default 0, off). [4] These catch a stuck subagent. They do not cap spending. A subagent that works on every step but never finishes will keep running under 1.0.

There is also an asymmetry. The quick path in `hermes setup` "applies recommended defaults" and writes `agent.max_turns: 150` to your config. So the main agent stops at 150 steps while the subagents it delegates have no cap. If you pay per token, I would set an explicit number for both.

## The installer now defaults to starting Hermes at login

The Hermes gateway is a long-running process. Messaging channels, scheduled jobs and the phone connection all depend on it. The 0.23.6 installer only asked about a start-at-login service when you had already configured a messaging platform, and the default answer was No. #165216 makes it ask whether or not a platform is configured, defaults to Yes, and rewords the prompt to "Run Hermes in the background at login? Routines and phone connections work without opening Hermes." [5]

After setup, the install script runs `hermes gateway install --if-missing`. I ran it on both versions:

![0.23.6 skipped because no messaging platform was connected; 1.0.0 asked [Y/n], recorded decline after n, and service-status reports that choice](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/login-service.webp)

After answering `n`, 1.0 writes `gateway.service_install_choice: decline` to the config and does not ask again. The new `hermes gateway service-status --json` prints one JSON line with `available`, `backend` (`systemd` on Linux), `installed`, `enabled` and `choice`, which is handy in a health-check script. 0.23.6 has no such subcommand.

The PR lists what stays the same: `--non-interactive` installs, CI, Docker, Nix, Termux and Desktop windows connected to a remote machine never install or change a system service. A non-interactive install that wants the service must pass `--install-gateway-service`. [5] To decline up front during an interactive install, pass `--no-gateway-service` to the install script. It records decline before setup runs.

This change only makes sense together with the cron guard. Hermes 1.0 wants to be an agent that is always on, running your scheduled jobs and channels in the background from login. Being resident by default turns more turns into unattended turns, so what those turns may do had to be tightened first.

## Gemini and the MCP catalog moved out of core

Both of these used to come with the install and now need a separate step. They are the most likely to break right after an upgrade.

Gemini first. I ran `hermes chat -q hello` with a config that only set `model.provider: gemini` and a fake `GEMINI_API_KEY`, while a local proxy refused all outbound requests:

![0.23.6 called generativelanguage.googleapis.com directly; 1.0.0 said Unknown provider 'gemini' and pointed at the google plugin; with automatic installs allowed it first tried to fetch the plugin from GitHub](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/gemini-plugin.webp)

0.23.6 has Gemini built in and connects straight to `generativelanguage.googleapis.com`. With `security.allow_lazy_installs: false`, 1.0.0 makes no request to Google, prints "Unknown provider 'gemini'", and suggests `hermes plugins install google`. The default for `allow_lazy_installs` is `true`. In that case 1.0.0 first tries to fetch the plugin from `github.com/NousResearch/hermes-official-plugins` and shows the same error only if the fetch fails. Online machines will barely notice. Offline machines, or corporate networks where outbound access needs approval, should install the plugin in advance.

Now MCP. 0.23.6 shipped a 66-entry MCP catalog. `hermes mcp install deepwiki` installed a server in one command, and a bare `hermes mcp` opened that catalog. 1.0 deletes it entirely (#148223): 22 entries are already hosted Nous connectors, 33 are moving to Composio toolkits, 9 need a manual `hermes mcp add <name> --url …`, and the two local servers (Unreal Engine, n8n) became official plugins. [6] Then #163637 removed the transitional `install`, `catalog` and `picker` subcommands. [7] Neither PR appears in the 1.0 upgrade notes.

![0.23.6 supports mcp install but has no enable, disable or --json; on 1.0.0 install is gone, and add with --, enable, disable and list --json are new](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/mcp-cli.webp)

I compared the two versions with a local stdio server that has two tools, `echo` and `add`:

- `hermes mcp install deepwiki`: 0.23.6 installed it and wrote the config. 1.0.0 said "'install' is not a `hermes mcp` command" and exited with code 2.
- `hermes mcp add demo -- <command> <args>`: only 1.0.0 accepts it. The older `--command … --args …` form still works on 1.0.0.
- `hermes mcp disable demo`, `enable demo` and `list --json`: only 1.0.0 has them. In `list`, the status column changes from "✓ enabled" to "✗ disabled", and the config gets `enabled: false`.
- Servers installed from the old catalog (such as deepwiki above) live in `mcp_servers` and load normally on 1.0.

On 1.0, a bare `hermes mcp` (or `/mcp` in a chat) opens a three-level picker: choose a server, then view tools, reconnect, disable, sign in or sign out, and finally a tool checklist. Unticking a tool writes `tools.include` to the config, and open sessions pick it up without a reconnect. [8]

![The 1.0.0 hermes mcp picker: demo, View tools; after unticking add, the config keeps only include: [echo]](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/mcp-picker.webp)

MCP servers bundled inside plugins can now be disabled here too. In 0.23.6 the REST endpoint returned 409 for them and Desktop had no switch. [8]

## A remote agent acting on your computer: off by default

This is the first highlight in the 1.0 notes. When the agent runs on a Hermes Cloud machine, an SSH host or a remote URL, it can run terminal commands and read and write files on the computer where Desktop is open. [1] It exists only in Desktop (Electron), so I did not test it. The points below come from the 1.0.0 source and the #165743 description. [9]

- The setting lives in `user-device.json` in Desktop's user data folder. A missing or unreadable file counts as mode `off`. The choices are Ask every time (an Allow once, Allow for this chat or Deny card in the chat) and Always allow.
- Desktop declares your computer only when it is connected to another machine. The Webapp, and Desktop talking to its own local gateway, never offer the option.
- The model's `terminal`, `read_file`, `write_file`, `patch` and `search_files` tools get a `device` parameter. `agent` is the default and `user` means your computer. Dangerous-command approvals still apply.
- Commands run on your computer get an environment with variables removed when the name contains `TOKEN`, `SECRET`, `PASSWORD`, `PASSWD` or `CREDENTIAL`, ends in `_KEY`, or starts with `HERMES_`, `npm_config_` or `ELECTRON_`. The release notes only mention API keys, and the real list is wider.
- Output keeps the last 1 MiB. The default timeout is 180 seconds and the maximum is 24 hours. A timeout kills the whole process tree.

Stripping environment variables stops a direct leak through `env`. It does not stop `cat ~/.aws/credentials`. Credential files sit on disk, and the dangerous-command approval may not treat reading a file as dangerous. So I would stay on Ask every time and not pick Always allow. For comparison, OpenCode 2.4.6 added an enterprise policy the same day: setting `experimental.server.pair` to deny turns off pairing links, paired sessions, non-loopback requests and remote tunnels in one go. [10] Both projects are adding brakes to remote control of the local machine. Hermes puts the switch on one computer, and OpenCode puts it in an organization-wide policy.

## Prompt cache keep-alive: there since 0.23, retimed in 1.0

The release notes list "a prompt cache that manages itself" as a highlight, but its core was already in 0.23.6. `prompt_caching.cache_ttl` defaults to `auto`: 1 hour for chats a person types into, 5 minutes for subagents, cron and one-shot runs. [1] Whether to send a keep-alive is decided in `agent/prompt_cache_lifecycle/economics.py`. A keep-alive pays the cache-read price for the prefix. A rewrite after expiry pays the write price. Keep-alives stop when the spend so far plus the next one would exceed one rewrite. Prefixes under 1,024 tokens are never kept warm.

The file is identical in both versions. I called it directly with Sonnet-class list prices (per million tokens: \$3 input, \$15 output, \$0.30 cache read, \$6 for a 1-hour cache write) for three prefix sizes:

![Hermes' own economics.py: 800 tokens are never warmed; 20K and 100K tokens both stop after 18 keep-alives; same result on both versions](/assets/hermes-agent-1-0-unattended-guard-subagents-mcp/cache-economics.webp)

{{SVG:cache}}

The number of keep-alives depends only on the ratio of the read price to the write price, not on the prefix size. At these prices a read costs 1/20 of a write, so it stops after 18. After that, Hermes compacts the idle chat before the cache expires, so when you come back you send a much smaller context.

What 1.0 changes is when that compaction happens. According to #164246, the 0.23.6 gateway checked the cache edge only every 300 seconds, so a 5-minute cache had often expired before compaction ran. 1.0 checks every 30 seconds and starts compacting about 40 seconds before the cache ends. [11] The release notes also say 1.0 keeps the cache warm while a long reply is still generating. Both need real provider billing to verify, and I did not test them.

## A suggested config

If Hermes touches your Git repositories from cron or messaging channels, this is the `config.yaml` I would use after upgrading:

```yaml
approvals:
  cron_mode: deny          # the default; written out for whoever reads this config next
  unattended_mode: deny
delegation:
  max_iterations: 400      # an explicit cap for subagents when you pay per token
agent:
  max_turns: 150           # same for the main agent
security:
  allow_lazy_installs: false   # offline or egress-controlled machines: install plugins by hand
```

Keep branch protection on the remote, and give the cron job's token only the repositories and permissions it needs. For the upgrade itself: run `hermes plugins install google` first (if you use Gemini), then `hermes update`, then `hermes cron runs` and `hermes mcp list` to confirm that scheduled jobs did not turn `failed` in bulk under the new rules and that your MCP servers are still there.

For how Hermes compares with other open-source personal agents on memory and scheduled jobs, see the hands-on [OpenClaw, Hermes Agent, nanobot and NanoClaw comparison](/blog/openclaw-hermes-nanobot-nanoclaw-personal-agents-compared/). For how far permissions and sandboxes reach, see [why sandboxing is not enough](/blog/sandboxing-not-enough-rogue-agents-authority/). For why a harness's defaults decide its cost and behavior, see [control the harness, control the cost](/blog/control-the-harness-control-the-cost/).

## What I tested and what I didn't

Tested (Linux x64; 0.23.6 and 1.0.0 each installed from its Git tag into a separate folder, Python 3.14.10; every run used fresh `HOME`, `HERMES_HOME` and `XDG_*` directories; model requests went to a local Chat Completions compatible endpoint, and a local proxy refused all other HTTPS; no real accounts or keys): [12]

- `git push origin main`, `sh -c` and `timeout` wrapped `HEAD:main`, a feature-branch push and a bare `git push`, in a cron turn and through `hermes chat -q`; `approvals.cron_mode: approve`; the run status when every call is refused.
- A subagent making 260 tool calls in a row; the `max_iterations: 250` migration; the `agent.max_turns` written by quick setup.
- The question and default in `hermes gateway install --if-missing`; `hermes gateway service-status --json`.
- `provider: gemini` on both versions with both `allow_lazy_installs` values, including outbound requests.
- `hermes mcp` install, both forms of add, enable, disable and `list --json`, plus the 1.0 picker and tool toggles.
- The first screen of `hermes setup` (the same on both versions); the prompt cache keep-alive decision function.

Not tested:

- A remote agent executing on this computer, and the redesigned Desktop and Webapp. These need Desktop and a Hermes Cloud account.
- Kanban wakes, webhooks and subagent results as unattended origins. Only cron was tested. The `gh` rules (`gh` was not signed in on the test machine), and allowing a write through `command_allowlist`.
- Cache hits, keep-alive requests and compaction before expiry against a real provider; keep-alives during generation.
- `delegation.auto_resume` and continuing a subagent after a crash; restart-when-idle and adding channels without a restart (all already in 0.23.6).
- The free-model start (it needs to reach Nous); start-at-login services on Windows and macOS.

## Sources

1. Hermes Agent v1.0.0 release notes: <https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.0>
2. Hermes Agent v0.23.6 release notes: <https://github.com/NousResearch/hermes-agent/releases/tag/v0.23.6>
3. PR #163453 A turn nobody is watching can no longer merge a PR or push to main: <https://github.com/NousResearch/hermes-agent/pull/163453>
4. PR #164764 subagents get an unlimited iteration budget by default: <https://github.com/NousResearch/hermes-agent/pull/164764>
5. PR #165216 install persistent login gateway service by default: <https://github.com/NousResearch/hermes-agent/pull/165216>
6. PR #148223 delete the in-tree MCP catalog: <https://github.com/NousResearch/hermes-agent/pull/148223>. #166103, test changes after Gemini moved to the google plugin: <https://github.com/NousResearch/hermes-agent/pull/166103>
7. PR #163637 simplify hermes mcp CLI: <https://github.com/NousResearch/hermes-agent/pull/163637>
8. PR #163891 interactive /mcp picker and unified plugin MCP server enable/disable: <https://github.com/NousResearch/hermes-agent/pull/163891>
9. PR #165743 a remote or Cloud agent can act on your own computer through the Desktop app: <https://github.com/NousResearch/hermes-agent/pull/165743>. Source: `apps/desktop/electron/user-device/` at v1.0.0
10. OpenCode v2.4.6 release notes: <https://github.com/anomalyco/opencode/releases/tag/v2.4.6>
11. PR #164246 Idle chats compact before their prompt cache ends: <https://github.com/NousResearch/hermes-agent/pull/164246>. PR #156101 one prompt-cache clock: <https://github.com/NousResearch/hermes-agent/pull/156101>
12. Inputs such as `RUN:<command>` and `DELEGATE:<N>` in the screenshots tell the test model endpoint which tool calls to make, in order. Whether a PR shipped in 0.23.6 was determined by comparing its merge commit with the v0.23.6 tag.
