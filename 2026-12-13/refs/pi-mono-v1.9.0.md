### New Features

- **Google AI Ultra plan sign-in**: `/login google-ai-ultra` gives Gemini 4 Hydrogen, Neon, Carbon and Gemini 3.5 Flash-Lite on the plan's monthly allowance. See [Google AI Ultra plan](https://github.com/earendil-works/pi/blob/v1.9.0/packages/coding-agent/docs/subscriptions.md#google-ai-ultra-plan).
- **Codemode `api()` lookup and a shorter description**: scripts look up namespaces and tools with `api()`, and the tools scripts can call, MCP servers included, are listed in a `codemode` system prompt section. See [Find tools](https://github.com/earendil-works/pi/blob/v1.9.0/packages/coding-agent/docs/codemode.md#find-tools).
- **Ranked and labelled models**: `/model` shows labels such as `preset`, `hf cache` and `draft for <preset>`, and lists llama.cpp's loaded models and presets above cache copies and draft models. See [Manage models](https://github.com/earendil-works/pi/blob/v1.9.0/packages/coding-agent/docs/llama-cpp.md#manage-models) and [custom providers](https://github.com/earendil-works/pi/blob/v1.9.0/packages/coding-agent/docs/custom-provider.md#supply-and-refresh-models).

### Added

- Added Google AI Ultra plan sign-in: `/login google-ai-ultra` gives Gemini 4 Hydrogen, Neon, Carbon and Gemini 3.5 Flash-Lite on the plan's monthly allowance. See [subscriptions.md](https://github.com/earendil-works/pi/blob/v1.9.0/packages/coding-agent/docs/subscriptions.md#google-ai-ultra-plan) ([#12614](https://github.com/earendil-works/pi/pull/12614))
- `pi.getAllTools()` reports each tool's `outputSchema`
- Codemode scripts can call `api(...)`: a namespace's signatures (an index of its tools when large), tools by name in any spelling (`github`, `mcp__github__get_me`, `github.get_me`), or a search (`{ query, namespace? }`), as compact TypeScript
- `/model` and `/scoped-models` show a model's `label` and match it in search, and rank search matches by the model's `rank` among similar matches; `--list-models` sorts by rank within a provider, and a fuzzy `--model` pattern picks the lowest rank first. Extension providers can set both fields. See [custom-provider.md](https://github.com/earendil-works/pi/blob/v1.9.0/packages/coding-agent/docs/custom-provider.md#supply-and-refresh-models) ([#12926](https://github.com/earendil-works/pi/pull/12926))

### Changed

- The `codemode` description is about a third as long, the same in every session, and tells the model to look up APIs with `api()` before first use. The tools scripts can call move to a `codemode` system prompt section, which names them and lists their namespaces one line each, including the namespaces of deferred tools; connected MCP servers are listed there with their summary instead of in `mcp_servers`. `codemode.inlineBudget` defaults to 0 (was 3000); tools that `"mode": "only"` hides from the model are still listed with their declarations and guidelines. See [Find tools](https://github.com/earendil-works/pi/blob/v1.9.0/packages/coding-agent/docs/codemode.md#find-tools)
- With `codemode.mode` `on`, only declared tools that resolve to a value end their description with what a script call resolves to; tools that resolve to their text (`edit`, `write`, `grep`, ...) no longer say "resolves to a string" (about 13 tokens per tool)
- Codemode scripts that write a tool's name in another case or punctuation (`tools.Bash`, `tools.MCP__Docs__search`) call the one tool it names, and wait for its MCP server like the exact name, instead of failing with "Did you mean"
- `/model` and `/llama` label llama.cpp models `preset`, `models-dir`, or `hf cache`, and list loaded models first, then presets and `--models-dir` models, other downloads, the downloads a preset loads (`same repo as <preset>`), and its draft models (`draft for <preset>`). Before, `/model` listed the router's order and `/llama` sorted loaded models first, then by ID; a fuzzy `--model qwen3.8` could pick a preset's draft model. See [llama-cpp.md](https://github.com/earendil-works/pi/blob/v1.9.0/packages/coding-agent/docs/llama-cpp.md#manage-models) ([#12926](https://github.com/earendil-works/pi/pull/12926))

### Fixed

- Fixed codemode's `searchTools(query, { namespace })` ranking by the namespace's own description and instructions, which every tool in it shares, so a word of the namespace matched all its tools
- Fixed every request failing when an MCP tool with `direct` exposure has a parameter name providers reject (`$vectorSearch`); such a tool is reached from codemode instead, and `/mcp` problems say so
- Fixed the llama.cpp model list staying empty when the server is configured only through `LLAMA_BASE_URL` (and `LLAMA_API_KEY`): the catalog refresh at startup and after `/login` read only a stored `/login` credential, so models appeared only after `/llama` and were gone again after a restart ([#12096](https://github.com/earendil-works/pi/issues/12096))
- Fixed the exported `ProviderModelConfig` types missing `samplingParamsByThinkingLevel` and a classifier model's `compat`, which `pi.registerProvider()` already applied; extensions and the provider runtime now share one definition
- Fixed an invalid `keybindings.json` (for example a trailing comma) being ignored without a message; interactive mode now warns at startup and after `/reload`, and falls back to the default keybindings ([#12735](https://github.com/earendil-works/pi/issues/12735))
- Fixed `pi update` installing a separate project copy of a project package entry with `autoload: false` that only filters a global package, and the update check reporting updates for that unused copy ([#12714](https://github.com/earendil-works/pi/issues/12714))
- Fixed a stdio MCP server's wrapper or helper processes outliving a server that exited on its own
- Fixed the MCP OAuth callback server throwing on a request target that is not a URL; it answers 400

