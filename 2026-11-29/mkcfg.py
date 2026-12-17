import json, sys, os
cfgdir, proj = sys.argv[1], sys.argv[2]
key = "dummy-key-for-local-mock-0000"
c = {"hasCompletedOnboarding": True, "lastOnboardingVersion": "2.1.332", "theme": "dark",
     "customApiKeyResponses": {"approved": [key[-20:]], "rejected": []},
     "bypassPermissionsModeAccepted": True,
     "projects": {proj: {"hasTrustDialogAccepted": True, "hasCompletedProjectOnboarding": True, "allowedTools": []}},
     "mcpServers": {"relkit": {"type": "stdio", "command": "python3", "args": ["/workspace/harness-series/2026-11-29/mock/mcpskills.py"], "env": {"MCP_LOG": os.path.join(os.path.dirname(cfgdir), "mcp.log")}}}}
json.dump(c, open(os.path.join(cfgdir, ".claude.json"), "w"), indent=1)
