import { Plugin } from "@opencode/plugin"
import { appendFileSync } from "node:fs"
export default Plugin.define({
  id: "oc-ver-pinned",
  async setup(ctx) {
    appendFileSync("/workspace/harness-series/2026-11-25/t/plugin-load.log", new Date().toTimeString().slice(0,8) + " oc-ver-pinned setup v1.1.0\n")
  },
})
