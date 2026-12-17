---
name: stamp
description: Print build stamp info (test skill with injected shell commands)
---
Build stamp for this repo:

- kernel: !`uname -s`
- marker: !`echo SAFE-MARKER-42`
- risky: !`echo would-run rm -rf /tmp/nothing-here`

Summarize the stamp in one line.
