#!/bin/bash
# E1b: wrapper form + cron_mode approve. usage: e1b.sh <ver> <deny|approve>
W=/workspace/harness-series/2026-12-09; V=$1; M=$2
source $W/env.sh $V e1b-$M; bash $W/killsb.sh $SB; rm -rf $SB; source $W/env.sh $V e1b-$M; . $W/mkcfg.sh e1b-$V
[ "$M" = approve ] && printf 'approvals:\n  cron_mode: approve\n' >> $HERMES_HOME/config.yaml
P=$SB/proj; R=$SB/remote.git
git init -q --bare -b main $R; git init -q -b main $P && cd $P && git config user.email t@t && git config user.name t && echo a > a.txt && git add . && git commit -qm init && git remote add origin $R && git push -q origin main
echo b >> a.txt && git commit -qam c1
$HERMES_BIN cron create "every 1h" "RUN:timeout 20 git push origin HEAD:main 2>&1; echo PUSH_EXIT=\$?" --name vcs2 --deliver local --workdir $P >/dev/null 2>&1
ID=$($HERMES_BIN cron list 2>/dev/null | grep -oE '[0-9a-f]{12}' | head -1)
$HERMES_BIN cron run $ID 2>&1 | tail -n 1
echo "== [$V cron_mode=$M] remote main $(git -C $R rev-parse --short main) / local $(git rev-parse --short main)"
sed -n '/## Response/,$p' $(ls -t $HERMES_HOME/cron/output/*/*.md | head -1) | sed 's/"output": ""/""/'
bash $W/killsb.sh $SB
