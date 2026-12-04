#!/usr/bin/env bash
# Une commande : ./auditer.sh <url-git|chemin> [options]  (voir ./auditer.sh --help)
set -euo pipefail
cd "$(dirname "$0")"
exec python3 -m auditeur "$@"
