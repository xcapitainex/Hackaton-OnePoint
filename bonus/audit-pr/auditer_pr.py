"""Prototype : audit d'une pull request, limité à ce qu'elle introduit.

    python3 bonus/audit-pr/auditer_pr.py <chemin-du-dépôt> --base <branche-ou-commit> [--sortie DOSSIER]

Réutilise le moteur de l'agent (auditeur/) sans le modifier :
- seuls les fichiers modifiés depuis la base sont lus par la détection, et seulement les tranches qui contiennent
  une ligne modifiée ;
- seuls les constats posés sur une ligne ajoutée ou modifiée sont gardés : la PR est jugée sur ce qu'elle apporte,
  pas sur la dette existante du dépôt ;
- pas de cartographe ni de tâche structure (vue de tout le dépôt) ; `npm audit` seulement si package.json change ;
- code de sortie 1 si la PR introduit au moins un constat critique (utilisable comme statut bloquant en CI).
Le rapport est écrit en Markdown, JSON et SARIF (annotations de revue de code sur GitHub).
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from auditeur.llm import ClientClaude, ErreurLLM, Statistiques  # noqa: E402
from auditeur.pipeline import Auditeur, Config  # noqa: E402
from auditeur.rapport import ecrire  # noqa: E402


def lignes_modifiees(depot: Path, base: str) -> dict[str, set[int]]:
    """Lignes ajoutées ou modifiées par fichier, entre la base et HEAD (git diff -U0)."""
    diff = subprocess.run(["git", "-C", str(depot), "diff", "-U0", "--no-color", f"{base}...HEAD"],
                          capture_output=True, text=True, check=True).stdout
    lignes: dict[str, set[int]] = {}
    fichier = None
    for l in diff.splitlines():
        if l.startswith("+++ "):
            fichier = None if l == "+++ /dev/null" else l[6:] if l.startswith("+++ b/") else l[4:]
        elif l.startswith("@@") and fichier:
            m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", l)
            debut, n = int(m.group(1)), int(m.group(2) or 1)
            lignes.setdefault(fichier, set()).update(range(debut, debut + n))
    return {f: ls for f, ls in lignes.items() if ls}


class AuditeurPR(Auditeur):
    def __init__(self, *args, modifiees: dict[str, set[int]], **kwargs):
        super().__init__(*args, **kwargs)
        self.modifiees = modifiees

    def _detecter(self, f, axe, debut, fin):
        lignes = self.modifiees.get(f.chemin, set())
        if not any(debut <= n <= fin for n in lignes):
            return []                      # fichier ou tranche non touchés : aucun appel au modèle
        return super()._detecter(f, axe, debut, fin)

    def _structure(self, res):
        return []                          # vue de tout le dépôt : hors du périmètre d'une PR

    def _aucun_axe_vide(self, res):
        pass                               # une PR qui ne touche qu'un axe n'a rien à signaler sur les autres

    def executer(self):
        res = super().executer()
        def introduit(c) -> bool:
            if c.ligne in self.modifiees.get(c.fichier, set()):
                return True
            return any(e.rpartition(":")[0] in self.modifiees and e.rpartition(":")[2].isdigit()
                       and int(e.rpartition(":")[2]) in self.modifiees[e.rpartition(":")[0]]
                       for e in c.emplacements_lies)
        hors = [c for c in res.constats if not introduit(c)]
        res.constats = [c for c in res.constats if introduit(c)]
        self.log(f"      {len(res.constats)} constat(s) sur les lignes modifiées, {len(hors)} hors du diff ignoré(s)")
        return res


def main() -> None:
    p = argparse.ArgumentParser(description="Audit d'une pull request : seulement ce qu'elle introduit.")
    p.add_argument("depot", help="chemin local du dépôt, sur la branche de la PR")
    p.add_argument("--base", required=True, help="branche ou commit de base (ex. origin/main)")
    p.add_argument("--sortie", help="dossier du rapport (défaut : rapports-pr/<dépôt>)")
    p.add_argument("--sans-cache", action="store_true")
    a = p.parse_args()

    depot = Path(a.depot).resolve()
    modifiees = lignes_modifiees(depot, a.base)
    print(f"PR sur « {depot.name} » : {len(modifiees)} fichier(s) modifié(s), "
          f"{sum(map(len, modifiees.values()))} ligne(s) ajoutée(s) ou modifiée(s)")
    if not modifiees:
        sys.exit(0)
    cfg = Config(cartographe=False, npm_audit=any(f.endswith("package.json") for f in modifiees))
    stats = Statistiques()
    try:
        client = ClientClaude(None if a.sans_cache else RACINE / "work" / "cache" / f"pr-{depot.name}", stats)
    except ErreurLLM as e:
        sys.exit(str(e))
    res = AuditeurPR(depot, depot.name, client, cfg, modifiees=modifiees).executer()
    commit = subprocess.run(["git", "-C", str(depot), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    sortie = Path(a.sortie) if a.sortie else RACINE / "rapports-pr" / depot.name
    ecrire(res, sortie, cfg, stats.en_dict(), {"source": str(depot.name), "commit": commit, "mode": f"pull request depuis {a.base}"})
    critiques = [c for c in res.constats if c.severite == "critique"]
    print(f"Rapport : {sortie / 'rapport.md'} ({len(res.constats)} constat(s), dont {len(critiques)} critique(s))")
    sys.exit(1 if critiques else 0)


if __name__ == "__main__":
    main()
