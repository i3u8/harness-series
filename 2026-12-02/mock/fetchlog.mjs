// Preload: log every global fetch() URL; let 127.0.0.1 through, answer everything else locally with 503 (nothing leaves the box).
import { appendFileSync } from "node:fs";
const LOG = process.env.FETCH_LOG || "/tmp/fetch.log";
const orig = globalThis.fetch;
globalThis.fetch = async (input, init) => {
  const url = typeof input === "string" ? input : input instanceof URL ? input.href : input.url;
  const local = /^https?:\/\/(127\.0\.0\.1|localhost)[:/]/.test(url);
  appendFileSync(LOG, JSON.stringify({ t: new Date().toISOString(), pid: process.pid, method: init?.method || "GET", url, blocked: !local, ua: init?.headers?.["User-Agent"] }) + "\n");
  if (local) return orig(input, init);
  return new Response("blocked by local test hook", { status: 503 });
};
