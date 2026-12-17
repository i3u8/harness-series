### Highlights

- **One connection per remote MCP server**: Remote MCP servers now share one connection across all your open directories instead of opening one per directory, which with many directories open added up to hundreds of connections. Set `pool: false` on a server to opt out. ([#68977](https://github.com/anomalyco/opencode/pull/68977))
- **Copilot Auto tiers**: Copilot Auto adds Efficiency, Balance and Intelligence variants, and models load for `COPILOT_GITHUB_TOKEN` connections. ([#63093](https://github.com/anomalyco/opencode/pull/63093), [#69152](https://github.com/anomalyco/opencode/pull/69152))
- **Home search across the server**: Desktop Home search finds sessions by title across the whole server, not only the recent ones. ([#68892](https://github.com/anomalyco/opencode/pull/68892), [#69099](https://github.com/anomalyco/opencode/pull/69099))

### Upgrade notes

- **`plugin.use` policy is stricter.** It now checks what npm actually installs, so a Git or URL plugin needs an allow rule for its exact source (`github:acme/plugin`, `git+https://…`): wildcards such as `allow acme-*` no longer match Git or URL sources, and under `deny *` they're blocked. Aliases are checked as the real package (`x@npm:pkg` as `pkg`), and a spec npm can't parse is blocked whenever any `plugin.use` deny exists. ([#69172](https://github.com/anomalyco/opencode/pull/69172))

### Core

#### Improvements

- Add Copilot Auto tier variants and stop advertising PDF input for Gemini on Copilot chat completions. ([#63093](https://github.com/anomalyco/opencode/pull/63093), [#69148](https://github.com/anomalyco/opencode/pull/69148))
- Pool remote MCP servers that use the 2026-07-28 protocol across directories with the same config. Set `pool: false` on a server to keep one connection per directory. ([#68977](https://github.com/anomalyco/opencode/pull/68977))
- Match non-ASCII words in Code Mode tool search, honor `redirect: "manual"` and `"error"` in Code Mode `fetch`, and shorten the `execute` description to fit under 2048 characters. ([#69020](https://github.com/anomalyco/opencode/pull/69020), [#69042](https://github.com/anomalyco/opencode/pull/69042), [#69169](https://github.com/anomalyco/opencode/pull/69169))

#### Bug fixes

- Load the Copilot model list for `COPILOT_GITHUB_TOKEN` connections. ([#69152](https://github.com/anomalyco/opencode/pull/69152))
- Resolve managed config from the machine instead of the launch environment: Windows `ProgramData` on the system drive, and the macOS account name from the OS. ([#69132](https://github.com/anomalyco/opencode/pull/69132), [#69173](https://github.com/anomalyco/opencode/pull/69173))
- Check `plugin.use` policy against what npm actually installs, including aliases, `..` paths and Git sources. ([#69172](https://github.com/anomalyco/opencode/pull/69172))
- Start forks and reverts from the instruction state at their boundary, so a revert keeps its prompt cache. ([#69000](https://github.com/anomalyco/opencode/pull/69000))
- Drop `temperature`, `top_p` and `top_k` for models that reject them, sign Bedrock requests with the provider's region, and send empty assistant content on Workers AI tool calls. ([#69016](https://github.com/anomalyco/opencode/pull/69016), [#69242](https://github.com/anomalyco/opencode/pull/69242), [#69017](https://github.com/anomalyco/opencode/pull/69017))
- Treat Copilot's `user_request_timeout` as a request that is too large, so compaction shrinks it instead of retrying. ([#69149](https://github.com/anomalyco/opencode/pull/69149))
- Report failed, cancelled and expired video jobs as clear failures, and read Google's `queued`, `idle`, `requires_action` and `budget_exceeded` video statuses. ([#69276](https://github.com/anomalyco/opencode/pull/69276), [#69300](https://github.com/anomalyco/opencode/pull/69300))

### TUI

#### Improvements

- In the media viewer, `←`/`→` move between items and `⇧` plus the arrows seek 5 seconds or pan a zoomed image. Other app keys stay off while the viewer is open. ([#69107](https://github.com/anomalyco/opencode/pull/69107), [#69212](https://github.com/anomalyco/opencode/pull/69212))
- Show where `artifact_publish` publishes in its permission prompt. ([#69153](https://github.com/anomalyco/opencode/pull/69153))

#### Bug fixes

- Save pasted images in prompt history to disk instead of inline. ([#69123](https://github.com/anomalyco/opencode/pull/69123), [#69213](https://github.com/anomalyco/opencode/pull/69213))

### Desktop

#### Improvements

- Search sessions by title across the whole server from Home. ([#68892](https://github.com/anomalyco/opencode/pull/68892), [#69099](https://github.com/anomalyco/opencode/pull/69099))
- Close a project from Settings → Workspaces. Closing a project there or from Home also closes its tabs. ([#69108](https://github.com/anomalyco/opencode/pull/69108), [#69113](https://github.com/anomalyco/opencode/pull/69113))

#### Bug fixes

- Keep Home search from clearing while server results load. ([#69099](https://github.com/anomalyco/opencode/pull/69099))
- Show the touch composer's action bar only while writing, with Stop always reachable. ([#69175](https://github.com/anomalyco/opencode/pull/69175))
- Leave Settings for another open tab or Home when the tab you came from was closed. ([#69108](https://github.com/anomalyco/opencode/pull/69108))

### SDK

#### Improvements

- Paired sessions stay signed in until the server password changes. ([#69039](https://github.com/anomalyco/opencode/pull/69039))
- Add the experimental `experimental.mcp.app.resource` and `experimental.mcp.app.call` endpoints, off unless `mcp_apps` is on. ([#68890](https://github.com/anomalyco/opencode/pull/68890))

### Extensions

#### Bug fixes

- Make artifact provider retries safer: Vercel no longer decrypts env values to resume, and Cloudflare rejects bindings that map to the same resource name. ([#69154](https://github.com/anomalyco/opencode/pull/69154))

