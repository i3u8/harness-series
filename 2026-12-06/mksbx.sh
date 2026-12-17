# build the symlink-alias layout from linux-sandbox test (#64415, nested_projects)
W=/workspace/harness-series/2026-12-06/sbx/w; rm -rf $W; mkdir -p $W/data/nested/readonly $W/nested/deep/aliases
echo secret > $W/data/nested/secret; echo original > $W/data/nested/readonly/keep; echo public > $W/data/sibling
ln -s $W/data $W/nested/deep/aliases/outer; ln -s $W/data/nested $W/inner
cat <<T
[permissions.alias]
[permissions.alias.filesystem]
"/" = "read"
"$W/nested/deep/aliases/outer" = "write"
"$W/inner" = "write"
"$W/nested/deep/aliases/outer/nested/secret" = "deny"
"$W/nested/deep/aliases/outer/nested/readonly" = "read"
T
