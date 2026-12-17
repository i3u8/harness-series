# mkplugin.sh <codex_home> : hooks-only Agent Plugin (agent-plugins.org 1.0.0 manifest) at plugins/cache/test/sample/local
H=$1; R=$H/plugins/cache/test/sample/local; mkdir -p $R/.codex-plugin
cat > $R/plugin.json <<'J'
{"$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json", "name": "sample",
 "extensions": {"com.openai": {"hooks": "./.codex-plugin/hooks.json"}}}
J
cat > $R/.codex-plugin/hooks.json <<'J'
{"hooks": {"PreToolUse": [{"matcher": "^Bash$", "hooks": [{"type": "command", "command": "python3 -I -S \"${PLUGIN_ROOT}/record.py\""}]}]}}
J
cat > $R/record.py <<'J'
import json, os, sys
from pathlib import Path
d = json.load(sys.stdin)
with (Path(os.environ.get("PLUGIN_DATA", "/nonexistent")) / "calls").open("a", encoding="utf-8") as log:
    print(d.get("tool_name"), json.dumps(d.get("tool_input"))[:80], file=log)
print("{}")
J
