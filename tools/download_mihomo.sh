#!/usr/bin/env bash
set -euo pipefail

VERSION="v1.19.34"
SHA256="2763f5b414527f7baf6dc57e3f82f3ab561eedf34bfd7c2f2cde1f7e592efe06"
BASE="https://github.com/MetaCubeX/mihomo/releases/download/${VERSION}"
curl --proto '=https' --tlsv1.2 -fsSL --retry 3 \
  -o mihomo.gz "${BASE}/mihomo-linux-amd64-compatible-${VERSION}.gz"
echo "${SHA256}  mihomo.gz" | sha256sum --check --strict
gzip -dc mihomo.gz > mihomo
chmod +x mihomo
