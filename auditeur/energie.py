"""Estimation de l'énergie et des émissions d'un audit, selon la méthode EcoLogits.

    python3 -m auditeur.energie rapports/*/rapport.json

Calcul déterministe, sans appel au modèle, à partir des tokens de sortie et du nombre d'appels publiés par étape
dans rapport.json (`sobriete.par_etape`). Méthode, coefficients et hypothèses : EcoLogits (GenAI Impact),
https://ecologits.ai, fichiers `ecologits/impacts/llm.py`, `ecologits/data/models.json` et
`ecologits/data/electricity_mixes.json` du dépôt mlco2/ecologits, relevés le 4 décembre 2026.

Limites : Anthropic ne publie ni la taille de ses modèles ni sa consommation. Les paramètres ci-dessous sont les
fourchettes estimées par EcoLogits (avertissement « model-arch-not-released »), d'où un résultat en fourchette.
Les tokens d'entrée ne sont pas comptés (méthode EcoLogits), ni la fabrication du matériel.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

# ecologits/impacts/llm.py
ALPHA, BETA, GAMMA = 1.1665273170451914e-06, -0.011205921025579175, 4.052928146734005e-05  # Wh / token de sortie
LOT = 64                    # requêtes traitées en parallèle par serveur
MEMOIRE_GPU = 80            # Go (H100 80 Go)
GPU_PAR_SERVEUR, PUISSANCE_SERVEUR_KW = 8, 1.2   # serveur hors GPU
PUE_ANTHROPIC = (1.09, 1.14)                     # docs/methodology/llm_inference.md, « Data center configuration »
MIX_USA_KGCO2E_PAR_KWH = 0.3844                  # electricity_mixes.json, zone USA (hébergement Anthropic)

# ecologits/data/models.json : paramètres en milliards, débit (tokens/s), délai du premier token (s)
MODELES = {
    "claude-haiku-5-5": {"total": (10, 35), "actifs": (10, 35), "tps": 155.0, "ttft": 1.34},       # dense
    "claude-sonnet-5-5": {"total": (293, 293), "actifs": (29, 88), "tps": 104.0, "ttft": 1.37},    # MoE
}


def _gpus(total_milliards: float) -> int:
    memoire = 1.2 * total_milliards * 16 / 8          # poids en 16 bits, 20 % de surcoût mémoire
    return 2 ** math.ceil(math.log2(math.ceil(memoire / MEMOIRE_GPU)))


def energie_wh(modele: str, appels: int, tokens_sortie: int, borne: int) -> float:
    """Énergie (Wh) d'une étape ; borne 0 = hypothèse basse, 1 = haute."""
    m = MODELES[modele]
    actifs, gpus, pue = m["actifs"][borne], _gpus(m["total"][borne]), PUE_ANTHROPIC[borne]
    gpu_wh = tokens_sortie * (ALPHA * math.exp(BETA * LOT) * actifs + GAMMA)
    latence_s = appels * m["ttft"] + tokens_sortie / m["tps"]
    serveur_wh = latence_s / 3600 * PUISSANCE_SERVEUR_KW * 1000 * gpus / GPU_PAR_SERVEUR / LOT
    return pue * (serveur_wh + gpus * gpu_wh)


def estimer(rapport: dict) -> tuple[float, float]:
    bornes = [0.0, 0.0]
    for etape in rapport["sobriete"]["par_etape"].values():
        modele = (etape.get("modele_servi") or [None])[0]
        if modele not in MODELES:
            raise SystemExit(f"Modèle sans hypothèse EcoLogits dans auditeur/energie.py : {modele}")
        for b in (0, 1):
            bornes[b] += energie_wh(modele, etape["appels"], etape["tokens_sortie"], b)
    return bornes[0], bornes[1]


def _f(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


if __name__ == "__main__":
    chemins = sys.argv[1:] or sys.exit("usage : python3 -m auditeur.energie rapports/<dépôt>/rapport.json …")
    total = [0.0, 0.0]
    print("| Dépôt | Énergie estimée | Émissions estimées (mix USA) |\n|---|---|---|")
    for c in chemins:
        r = json.loads(Path(c).read_text(encoding="utf-8"))
        bas, haut = estimer(r)
        total = [total[0] + bas, total[1] + haut]
        print(f"| {r['depot']} | {_f(bas)} à {_f(haut)} Wh | {_f(bas * MIX_USA_KGCO2E_PAR_KWH)} à "
              f"{_f(haut * MIX_USA_KGCO2E_PAR_KWH)} g CO2e |")
    print(f"| **Total** | **{_f(total[0])} à {_f(total[1])} Wh** | **{_f(total[0] * MIX_USA_KGCO2E_PAR_KWH)} à "
          f"{_f(total[1] * MIX_USA_KGCO2E_PAR_KWH)} g CO2e** |")
