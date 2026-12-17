#!/usr/bin/env python3
"""mkcfg.py <agent_dir> [settings-json-extra] -- write models.json (local mock providers) + settings.json"""
import json, sys, os
d = sys.argv[1]; extra = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
os.makedirs(d, exist_ok=True)
base = {"forceAdaptiveThinking": True, "supportsMidConvoSystemMessages": True, "supportsStrictTools": True}
m = {"providers": {
  "mock": {"baseUrl": "http://127.0.0.1:18787", "api": "anthropic-messages", "apiKey": "dummy-local-mock-key",
    "models": [
      {"id": "claude-mock-plain", "reasoning": True, "compat": dict(base)},
      {"id": "claude-mock-effort", "reasoning": True, "compat": dict(base, supportsMidConvoEffort=True)},
      {"id": "claude-mock-tools", "reasoning": True, "compat": dict(base, supportsMidConvoEffort=True, supportsMidConvoToolChanges=True)}]},
  "mockor": {"baseUrl": "http://127.0.0.1:18787/openrouter.ai", "api": "anthropic-messages", "apiKey": "dummy-local-mock-key",
    "models": [{"id": "claude-mock-or", "reasoning": True, "compat": dict(base)}]}}}
json.dump(m, open(os.path.join(d, "models.json"), "w"), indent=1)
s = {"defaultProvider": "mock", "defaultModel": "claude-mock-plain", "defaultThinkingLevel": "low"}
s.update(extra)
json.dump(s, open(os.path.join(d, "settings.json"), "w"), indent=1)
