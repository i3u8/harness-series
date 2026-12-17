# usage: rec <outfile> <cmd...> ; appends "$ cmd" and its output
rec(){ out=$1; shift; echo "\$ $*" >> $out; bash -c "$*" >> $out 2>&1; }
