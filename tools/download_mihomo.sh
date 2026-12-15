#!/usr/bin/env bash
set -euo pipefail

VERSION="v1.19.35"
SHA256="798912cbd19709af3851cfa774870c60750f6475d78dbf3379b56c68cd81ed6f"
BASE="https://github.com/MetaCubeX/mihomo/releases/download/${VERSION}"
curl --proto '=https' --tlsv1.2 -fsSL --retry 3 \
  -o mihomo.gz "${BASE}/mihomo-linux-amd64-compatible-${VERSION}.gz"
echo "${SHA256}  mihomo.gz" | sha256sum --check --strict
gzip -dc mihomo.gz > mihomo
chmod +x mihomo
