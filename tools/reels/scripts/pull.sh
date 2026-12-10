#!/bin/sh
# Publish a finished reel to the media branch so Uplika can fetch it by URL. usage: pull.sh <YYYY-MM-DD> file1.mp4 [file2 ...] -- run from a clone on branch reels-media
set -e; D="$1"; shift; mkdir -p "$D"; cp "$@" "$D"/
git add "$D"; git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "Reels $D" || true
git push -q origin reels-media || { git pull -q --rebase origin reels-media && git push -q origin reels-media; }
