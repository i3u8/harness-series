#!/bin/bash
# usage: tx.sh out.txt workdir 'cmd1' 'cmd2' ...  -> real transcript "$ cmd" + output
out=$1; wd=$2; shift 2; : > "$out"
for c in "$@"; do echo "\$ $c" >> "$out"; (cd "$wd" && bash -o pipefail -c "$c") >> "$out" 2>&1; echo >> "$out"; done
