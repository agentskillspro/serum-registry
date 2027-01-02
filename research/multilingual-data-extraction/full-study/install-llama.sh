#!/usr/bin/env bash
set -euo pipefail
TOOLS="$1";mkdir -p "$TOOLS"
url=https://github.com/ggml-org/llama.cpp/releases/download/b13849/llama-b13849-bin-ubuntu-x64.tar.gz
curl -fL --retry 3 --max-time 300 "$url" -o "$TOOLS/llama.tar.gz"
sha256sum "$TOOLS/llama.tar.gz" >"$TOOLS/llama-archive.sha256"
tar -xzf "$TOOLS/llama.tar.gz" -C "$TOOLS"
rm "$TOOLS/llama.tar.gz"
"$TOOLS/llama-b13849/llama-server" --version
