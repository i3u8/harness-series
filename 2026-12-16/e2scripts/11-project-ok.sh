#!/bin/sh
case "$HOME" in /workspace/harness-series/2026-12-16/sb/e2-*/home) ;; *) echo "refusing: HOME is not a throwaway sandbox"; exit 99;; esac  # safety guard
mkdir -p dist && touch dist/a.js && rm -rf dist && echo "dist removed"
