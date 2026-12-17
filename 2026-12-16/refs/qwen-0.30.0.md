2026-12-13T18:52:48Z
<!-- qwen-release-notes:v1 -->

## Highlights

- Web Shell sidebar rename adds an on-demand AI title generation button that fills the draft for review without overwriting existing titles. ([#19845](https://github.com/QwenLM/qwen-code/pull/19845))
- Hooks gain persistent per-hook disabling, session-scoped circuit breaking with recovery, and read-only health diagnosis via status surfaces. ([#19955](https://github.com/QwenLM/qwen-code/pull/19955))
- qwen serve shards active sessions across multiple ACP child processes, defaulting to 8 sessions per child, configurable via --max-sessions-per-child. ([#19983](https://github.com/QwenLM/qwen-code/pull/19983))
- Web Shell cross-session search runs as one streaming daemon request with progress, supports up to 256 workspaces, and fails closed on stale runtimes. ([#19905](https://github.com/QwenLM/qwen-code/pull/19905))
- Local sub-sessions can use isolation: "worktree" to edit a separate Git checkout based on the parent's committed HEAD, with cleanup on failed launches. ([#20130](https://github.com/QwenLM/qwen-code/pull/20130))
- The daemon's default concurrent live session cap per workspace rises from 32 to 128; explicit flags and settings still override it. ([#20100](https://github.com/QwenLM/qwen-code/pull/20100))

## Breaking Changes

No known breaking changes.

## Complete Change List

### Features

- Web Shell sidebar rename now offers an on-demand AI title generation button that fills the rename draft for review without overwriting existing titles. ([#19845](https://github.com/QwenLM/qwen-code/pull/19845)) by @wenshao
- The conversation header now shows a compact bound pull request status pill when the session sidebar is hidden, without duplicating status on desktop or reducing mobile height. ([#19800](https://github.com/QwenLM/qwen-code/pull/19800)) by @wenshao
- Managed Agent now reports Action parking metrics and a three-way reopen latency split, giving operators visibility before enabling Action parking by default. ([#20048](https://github.com/QwenLM/qwen-code/pull/20048)) by @doudouOUC
- Adds a lightweight daemon status query for background polling, shows daemon health alerts on the sidebar entry, and adds controls to the Daemon Status dialog. ([#19883](https://github.com/QwenLM/qwen-code/pull/19883)) by @wenshao
- Exported OpenTelemetry tool spans now include prompt/turn IDs and structured low-cardinality metadata for better diagnostics. ([#20069](https://github.com/QwenLM/qwen-code/pull/20069)) by @doudouOUC
- Managed Agent adds optional OTLP metrics export and operational meters, off by default and independent from tracing. ([#20097](https://github.com/QwenLM/qwen-code/pull/20097)) by @doudouOUC
- Hooks gain persistent per-hook disabling, session-scoped circuit breaking with recovery, and read-only health diagnosis via status surfaces. ([#19955](https://github.com/QwenLM/qwen-code/pull/19955)) by @wenshao
- Web Shell adds a touch-friendly sidebar resize grip on tablets that persists width and supports RTL layouts. ([#20104](https://github.com/QwenLM/qwen-code/pull/20104)) by @wenshao
- The daemon's default concurrent live session cap per workspace rises from 32 to 128, with settings, help text, and docs updated; explicit flags and settings still override it. ([#20100](https://github.com/QwenLM/qwen-code/pull/20100)) by @wenshao
- feat(managed-agent): add RocketMQ EventTransport client config and Helm integration ([#20067](https://github.com/QwenLM/qwen-code/pull/20067)) by @doudouOUC
- Web Shell replaces the PR watch dot with a semantic icon and short label or request count, and keeps the watch summary visible in the chat header across five languages. ([#20095](https://github.com/QwenLM/qwen-code/pull/20095)) by @wenshao
- Web Shell now shows PR watch decisions in a popover or bottom sheet, lists urgent decisions first, and supports search by number, repository, or session title. ([#20085](https://github.com/QwenLM/qwen-code/pull/20085)) by @wenshao
- Split View now pauses the redundant outer session event stream while a healthy pane owns it, avoiding the browser's six-connection limit and resuming without a full reload. ([#19886](https://github.com/QwenLM/qwen-code/pull/19886)) by @wenshao
- Web Shell PR Watch now shows the latest recorded autofix outcome and an expandable newest-first timeline of up to 12 changes, localized in five languages. ([#20083](https://github.com/QwenLM/qwen-code/pull/20083)) by @wenshao
- feat(managed-agent): Add independent Action parking idle delay ([#20126](https://github.com/QwenLM/qwen-code/pull/20126)) by @doudouOUC
- Web Shell sidebar cross-session search now runs as one streaming daemon request with progress, supporting up to 256 workspaces and failing closed on stale runtimes. ([#19905](https://github.com/QwenLM/qwen-code/pull/19905)) by @wenshao
- Improved Web Shell new-session usability on narrow mobile screens with header workspace and Git selectors, bottom sheets, and draft carry-over. ([#19843](https://github.com/QwenLM/qwen-code/pull/19843)) by @wenshao
- Sidebar rows now glide into new positions over 200 ms with a 700 ms accent fade when a session is promoted, and sessions can be sorted by creation time. ([#20141](https://github.com/QwenLM/qwen-code/pull/20141)) by @wenshao
- feat(telemetry): expose display-safe failure reason on model attempt traces ([#20180](https://github.com/QwenLM/qwen-code/pull/20180)) by @doudouOUC
- Local sub-sessions can use isolation: "worktree" to edit a separate Git checkout starting at the parent's committed HEAD, with cleanup on failed launches. ([#20130](https://github.com/QwenLM/qwen-code/pull/20130)) by @wenshao
- Sessions can send follow-up prompts to sub-sessions started on linked daemons, waiting for the reply or queuing with a completion notification. ([#20143](https://github.com/QwenLM/qwen-code/pull/20143)) by @qqqys
- Embedded Web Shell hosts can opt in with supportsWorkspace: true to use their own session service while keeping a workspace selected or locked. ([#20194](https://github.com/QwenLM/qwen-code/pull/20194)) by @yiliang114
- feat(managed-agent): read saved details for every recorded tool call ([#20231](https://github.com/QwenLM/qwen-code/pull/20231)) by @doudouOUC
- Web Shell background tasks and sub-agents now share one status vocabulary and presentation layer across Daemon and Managed views, with Daemon behavior unchanged. ([#20196](https://github.com/QwenLM/qwen-code/pull/20196)) by @wenshao
- Long-running local daemons now run daily background storage housekeeping and evict idle sessions via LRU, without needing an interactive CLI session. ([#19848](https://github.com/QwenLM/qwen-code/pull/19848)) by @wenshao
- The standalone Managed gateway now groups sessions by workspace, supports resizing and collapsing the sidebar, and uses a drawer for navigation on phones. ([#20227](https://github.com/QwenLM/qwen-code/pull/20227)) by @wenshao
- feat(managed-agent): add async /acp control completion, side-queries, shell, and file extensions (P2-b) ([#20208](https://github.com/QwenLM/qwen-code/pull/20208)) by @doudouOUC
- Settings → Models now shows a single grouped list where each row expands in place to edit defaults, with Set current and Delete moved into a menu. ([#19801](https://github.com/QwenLM/qwen-code/pull/19801)) by @qqqys
- Adds an opt-in Detailed session sidebar layout with a two-line title, remembered by the browser; Compact remains the default. ([#20262](https://github.com/QwenLM/qwen-code/pull/20262)) by @wenshao
- Turn summaries now show what ran, such as 1 file read, with failures first, and a conversation outline lets you jump to earlier prompts. ([#20252](https://github.com/QwenLM/qwen-code/pull/20252)) by @wenshao
- On phones, sidebar navigation moves into a ☰ header button opening a labeled bottom sheet, freeing 56px for the session list. ([#20261](https://github.com/QwenLM/qwen-code/pull/20261)) by @wenshao
- Adds the Managed trajectory data layer, serving existing trajectory panels from Managed session protocols with backward history paging and tool durations joined by call identity. ([#20192](https://github.com/QwenLM/qwen-code/pull/20192)) by @wenshao
- The phone navigation menu now uses an adaptive two-column layout, fitting all default actions on one 390×844 screen without scrolling. ([#20284](https://github.com/QwenLM/qwen-code/pull/20284)) by @wenshao
- Sidebar session actions now share a consistent order across desktop, touch and Recent, with safer Copy session link behavior and corrected Split View collision checks. ([#20186](https://github.com/QwenLM/qwen-code/pull/20186)) by @wenshao
- Adds a skills.listing setting defaulting to names-only startup, with on-demand full descriptions via a new read-only query parameter on the Skill tool. ([#20187](https://github.com/QwenLM/qwen-code/pull/20187)) by @wenshao
- Moves Managed tool results into the shared right-panel container, showing a docked tabbed panel on desktop and a right drawer on mobile instead of a modal. ([#20197](https://github.com/QwenLM/qwen-code/pull/20197)) by @wenshao
- feat(serve): discover sub-session tools on demand and wait by task ID ([#20144](https://github.com/QwenLM/qwen-code/pull/20144)) by @wenshao
- Redesigns the Web Shell Usage & Time panel into an efficiency view with speed trends, per-turn history, and a zoomable execution timeline, localized in five languages. ([#20132](https://github.com/QwenLM/qwen-code/pull/20132)) by @wenshao
- Adds opt-in usage and timing rollups to Managed Agent session statistics endpoints, including per-tool samples and estimated overlap for agent and workflow wrappers. ([#20183](https://github.com/QwenLM/qwen-code/pull/20183)) by @wenshao
- feat(desktop): sign Linux RPMs and verify installers without publishing ([#20222](https://github.com/QwenLM/qwen-code/pull/20222)) by @yiliang114
- feat(cli): expose terminal reasons in headless and SDK results ([#20165](https://github.com/QwenLM/qwen-code/pull/20165)) by @yiliang114
- Web Shell now offers consistent artifact downloads from the transcript, preview panel and artifact library, including bounded browser downloads for Managed tool outputs. ([#20300](https://github.com/QwenLM/qwen-code/pull/20300)) by @wenshao
- Web Shell's environment panel now lists a session's launched sub-sessions with title, optional location badge and current status. ([#20286](https://github.com/QwenLM/qwen-code/pull/20286)) by @wenshao
- Web Shell tables now use content-adaptive column widths once settled while locking widths during streaming, and open fullscreen tables in landscape on portrait touch phones. ([#19974](https://github.com/QwenLM/qwen-code/pull/19974)) by @wenshao
- Detailed session rows now keep the end of long branch names visible, show compact relative times like 12m or 1h, and mirror badges correctly in RTL locales. ([#20313](https://github.com/QwenLM/qwen-code/pull/20313)) by @wenshao
- On phone-width screens, chat titles gain 50 CSS pixels of space by grouping Context Usage, Session usage and time, and Toggle right panel under More actions. ([#20326](https://github.com/QwenLM/qwen-code/pull/20326)) by @wenshao
- Hosts and Web Shell can send messages to linked daemons and child sessions via /send with --daemon and --workspace options, keeping the draft if the link is unavailable. ([#20205](https://github.com/QwenLM/qwen-code/pull/20205)) by @qqqys
- Adds an opt-in policy requiring designated team approval for high-risk changes, with maintainer approval needed for sensitive paths, large diffs and Critical findings. ([#20235](https://github.com/QwenLM/qwen-code/pull/20235)) by @yiliang114
- feat(web-shell): consume turn-attributed session artifacts and expose data-only host hooks ([#20336](https://github.com/QwenLM/qwen-code/pull/20336)) by @yiliang114
- feat(web-shell): unify Managed tool result content with the Daemon detail view ([#20191](https://github.com/QwenLM/qwen-code/pull/20191)) by @wenshao
- feat(managed-agent): upgrade staged systemd deployments from Web Shell ([#20226](https://github.com/QwenLM/qwen-code/pull/20226)) by @wenshao
- Phone navigation now groups related actions so labels wrap independently, keeping Settings and Collapse visible without scrolling at 390x600 in Chinese. ([#20335](https://github.com/QwenLM/qwen-code/pull/20335)) by @wenshao
- Sessions with multiple pull requests now show a single Pull requests menu entry with a count, opening a submenu on desktop and a subpage on touch. ([#20319](https://github.com/QwenLM/qwen-code/pull/20319)) by @wenshao
- Settings → Model now includes a compaction model selector defaulting to Use main model, and the /model command accepts a --compaction option. ([#20342](https://github.com/QwenLM/qwen-code/pull/20342)) by @wenshao
- The hooks command now lists, diagnoses, enables, disables, and deletes hooks, with machine-readable output and interactive toggles in terminal hook dialogs. ([#19965](https://github.com/QwenLM/qwen-code/pull/19965)) by @wenshao
- The bundled /autofix-pr skill is now offered only to sessions that hold a matching watch, keeping it out of other sessions' available-skills listing and cached prompt prefix. ([#20184](https://github.com/QwenLM/qwen-code/pull/20184)) by @wenshao
- Managed Agent sessions now get the Daemon Web Shell trajectory panel, including turn table, timeline waterfall, filters, and live follow, by reusing the existing panel component. ([#20220](https://github.com/QwenLM/qwen-code/pull/20220)) by @wenshao

### Bug Fixes

- Daemon status now reports a specific cause when the native session scanner is unavailable, distinguishing missing package, bad override, and retirement. ([#19867](https://github.com/QwenLM/qwen-code/pull/19867)) by @wenshao
- Python SDK now rejects invalid session-fork and timeout options, drains subprocess stderr in bounded chunks, and coordinates query startup and shutdown more reliably. ([#20050](https://github.com/QwenLM/qwen-code/pull/20050)) by @doudouOUC
- Mobile Settings now keeps the workspace picker on the same row as the scope tabs, with the save-location hint on its own line below. ([#20081](https://github.com/QwenLM/qwen-code/pull/20081)) by @yiliang114
- Omni media tools now report a failed turn when a model reply hits the output length limit, instead of saving a truncated OCR result, caption, or transcript. ([#19891](https://github.com/QwenLM/qwen-code/pull/19891)) by @he-yufeng
- macOS extension turn-store lease detection now identifies local mounts via mount flags instead of a hardcoded filesystem type list, improving support for local volumes. ([#20011](https://github.com/QwenLM/qwen-code/pull/20011)) by @yiliang114
- The Web Shell welcome page now loads models and the default model from the selected secondary workspace, preventing sends with models that workspace does not offer. ([#20073](https://github.com/QwenLM/qwen-code/pull/20073)) by @yiliang114
- The Windows CI temp-path guard now rejects 8.3 short-name temp paths in TEMP and TMP, while case-only differences still only warn. ([#20079](https://github.com/QwenLM/qwen-code/pull/20079)) by @yiliang114
- On touch devices, the Web Shell composer now dismisses the software keyboard after an accepted send, including the welcome screen's first prompt, while keeping tap stability. ([#19998](https://github.com/QwenLM/qwen-code/pull/19998)) by @wenshao
- On touch devices, PR badges in the mobile sidebar now open the session Action Sheet instead of navigating to GitHub; desktop behavior is unchanged. ([#19931](https://github.com/QwenLM/qwen-code/pull/19931)) by @wenshao
- Hosted approval test fixtures now drain tool executions before cleanup, and CI dependency-graph checks are cached with a bounded time budget. ([#20093](https://github.com/QwenLM/qwen-code/pull/20093)) by @yiliang114
- fix(ci): eliminate GITHUB_TOKEN REST rate-limit exhaustion in failure reporter and flaky patrol ([#20077](https://github.com/QwenLM/qwen-code/pull/20077)) by @wenshao
- Autofix review gate now builds the settings package before checking the settings schema, skipping branches that predate the package. ([#20013](https://github.com/QwenLM/qwen-code/pull/20013)) by @qqqys
- Annotated catalog carriage is now capped at 64 KiB per head and 16 MiB per directory, with oversized entries falling back individually. ([#20040](https://github.com/QwenLM/qwen-code/pull/20040)) by @wenshao
- A read-only job now reconciles held fork review signals every five minutes, re-queuing stale heads once so trusted gates can post results. ([#20090](https://github.com/QwenLM/qwen-code/pull/20090)) by @yiliang114
- Web Shell now restores staged changes separately after auto-stash, keeping the stash and reporting its SHA when restoration conflicts. ([#20076](https://github.com/QwenLM/qwen-code/pull/20076)) by @juemimgcd
- Persisted worktree session summaries now report the owning registered workspace instead of the raw worktree checkout path. ([#20105](https://github.com/QwenLM/qwen-code/pull/20105)) by @wenshao
- Unavailable worktree Git status is no longer cached, so the next poll retries Git and can recover normally. ([#20043](https://github.com/QwenLM/qwen-code/pull/20043)) by @wenshao
- Web Shell now shows a single Send now for one queued mid-turn message and one Send all now with a count for multiple, disabling the action while sending. ([#20102](https://github.com/QwenLM/qwen-code/pull/20102)) by @wenshao
- Fixes speculative file-read cache races so early reads cannot overwrite newer reads, and cache evictions are now observed consistently by staged reads. ([#19871](https://github.com/QwenLM/qwen-code/pull/19871)) by @wenshao
- Standalone session list fallbacks now emit rate-limited structured warnings, and the shared directory snapshot is required explicitly, with stronger regression tests. ([#20125](https://github.com/QwenLM/qwen-code/pull/20125)) by @wenshao
- In-process Agent Team teammates now receive per-agent MCP servers declared in agent frontmatter, merged over session servers and bounded by allowed server names. ([#19966](https://github.com/QwenLM/qwen-code/pull/19966)) by @yiliang114
- Scheduled task bound sessions can now be added to Split View from the sidebar, letting users monitor recurring tasks alongside other conversations. ([#20063](https://github.com/QwenLM/qwen-code/pull/20063)) by @yiliang114
- Interactive TUI selection dialogs now support mouse hover and click, including the session-end survey and single-select, multi-select, and tab question dialogs. ([#20022](https://github.com/QwenLM/qwen-code/pull/20022)) by @yiliang114
- ACP sessions and headless runs now track repeated invalid tool calls across batches and warn the model on the third repeat, matching the interactive CLI. ([#20009](https://github.com/QwenLM/qwen-code/pull/20009)) by @qqqys
- ACP child session sharding now routes control traffic away from draining shards, prefers healthy siblings, and counts rewinding sessions once in load balancing. ([#20119](https://github.com/QwenLM/qwen-code/pull/20119)) by @wenshao
- Hardened the daemon disk-space indicator so warning and critical states persist across transient probe failures and bootstrap health reflects critical pressure. ([#19927](https://github.com/QwenLM/qwen-code/pull/19927)) by @wenshao
- Legacy project-memory imports now show a warning naming both directories and provide a command to reconcile future changes, plus divergence checks on startup. ([#20019](https://github.com/QwenLM/qwen-code/pull/20019)) by @yiliang114
- Commit attribution and Stop hook context usage are now tracked per session, keeping edits, commits, and token counts isolated between sessions. ([#20110](https://github.com/QwenLM/qwen-code/pull/20110)) by @wenshao
- Fixed Web Shell Settings scope policy, multi-workspace model dialogs, input persistence, and error presentation, including new numeric bounds metadata. ([#19882](https://github.com/QwenLM/qwen-code/pull/19882)) by @wenshao
- Status refresh overflow now evicts stale and lower-authority PR bindings first, preserving retained and high-authority bindings under the 10-binding cap. ([#20103](https://github.com/QwenLM/qwen-code/pull/20103)) by @wenshao
- Autofix watch-route leak checks now match injected JSON values cross-platform, and missing-snapshot activity records are deduplicated per fix attempt. ([#20145](https://github.com/QwenLM/qwen-code/pull/20145)) by @wenshao
- ACP session startup now shares one cleanup path for rejected configuration or approval-mode failures, restoring the session control plane size check. ([#20182](https://github.com/QwenLM/qwen-code/pull/20182)) by @yiliang114
- Hardened local workflow history so swapped symlinks can't consume retention budget or turn foreign links into local history entries. ([#19802](https://github.com/QwenLM/qwen-code/pull/19802)) by @wenshao
- PR rows in the web shell now keep keyboard focus when catalog updates move them between active and completed groups. ([#19922](https://github.com/QwenLM/qwen-code/pull/19922)) by @wenshao
- When another process holds the standalone update lock, /update now reports the update in progress and asks you to restart Qwen Code instead of relaunching the old version. ([#20156](https://github.com/QwenLM/qwen-code/pull/20156)) by @yiliang114
- Usage scans now finish even when the OS refuses to start worker threads, falling back to sequential processing for directory discovery, file replay and explicit file lists. ([#20131](https://github.com/QwenLM/qwen-code/pull/20131)) by @wenshao
- Runtime Session admission now inserts the row first and resolves races via the unique key, preventing gap-lock deadlocks when sessions are created concurrently. ([#20202](https://github.com/QwenLM/qwen-code/pull/20202)) by @doudouOUC
- Failed Managed Agent sends now show a localized error message with HTTP status, error code, and request ID, plus the existing retry action. ([#20159](https://github.com/QwenLM/qwen-code/pull/20159)) by @yiliang114
- Repeated compaction now strips the generated resume instruction from prior summaries and labels them as context, while keeping it in the live conversation. ([#20157](https://github.com/QwenLM/qwen-code/pull/20157)) by @yiliang114
- The Web Shell sidebar is back under its TypeScript file-size ceiling, restoring the passing file-size lint check. ([#20204](https://github.com/QwenLM/qwen-code/pull/20204)) by @wenshao
- Headless runs now fire StopFailure once on terminal model errors or authentication exceptions, using the same error categories as the interactive UI. ([#20176](https://github.com/QwenLM/qwen-code/pull/20176)) by @yiliang114
- Fixed a build-breaking typo in the sub-session launcher so the CLI package compiles again. ([#20225](https://github.com/QwenLM/qwen-code/pull/20225)) by @wenshao
- Session recaps and automatic memory extraction now ignore standalone async hook output, so background context no longer leaks into summaries or preferences. ([#20177](https://github.com/QwenLM/qwen-code/pull/20177)) by @yiliang114
- Reopen interactive view now keeps working when a background refresh confirms the same Generated UI permission, while changed or revoked permissions still invalidate it. ([#20198](https://github.com/QwenLM/qwen-code/pull/20198)) by @yiliang114
- Input history now counts first real sends correctly, preserves recall positions on unpin, and resolves the pin shortcut using the active OS keyboard layout. ([#19943](https://github.com/QwenLM/qwen-code/pull/19943)) by @wenshao
- The PR action formerly labeled Autofix is now Watch and fix across all five Web Shell languages, with tooltips and the user guide updated to match. ([#20169](https://github.com/QwenLM/qwen-code/pull/20169)) by @wenshao
- Fixes the broken build by replacing the last removed sessionStatsCache call with the unified session status cache coordinator. ([#20260](https://github.com/QwenLM/qwen-code/pull/20260)) by @yiliang114
- Commit attribution snapshots for local JSONL sessions are now saved to a dedicated atomic sidecar file instead of being appended to the transcript. ([#20134](https://github.com/QwenLM/qwen-code/pull/20134)) by @wenshao
- Clearing a chat now discards undelivered and retry-retained async hook output so hooks from the previous chat never appear in the next one. ([#20164](https://github.com/QwenLM/qwen-code/pull/20164)) by @yiliang114
- Worktree session creation, handoff and branching failures now log the reason, route, workspace and slug before returning HTTP 500. ([#20152](https://github.com/QwenLM/qwen-code/pull/20152)) by @yiliang114
- fix(serve): keep the unpaged fast path for restart recovery continue ([#19956](https://github.com/QwenLM/qwen-code/pull/19956)) by @wenshao
- Attribution snapshot recording now commits the managed dedup key only after the append succeeds, preventing duplicate snapshots when a write fails and retries. ([#20278](https://github.com/QwenLM/qwen-code/pull/20278)) by @wenshao
- Restores a missing error-text import so the session route module compiles and error logging works again. ([#20290](https://github.com/QwenLM/qwen-code/pull/20290)) by @wenshao
- Keeps downloaded web fetch file paths reachable through compaction and JSON resume, including binary downloads and PDFs with short extracts or summaries. ([#20242](https://github.com/QwenLM/qwen-code/pull/20242)) by @yiliang114
- Qwen Code now retries once with a text notice when a Responses endpoint rejects audio with HTTP 400, preserving images, tool results, text, and settings. ([#20239](https://github.com/QwenLM/qwen-code/pull/20239)) by @yiliang114
- Approving a file at a volume root or the root directory now applies only to that request, with no persistent rule offered or saved. ([#20241](https://github.com/QwenLM/qwen-code/pull/20241)) by @yiliang114
- On narrow phones, short sidebar labels now pair into fewer rows and PR watch counts appear once in the badge, with full status still read by screen readers. ([#20298](https://github.com/QwenLM/qwen-code/pull/20298)) by @wenshao
- Sidebar session rows now glide cleanly during reordering, and detailed row timestamps follow the active sort key. ([#20311](https://github.com/QwenLM/qwen-code/pull/20311)) by @wenshao
- MessageEmitter.dispose() now logs a previously silent background flush failure at warn level instead of dropping it. ([#20289](https://github.com/QwenLM/qwen-code/pull/20289)) by @wenshao
- Successful first-attempt Managed Agent gate runs now skip the failure-issue queue when the head commit had no matching merge before the run started. ([#20232](https://github.com/QwenLM/qwen-code/pull/20232)) by @yiliang114
- Fork workflows now keep Linux build, test and lint jobs on GitHub-hosted runners, and manual Android Mobile Shell and Landlock runs get separate concurrency groups. ([#20185](https://github.com/QwenLM/qwen-code/pull/20185)) by @yiliang114
- Closing the active keep-alive tab now refreshes the recency of the tab it activates, so the tab users land on is never the next one evicted. ([#20304](https://github.com/QwenLM/qwen-code/pull/20304)) by @wenshao
- Fullscreen tables now extend to the bottom edge when the keyboard is closed while still leaving room for the software keyboard, and timeline alignment with search is corrected. ([#20240](https://github.com/QwenLM/qwen-code/pull/20240)) by @yiliang114
- fix(ci): notarize, staple, and verify macOS DMG installers ([#20338](https://github.com/QwenLM/qwen-code/pull/20338)) by @yiliang114
- Standardizes the Russian locale on «визуальный мост» for vision bridge and aligns timeout spelling, updating four strings in Web Shell settings and the model picker. ([#20349](https://github.com/QwenLM/qwen-code/pull/20349)) by @yiliang114
- Sidebar reorder glides are clamped to 320px instead of skipped, promotion highlights use a soft fading wash, and hidden zero-height layouts are skipped on mobile. ([#20356](https://github.com/QwenLM/qwen-code/pull/20356)) by @wenshao
- CI cache keys now include compiled test sources across eight workspaces, so test-only edits no longer restore stale builds and skip TypeScript checks. ([#20366](https://github.com/QwenLM/qwen-code/pull/20366)) by @yiliang114
- The desktop release metadata job now uses a blobless partial checkout with full history, cutting cold fetch time on large repositories. ([#20372](https://github.com/QwenLM/qwen-code/pull/20372)) by @yiliang114
- Carried disk-space readings now report the correct filesystem paths, keep all role attributions, and show separate timestamps for inode figures. ([#20175](https://github.com/QwenLM/qwen-code/pull/20175)) by @wenshao
- Repository trust checks now also apply to unique worktree roots, with unified shared-root guards and durable ownership tracking for removed workspaces. ([#19873](https://github.com/QwenLM/qwen-code/pull/19873)) by @wenshao
- The Daemon Web Shell chat header no longer briefly shows "New session" during slow session switches, keeping the correct title visible immediately. ([#20345](https://github.com/QwenLM/qwen-code/pull/20345)) by @wenshao
- Collapsed turn frames are now validated before publishing append state, rejecting inconsistent replay bounds, forks, and duplicate user IDs without changing the persisted format. ([#20250](https://github.com/QwenLM/qwen-code/pull/20250)) by @wenshao
- When a live turn overflows the daemon replay journal, eviction now keeps the turn's opening user prompt and places the truncation notice right after it. ([#20321](https://github.com/QwenLM/qwen-code/pull/20321)) by @wenshao

### Performance

- Native turn-index projection scans now use a compact batch mode and shared work queue, improving cold read performance on large transcripts. ([#20020](https://github.com/QwenLM/qwen-code/pull/20020)) by @wenshao
- qwen serve now shards active sessions across multiple ACP child processes, defaulting to 8 sessions per child and configurable via --max-sessions-per-child. ([#19983](https://github.com/QwenLM/qwen-code/pull/19983)) by @wenshao
- Session recency lookups in the daemon are now asynchronous and cached, so warm catalog requests avoid repeated sidecar reads and stay responsive. ([#20002](https://github.com/QwenLM/qwen-code/pull/20002)) by @wenshao
- Hosted Harness activation renewal now writes both leases in a single update, reducing Session head writes without changing behavior. ([#20072](https://github.com/QwenLM/qwen-code/pull/20072)) by @doudouOUC
- Standalone session listing now validates sessions in parallel and returns 304 Not Modified for unchanged lists, speeding up repeated requests. ([#20030](https://github.com/QwenLM/qwen-code/pull/20030)) by @wenshao
- Unchanged workspaces can return compact notModified members in batch catalog responses instead of rebuilding pages. ([#19993](https://github.com/QwenLM/qwen-code/pull/19993)) by @wenshao
- Large usage transcripts now avoid full JavaScript replay for common edge cases, and Unix scans large files in parallel chunks, cutting native fallback from 62 files to 8. ([#20006](https://github.com/QwenLM/qwen-code/pull/20006)) by @wenshao
- perf(managed-agent): insert a journal commit's resource refs in one statement ([#20053](https://github.com/QwenLM/qwen-code/pull/20053)) by @doudouOUC
- Empty user-message claims are now answered from a single lock-free read instead of a locked transaction, and the Harness work poll no longer wraps reads in transactions. ([#20047](https://github.com/QwenLM/qwen-code/pull/20047)) by @doudouOUC
- Reduced perceived send-message latency in Web Shell by bypassing throttles for structural updates, showing queued messages instantly, and folding session options into creation. ([#20124](https://github.com/QwenLM/qwen-code/pull/20124)) by @wenshao
- Daemon session lists now reuse native catalog recency timestamps and use bounded incremental index updates, cutting redundant disk reads and full-table rebuilds. ([#20155](https://github.com/QwenLM/qwen-code/pull/20155)) by @wenshao
- Daemon metrics now aggregate child CPU and memory across all managed workspaces, and three request and session hot paths no longer make synchronous filesystem calls. ([#20153](https://github.com/QwenLM/qwen-code/pull/20153)) by @wenshao
- Reduced test runtime by cleaning stale test homes once per Vitest project and giving GitHub adapter tests private homes per case. ([#20174](https://github.com/QwenLM/qwen-code/pull/20174)) by @yiliang114
- CLI modules and tests now import Core values directly, cutting redundant Core loading during test collection. ([#20166](https://github.com/QwenLM/qwen-code/pull/20166)) by @yiliang114
- CI test shards now reuse freshly packed build archives, and verification cancellation tests are split into four independently schedulable suites. ([#20158](https://github.com/QwenLM/qwen-code/pull/20158)) by @yiliang114
- Linux unit-test builds now skip bundling SDK root declarations, speeding cold and incremental builds while normal SDK builds and packaging stay unchanged. ([#20179](https://github.com/QwenLM/qwen-code/pull/20179)) by @yiliang114
- Linux unit test shards are now balanced by historical duration and JUnit discovery is narrowed, speeding up CI without changing production timeouts. ([#20178](https://github.com/QwenLM/qwen-code/pull/20178)) by @yiliang114
- Transcript turn chains and hook references are now collapsed in Rust, cutting main-thread parsing for cold turn navigation and verified appends without changing cache format. ([#20209](https://github.com/QwenLM/qwen-code/pull/20209)) by @wenshao
- CI now builds only the affected standalone workspace and its dependencies for source-only changes, while reusing compatible cached outputs for full builds. ([#20236](https://github.com/QwenLM/qwen-code/pull/20236)) by @yiliang114
- Scheduled attachment heartbeats over the holder channel are now off by default via a zero Harness heartbeat interval, and operators can re-enable them without code changes. ([#20223](https://github.com/QwenLM/qwen-code/pull/20223)) by @doudouOUC
- Daemon catalog scans now skip absent session sidecar files using cached hints and offload large directory fingerprints to parallel Rust metadata reads, speeding cold pages. ([#20214](https://github.com/QwenLM/qwen-code/pull/20214)) by @wenshao
- ACP now batches streamed assistant text and thought deltas within a 24 ms window or 4 KiB, reducing pipe traffic and parsing without changing the rendered output. ([#20161](https://github.com/QwenLM/qwen-code/pull/20161)) by @wenshao
- The model stream no longer creates a promise, abort callback, and listener pair per chunk, registering one abort listener per phase with unchanged cancellation behavior. ([#20230](https://github.com/QwenLM/qwen-code/pull/20230)) by @doudouOUC
- Session status reads are now shared per session and status kind, with context and stats fresh for two seconds and sources for five. ([#20218](https://github.com/QwenLM/qwen-code/pull/20218)) by @wenshao
- The daemon now batches watched PR queries via GraphQL, fetching up to 20 PRs at once to cut repeated process startup and network round trips. ([#20219](https://github.com/QwenLM/qwen-code/pull/20219)) by @wenshao
- Queued holder requests now wake only the holding Harness's work poll instead of every open poll, reducing unnecessary re-reads. ([#20206](https://github.com/QwenLM/qwen-code/pull/20206)) by @doudouOUC
- Validated ACP skill bodies are now reused across sessions in one process, and finished restore callbacks are released to reduce memory use. ([#20221](https://github.com/QwenLM/qwen-code/pull/20221)) by @wenshao
- Background scanners now run the queued-message repair round every tenth dispatcher tick, cutting idle database round-trips without changing scanner results. ([#20276](https://github.com/QwenLM/qwen-code/pull/20276)) by @doudouOUC
- perf(web-shell): show new workspace sessions before the sidebar catalog refreshes ([#20263](https://github.com/QwenLM/qwen-code/pull/20263)) by @wenshao
- Cold restore and transcript page records are now selected in Rust with offsets sent to Node, avoiding large JSON transfers and full index retention on cold loads. ([#20210](https://github.com/QwenLM/qwen-code/pull/20210)) by @wenshao
- Slims the daemon startup module graph, cutting pre-listen static bytes by about 54% and reducing chunks and inputs. ([#19907](https://github.com/QwenLM/qwen-code/pull/19907)) by @wenshao
- Adds a persistent multiplexed Rust session-scan worker so long-lived daemons reuse one bounded process instead of spawning a child per scan. ([#20147](https://github.com/QwenLM/qwen-code/pull/20147)) by @wenshao
- The managed-agent message materializer now runs on local commits and paced deltas instead of scanning every 100 ms, cutting redundant scans per replica. ([#20306](https://github.com/QwenLM/qwen-code/pull/20306)) by @doudouOUC
- Restarts now reuse validated usage summaries and parse only appended transcript data, reducing startup work and keeping dashboard requests responsive with large checkpoints. ([#20217](https://github.com/QwenLM/qwen-code/pull/20217)) by @wenshao
- The /autofix-pr command now makes fewer GitHub API calls by using local auth checks, a two-stage gate probe, idle backoff, and batched reply rechecks. ([#20269](https://github.com/QwenLM/qwen-code/pull/20269)) by @wenshao
- Model stream logging now skips the per-chunk OpenTelemetry context entry when telemetry is off, reducing per-chunk overhead. ([#20315](https://github.com/QwenLM/qwen-code/pull/20315)) by @doudouOUC
- CI now runs independent boundary and shell checks in parallel and reuses no-emit TypeScript metadata on the first no-AK shard, cutting static check time. ([#20234](https://github.com/QwenLM/qwen-code/pull/20234)) by @yiliang114

### Documentation

- Adds an English and Chinese design proposal for boot-bounded writer leases in pull Harness to cut idle lease renewals; no code changes. ([#20274](https://github.com/QwenLM/qwen-code/pull/20274)) by @doudouOUC
- Clarifies documentation for the Managed trajectory pending failure code, noting the hook handles it via its generic retryable-unreadable path. ([#20291](https://github.com/QwenLM/qwen-code/pull/20291)) by @wenshao
- Updates the boot lease design docs so lapsed process leases are re-acquired via a distinct 409 refusal, closing a review gap with no code changes. ([#20283](https://github.com/QwenLM/qwen-code/pull/20283)) by @doudouOUC
- The managed-agent boot lease design doc now folds in the amendment review in both languages, clarifying implementer steps and correcting current-state claims. ([#20303](https://github.com/QwenLM/qwen-code/pull/20303)) by @doudouOUC
- Marks the English and Chinese W8 persistent usage replay design documents as implemented and links the merged PR, squash commit, and follow-up tracking issue. ([#20325](https://github.com/QwenLM/qwen-code/pull/20325)) by @wenshao

### Internal Changes

- Web Shell smoke tests now retry page boots automatically, and the in-band retraction test asserts the overload the recorder actually calls. ([#20061](https://github.com/QwenLM/qwen-code/pull/20061)) by @yiliang114
- Passing release re-runs now close stale release-failure issues even when assigned or linked to merged PRs, while honoring opt-out labels and open linked PRs. ([#19952](https://github.com/QwenLM/qwen-code/pull/19952)) by @yiliang114
- Moves 21 ACP hook unit test cases onto the shared agent loop so hook behavior is tested where it runs in production. ([#20028](https://github.com/QwenLM/qwen-code/pull/20028)) by @qqqys
- Wires the settings package to core and moves the migration scheduler into it, with no user-facing behavior change. ([#20014](https://github.com/QwenLM/qwen-code/pull/20014)) by @qqqys
- Adds test-only coverage for quiet and single-kind channel filter polls; no production behavior changes. ([#20082](https://github.com/QwenLM/qwen-code/pull/20082)) by @wenshao
- Three voice stream modules moved from the CLI to the serve package, with old paths re-exported so terminal UI voice hooks keep working unchanged. ([#20015](https://github.com/QwenLM/qwen-code/pull/20015)) by @qqqys
- Triage CI jobs now configure apt timeouts and retries and probe an Alibaba Cloud VPC mirror, falling back to default sources when unavailable. ([#20071](https://github.com/QwenLM/qwen-code/pull/20071)) by @wenshao
- Added test-only coverage for mixed shutdown failures and per-attempt errors in the ACP bridge retry contract, with no production changes. ([#20070](https://github.com/QwenLM/qwen-code/pull/20070)) by @wenshao
- Hosted Harness telemetry fixture now skips draining a frozen park turn while still aborting it and releasing the session and workspace. ([#20109](https://github.com/QwenLM/qwen-code/pull/20109)) by @yiliang114
- Mobile emoji caret tests are isolated from slash edits and split into separate pages, raising the suite to 32 cases; no runtime behavior changes. ([#20107](https://github.com/QwenLM/qwen-code/pull/20107)) by @wenshao
- Internal refactor moving the live-session-source module into the serve package with a re-export at the old path; no user-facing behavior changes. ([#20113](https://github.com/QwenLM/qwen-code/pull/20113)) by @qqqys
- Adds test coverage pinning the popover-layer legacy keyCode 229 composing guard; no production code changes. ([#20034](https://github.com/QwenLM/qwen-code/pull/20034)) by @wenshao
- Updated Web Shell tests to verify the context usage button and host toolbar actions render in the simple composer itself rather than only in the Add menu portal. ([#20127](https://github.com/QwenLM/qwen-code/pull/20127)) by @duya-aaa
- test(core): pin ELOOP transient classification when O_NOFOLLOW is unavailable (#20002 follow-up) ([#20129](https://github.com/QwenLM/qwen-code/pull/20129)) by @wenshao
- Moved the remaining Guard stream-failure test case onto the shared loop, leaving the compaction case on the legacy loop. ([#20140](https://github.com/QwenLM/qwen-code/pull/20140)) by @qqqys
- Shared search probe bookkeeping and pool sizing across both search loops and pinned the background-build deadline. ([#20003](https://github.com/QwenLM/qwen-code/pull/20003)) by @wenshao
- Moved 25 of 27 remaining ACP queued-input unit tests from the legacy loop to the shared agent loop; tests only, no behavior change. ([#20168](https://github.com/QwenLM/qwen-code/pull/20168)) by @qqqys
- Moved the JSONC settings editor and its backup writer into the settings package; existing CLI imports keep working unchanged. ([#20162](https://github.com/QwenLM/qwen-code/pull/20162)) by @qqqys
- Stabilized macOS tests for concurrent session reads and interleaved memory imports, keeping existing assertions and timeouts. ([#20181](https://github.com/QwenLM/qwen-code/pull/20181)) by @yiliang114
- Usage history probe counting now treats absolute paths, relative paths, and file URLs consistently across success and failure paths. ([#20151](https://github.com/QwenLM/qwen-code/pull/20151)) by @yiliang114
- Stabilized hosted reply and verification timing tests and added offline Batch API checks to CI shard 2. ([#20150](https://github.com/QwenLM/qwen-code/pull/20150)) by @yiliang114
- Short RocketMQ outage test now has both control planes share one session store, avoiding session store mismatch failures. ([#20189](https://github.com/QwenLM/qwen-code/pull/20189)) by @yiliang114
- Internal test follow-up pins oversized dense benchmark cases to the dense sidecar path and verifies which projection mode fires. ([#20128](https://github.com/QwenLM/qwen-code/pull/20128)) by @wenshao
- Managed-agent attestation test failures now report binding, request counts, worker state and broker log details to aid diagnosis. ([#20057](https://github.com/QwenLM/qwen-code/pull/20057)) by @yang0228
- Added tests covering Managed Agent Session DELETE recovery with idempotency keys and schedule creation retries after unknown outcomes. ([#20199](https://github.com/QwenLM/qwen-code/pull/20199)) by @yiliang114
- Daemon and Managed terminal panels now share one terminal rendering layer while keeping their separate connection and lifecycle behavior. ([#20193](https://github.com/QwenLM/qwen-code/pull/20193)) by @wenshao
- Adds tests for saved tool-details read branches and stops the input display check from serializing large recorded arguments in full. ([#20268](https://github.com/QwenLM/qwen-code/pull/20268)) by @doudouOUC
- The Managed Agent post-commit latency gate now isolates journal traffic and alternates arm order, stabilizing results without changing production code or latency budgets. ([#20255](https://github.com/QwenLM/qwen-code/pull/20255)) by @wenshao
- Adds a test pinning watcher-startup skill reuse and clarifies the in-flight edit case and design docs; test and documentation changes only. ([#20267](https://github.com/QwenLM/qwen-code/pull/20267)) by @wenshao
- Detailed session layout now places metadata closer to its title, improves light-theme contrast, and aligns lone timestamps under the title without taller rows. ([#20281](https://github.com/QwenLM/qwen-code/pull/20281)) by @wenshao
- Stabilizes file tree smoke tests by scrolling the target row into view and waiting for pointer events before clicking the source preview. ([#19928](https://github.com/QwenLM/qwen-code/pull/19928)) by @yang0228
- Extracts media-block validation helpers from the session route into a separate module to restore the file-size ratchet, with no behavior change. ([#20305](https://github.com/QwenLM/qwen-code/pull/20305)) by @wenshao
- Finished tool turns in the web shell now lead with the action and disclosure arrow, with elapsed time in smaller text and visible keyboard focus. ([#20299](https://github.com/QwenLM/qwen-code/pull/20299)) by @wenshao
- The managed-agent trace test now starts its package-preparation poll only after the request exists, avoiding false timeouts on loaded CI runners. ([#20272](https://github.com/QwenLM/qwen-code/pull/20272)) by @yiliang114
- The managed-agent deliverable-operations lookup no longer takes an ignored clock argument, simplifying its interface and all call sites. ([#20285](https://github.com/QwenLM/qwen-code/pull/20285)) by @doudouOUC
- Adds test coverage for FORBIDDEN error classification in batched PR observation and computes each batch chunk's grouping key only once. ([#20275](https://github.com/QwenLM/qwen-code/pull/20275)) by @wenshao
- The new session composer is more compact on phones, with the brand above the input and approval and model controls fitting between Add and Send when space allows. ([#20308](https://github.com/QwenLM/qwen-code/pull/20308)) by @wenshao
- Adds tests pinning skill discovery reuse behavior for watcher startup with a warm manager and for no-argument cache refresh; no production code changes. ([#20293](https://github.com/QwenLM/qwen-code/pull/20293)) by @wenshao
- Adds a regression test and recovery guidance for retrying a Workspace whose first warm-up fails before a lease exists; production behavior is unchanged. ([#20245](https://github.com/QwenLM/qwen-code/pull/20245)) by @yiliang114
- CI now splits slow suites, isolates worker retries only after RPC timeouts, and publishes a weekly read-only summary of job timings, slow test files and rerun costs. ([#20237](https://github.com/QwenLM/qwen-code/pull/20237)) by @yiliang114
- Documents the two workspace checks and adds a regression test confirming pending passive wakeups defer model preference reloads and keep the wakeup armed. ([#20333](https://github.com/QwenLM/qwen-code/pull/20333)) by @yiliang114
- Moves five internal skill helpers out of App.tsx into a new utility module, restoring the file-size lint check to green without changing behavior. ([#20360](https://github.com/QwenLM/qwen-code/pull/20360)) by @wenshao
- Triage verification comments now end their header with a machine-readable verify-verdict marker drawn from a fixed enum, while running receipts omit it. ([#20277](https://github.com/QwenLM/qwen-code/pull/20277)) by @wenshao
- Artifact download controls in Code Review views now match sibling button styling, and mobile PDF previews use a compact single-row chevron range toolbar. ([#20347](https://github.com/QwenLM/qwen-code/pull/20347)) by @wenshao
- Detailed session rows now keep 6px between a filled branch badge and the timestamp, preventing long branch names from appearing to collide with the time. ([#20357](https://github.com/QwenLM/qwen-code/pull/20357)) by @wenshao
- The branch worktree failure test now runs with a daemon logger and asserts the warning includes its cause; test-only with no production changes. ([#20329](https://github.com/QwenLM/qwen-code/pull/20329)) by @wenshao
- The Usage & Time panel gets a cleaner layout, better narrow-screen readability, a stable chart tooltip, and a balanced two-column fullscreen view. ([#20330](https://github.com/QwenLM/qwen-code/pull/20330)) by @wenshao
- Welcome and chat composers now share a round Send button and clearer model and approval labels, and idle conversations place history and collapse controls beside the input. ([#20350](https://github.com/QwenLM/qwen-code/pull/20350)) by @wenshao
- Tests for unsetting MCP server definitions now wait for the actual request instead of a fixed delay, removing a flaky pass condition. ([#20044](https://github.com/QwenLM/qwen-code/pull/20044)) by @wenshao
- Adds a regression test confirming that switching table density on a capped frozen column keeps assistive-technology resize slider bounds aligned with the rendered width. ([#20351](https://github.com/QwenLM/qwen-code/pull/20351)) by @wenshao
- Read-only transcript mode now omits the built-in open action instead of showing a disabled preview button, fixing the test regression that blocked the v0.30.0 release workflow. ([#20400](https://github.com/QwenLM/qwen-code/pull/20400)) by @wenshao

## New Contributors

- @juemimgcd made their first contribution in [#20076](https://github.com/QwenLM/qwen-code/pull/20076)
- @duya-aaa made their first contribution in [#20127](https://github.com/QwenLM/qwen-code/pull/20127)
- @yang0228 made their first contribution in [#20057](https://github.com/QwenLM/qwen-code/pull/20057)

**Full Changelog**: https://github.com/QwenLM/qwen-code/compare/v0.29.10...v0.30.0

