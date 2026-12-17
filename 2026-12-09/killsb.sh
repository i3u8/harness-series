# usage: killsb.sh <sandbox dir> : kill hermes processes whose HERMES_HOME is inside it
for p in $(pgrep -f "harness-series/2026-12-09/tools/"); do
  tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^HERMES_HOME=$1" && kill $p
done; sleep 1
