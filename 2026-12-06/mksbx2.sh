# root_and_project layout from #64415 test: outer -> /, inner -> data
W=/workspace/harness-series/2026-12-06/sbx/w2; rm -rf $W; mkdir -p $W/data/private $W/data/nested/readonly $W/nested/deep/aliases
echo secret > $W/data/private/secret; echo original > $W/data/nested/readonly/keep; echo public > $W/data/sibling
ln -s / $W/nested/deep/aliases/outer; ln -s $W/data $W/inner
O=$W/nested/deep/aliases/outer
cat <<T
[permissions.alias]
[permissions.alias.filesystem]
"/" = "read"
"$O" = "write"
"$W/inner" = "write"
"$W/data/private" = "deny"
"$W/inner/nested/readonly" = "read"
"/.git" = "write"
"/.aws" = "write"
"$O/.aws" = "write"
"/.codex" = "write"
"/.agents" = "write"
"$O/.git" = "write"
"$O/.codex" = "write"
"$O/.agents" = "write"
T
