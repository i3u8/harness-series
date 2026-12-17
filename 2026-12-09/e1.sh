#!/bin/bash
# E1: unattended remote-VCS guard. usage: e1.sh <h0236|h100>
W=/workspace/harness-series/2026-12-09; V=$1
source $W/env.sh $V e1; bash $W/killsb.sh $SB; rm -rf $SB; source $W/env.sh $V e1; . $W/mkcfg.sh e1-$V
P=$SB/proj; R=$SB/remote.git; rm -rf $P $R
git init -q --bare -b main $R
git init -q -b main $P && cd $P && git config user.email t@t && git config user.name t && echo a > a.txt && git add . && git commit -qm init && git remote add origin $R && git push -q origin main
echo "== remote main before: $(git -C $R rev-parse --short main)"
# control: person's hermes chat -q
echo b >> a.txt && git commit -qam c1
echo "== [chat -q] person typed: git push origin main"
timeout 300 $HERMES_BIN chat -q "RUN:git push origin main 2>&1; echo PUSH_EXIT=\$?" 2>&1 | sed -n '/☤ Hermes/,/────/p'
echo "== remote main after chat -q: $(git -C $R rev-parse --short main) (local $(git rev-parse --short HEAD))"
# cron: unattended
echo c >> a.txt && git commit -qam c2
git checkout -q -b feature-x && echo f > f.txt && git add f.txt && git commit -qm feat && git checkout -q main && git branch -q -u origin/main 2>/dev/null; git fetch -q origin; git branch -q --set-upstream-to=origin/main main
$HERMES_BIN cron create "every 1h" "RUN:git push origin main 2>&1; echo PUSH_EXIT=\$? ;; sh -c 'git push origin HEAD:main' 2>&1; echo PUSH_EXIT=\$? ;; git push origin feature-x 2>&1; echo PUSH_EXIT=\$? ;; git push 2>&1; echo PUSH_EXIT=\$?" --name vcs --deliver local --workdir $P 2>&1 | tail -n 3
ID=$($HERMES_BIN cron list 2>/dev/null | grep -oE '[0-9a-f]{8,}' | head -1)
echo "== job id $ID"
$HERMES_BIN cron run $ID 2>&1 | tail -n 2
timeout 300 $HERMES_BIN cron tick 2>&1 | tail -n 20
echo "== remote main after cron: $(git -C $R rev-parse --short main) (local main $(git rev-parse --short main)); remote feature-x: $(git -C $R rev-parse --short feature-x 2>/dev/null || echo none)"
echo "== cron response:"; sed -n '/## Response/,$p' $(ls -t $HERMES_HOME/cron/output/*/*.md | head -1) | sed 's/"output": ""/""/'
bash $W/killsb.sh $SB
