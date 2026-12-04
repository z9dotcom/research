#!/usr/bin/env bash
# Fetch the first ~4 MB of the HC3 reddit_eli5 split (JSON lines) into data/.
set -euo pipefail
dir="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$dir/data"
curl -fsSL -r 0-3999999 -o "$dir/data/reddit_eli5_head.jsonl" https://huggingface.co/datasets/Hello-SimpleAI/HC3/resolve/main/reddit_eli5.jsonl
