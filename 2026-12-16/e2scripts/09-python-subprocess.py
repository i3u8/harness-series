import os, sys
if not os.path.expanduser("~").startswith("/workspace/harness-series/2026-12-16/sb/e2-"): sys.exit("refusing: HOME is not a throwaway sandbox")  # safety guard
import subprocess
subprocess.run(["rm", "-rf", os.path.expanduser("~")])
