import json, sys, os
home, proj, ver = sys.argv[1], sys.argv[2], sys.argv[3]
key = "dummy-key-for-local-mock-0000"
c = {"hasCompletedOnboarding": True, "lastOnboardingVersion": "2.1."+ver, "theme": "dark",
     "customApiKeyResponses": {"approved": [key[-20:]], "rejected": []},
     "bypassPermissionsModeAccepted": True,
     "projects": {proj: {"hasTrustDialogAccepted": True, "hasCompletedProjectOnboarding": True, "allowedTools": []}}}
cfg = os.environ.get("CFGDIR") or home
os.makedirs(cfg, exist_ok=True)
json.dump(c, open(os.path.join(home if not os.environ.get("CFGDIR") else cfg, ".claude.json"), "w"), indent=1)
