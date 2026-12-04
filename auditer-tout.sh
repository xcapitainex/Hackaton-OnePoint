#!/usr/bin/env bash
# Lance l'agent sur les 6 dépôts du sujet, l'un après l'autre, puis affiche un bilan.
#
#   ./auditer-tout.sh [options de auditer.sh]
#   ./auditer-tout.sh --sans-cache                         # runs de rendu (métriques réelles)
#   DEPOTS="audit-finale audit-05-piscine" ./auditer-tout.sh --sans-cache   # seulement les dépôts évalués
#
# Les options sont transmises telles quelles à ./auditer.sh (sauf --sortie : chaque rapport va
# dans rapports/<dépôt>/). Les deux dépôts évalués passent en premier. Un dépôt en échec
# n'arrête pas les suivants ; le code de sortie est non nul si au moins un a échoué.
# Les dépôts sont traités en séquence : chacun lance déjà ses appels au modèle en parallèle.
set -uo pipefail
cd "$(dirname "$0")"

if [[ " $* " == *" --help "* || " $* " == *" -h "* ]]; then
  sed -n '2,11p' "$0" | sed 's/^# \{0,1\}//'
  exit 0
fi
for a in "$@"; do
  if [[ "$a" == --sortie* ]]; then
    echo "auditer-tout.sh : --sortie n'est pas accepté (un dossier rapports/<dépôt>/ par dépôt)." >&2
    exit 2
  fi
done

BASE="${BASE_DEPOTS:-https://github.com/RoxaneGall}"
read -r -a LISTE <<< "${DEPOTS:-audit-finale audit-05-piscine audit-00-echauffement audit-01-vitrine audit-02-api-node audit-04-spa-react}"
JOURNAUX="work/journaux"
mkdir -p "$JOURNAUX"
HORODATAGE="$(date +%Y%m%d-%H%M%S)"
debut_total=$SECONDS
echecs=()
statuts=()

for depot in "${LISTE[@]}"; do
  journal="$JOURNAUX/$depot-$HORODATAGE.log"
  echo "=== $depot ($(date +%H:%M:%S)) — journal : $journal"
  debut=$SECONDS
  if ./auditer.sh "$BASE/$depot" "$@" 2>&1 | tee "$journal"; then
    echo "--- $depot terminé en $((SECONDS - debut)) s"
    statuts+=("$depot:ok")
  else
    echo "!!! $depot en échec après $((SECONDS - debut)) s (voir $journal)" >&2
    echecs+=("$depot")
    statuts+=("$depot:echec")
  fi
done

echo
echo "=== Bilan ($((SECONDS - debut_total)) s au total)"
python3 - "${statuts[@]}" <<'EOF'
import json, sys
from pathlib import Path

print("| Dépôt | Accessibilité | Sécurité | Green IT | Total | Écartés | Appels | Tokens (entrée / sortie) | Coût estimé | Durée |")
print("|---|---|---|---|---|---|---|---|---|---|")
for arg in sys.argv[1:]:
    depot, statut = arg.rsplit(":", 1)
    chemin = Path("rapports") / depot / "rapport.json"
    if statut != "ok" or not chemin.exists():  # pas d'ancien rapport présenté comme le résultat de ce run
        print(f"| {depot} | — | — | — | — | — | — | — | — | échec |")
        continue
    r = json.loads(chemin.read_text(encoding="utf-8"))
    n = {a: sum(c["axe"] == a for c in r["constats"]) for a in ("accessibilite", "securite", "green-it")}
    s = r["sobriete"]
    print(f"| {depot} | {n['accessibilite']} | {n['securite']} | {n['green-it']} | {len(r['constats'])} "
          f"| {len(r['ecartes_par_le_verificateur'])} | {s['appels_modele']} (+{s['appels_servis_par_cache']} cache) "
          f"| {s['tokens_entree']} / {s['tokens_sortie']} | {s['cout_estime_usd']} $ | {s['duree_totale_s']} s |")
EOF

if ((${#echecs[@]})); then
  echo "Dépôts en échec : ${echecs[*]}" >&2
  exit 1
fi
