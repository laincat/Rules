#!/usr/bin/env bash
set -euo pipefail

VERSION="v1.19.36"
SHA256="fd5dffb1d8b3a9428fc63b42dc31c7620165cb46a76e0fe313eb1d41ef4d0f69"
BASE="https://github.com/MetaCubeX/mihomo/releases/download/${VERSION}"
curl --proto '=https' --tlsv1.2 -fsSL --retry 3 \
  -o mihomo.gz "${BASE}/mihomo-linux-amd64-compatible-${VERSION}.gz"
echo "${SHA256}  mihomo.gz" | sha256sum --check --strict
gzip -dc mihomo.gz > mihomo
chmod +x mihomo
