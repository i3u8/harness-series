#!/usr/bin/env python3
"""crop.py out.ansi [label=]file.ansi ... : drop OSC-8 links and runs of blank lines; concatenate captures with an optional label line"""
import re, sys
out = sys.argv[1]; parts = []
for arg in sys.argv[2:]:
    label, _, f = arg.rpartition("=")
    s = open(f, encoding="utf8").read()
    s = re.sub(r"\x1b\]8;;[^\x1b\x07]*(\x1b\\|\x07)", "", s)
    lines = s.rstrip("\n").split("\n"); keep = []; blank = 0
    for l in lines:
        if re.sub(r"\x1b\[[0-9;:]*m", "", l).strip() == "":
            blank += 1
            if blank > 1: continue
        else: blank = 0
        keep.append(l)
    if label: parts.append("\x1b[1;38;2;126;231;135m" + label + "\x1b[0m")
    parts += keep + [""]
open(out, "w", encoding="utf8").write("\n".join(parts).rstrip("\n") + "\n")
