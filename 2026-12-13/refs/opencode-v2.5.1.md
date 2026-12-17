### Highlights

- **Faster desktop tab strip**: The titlebar tab strip no longer does work per tab for every other tab, so windows with many open tabs stay responsive. ([#69411](https://github.com/anomalyco/opencode/pull/69411))
- **Model picker follows other clients**: The composer's model and agent pickers update when another client changes the session's model or agent. ([#69482](https://github.com/anomalyco/opencode/pull/69482))

### Core

#### Improvements

- Report Claude Agent plan limits as quota errors with their reset time instead of retrying them. ([#69369](https://github.com/anomalyco/opencode/pull/69369))
- Keep MCP Apps `ui://` resources out of the model's resource list. ([#69443](https://github.com/anomalyco/opencode/pull/69443))

#### Bug fixes

- Finish OpenAI structured refusals as a content-filter result, so a refused step shows "Provider blocked the response" instead of ending as normal text. ([#69281](https://github.com/anomalyco/opencode/pull/69281))
- Record interrupted Code Mode sub-calls separately from errors, and repair top-level calls against Code Mode's input schema. ([#68000](https://github.com/anomalyco/opencode/pull/68000), [#69414](https://github.com/anomalyco/opencode/pull/69414))
- Retry the blob hash migration on the next start after a temporary file read error instead of dropping the file. ([#69195](https://github.com/anomalyco/opencode/pull/69195))
- Only send a string `provider` setting to OpenAI-compatible hosts. ([#69248](https://github.com/anomalyco/opencode/pull/69248))
- Fail cleanly on Windows when a `.cmd` or `.bat` command gets an argument with a line break (cross-spawn 7.1.2). ([#68515](https://github.com/anomalyco/opencode/pull/68515))

### TUI

#### Bug fixes

- Cut reverts at the reverted message's place, so queued and steered prompts after it stay correct. ([#68219](https://github.com/anomalyco/opencode/pull/68219))

### Desktop

#### Bug fixes

- Cut reverts at the reverted message's place, so queued and steered prompts after it stay correct. ([#68219](https://github.com/anomalyco/opencode/pull/68219))

