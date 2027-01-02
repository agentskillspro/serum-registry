#!/usr/bin/env bash
set -euo pipefail
TOOLS="$1";mkdir -p "$TOOLS"
git clone --no-checkout https://github.com/agentskillspro/serum.git "$TOOLS/serum-source"
git -C "$TOOLS/serum-source" checkout --detach eb7b2a1879d3a912b291c89d612da4f9dac0a93a
(cd "$TOOLS/serum-source"; CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0 cargo build --locked -p serum-cli --no-default-features -j 4)
cp "$TOOLS/serum-source/target/debug/serum" "$TOOLS/serum"
"$TOOLS/serum" --version
