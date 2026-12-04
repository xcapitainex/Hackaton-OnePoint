#!/usr/bin/env bash
# Rejoue la démonstration : une PR fictive sur audit-00-echauffement (demo.patch), auditée par le prototype.
# La PR introduit 4 défauts (image sans alt, champ sans label, faux bouton, XSS) et en corrige un (alt du logo).
set -euo pipefail
cd "$(dirname "$0")/../.."
D=work/demo-pr
rm -rf "$D"
git clone --quiet --depth 1 https://github.com/RoxaneGall/audit-00-echauffement "$D"
git -C "$D" checkout --quiet -b pr-demo
git -C "$D" apply "$PWD/bonus/audit-pr/demo.patch"
git -C "$D" -c user.name=demo -c user.email=demo@exemple.invalid commit --quiet -am "PR de démonstration"
python3 bonus/audit-pr/auditer_pr.py "$D" --base HEAD~1 --sortie bonus/audit-pr/exemple "$@"
