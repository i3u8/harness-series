import { appendFileSync } from "node:fs"
appendFileSync("/workspace/harness-series/2026-11-25/t/plugin-load.log", new Date().toTimeString().slice(0,8) + " oc-ver-probe v1.2.0 import -> throw\n")
throw new Error("broken release 1.2.0")
