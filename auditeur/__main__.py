"""Point d'entrée : python3 -m auditeur <url-git|chemin> [options]"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

from .llm import ClientClaude, ErreurLLM, Statistiques
from .pipeline import Auditeur, Config
from .rapport import ecrire

RACINE = Path(__file__).resolve().parent.parent


def preparer_depot(cible: str) -> tuple[Path, str]:
    """Clone l'URL (une seule fois, dans work/depots/) ou utilise le chemin local."""
    if re.match(r"^(https?://|git@)", cible):
        nom = re.sub(r"\.git$", "", cible.rstrip("/").rsplit("/", 1)[-1])
        dest = RACINE / "work" / "depots" / nom
        if not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["git", "clone", "--quiet", "--depth", "1", cible, str(dest)], check=True)
        return dest, nom
    chemin = Path(cible).resolve()
    if not chemin.is_dir():
        sys.exit(f"Dépôt introuvable : {cible}")
    return chemin, chemin.name


def main() -> None:
    p = argparse.ArgumentParser(prog="auditeur", description="Audit accessibilité / sécurité / green IT d'un dépôt de code.")
    p.add_argument("cible", help="URL git ou chemin local du dépôt à auditer")
    p.add_argument("--sortie", help="dossier du rapport (défaut : rapports/<nom-du-dépôt>)")
    p.add_argument("--modele-detection", default="haiku")
    p.add_argument("--modele-verification", default="sonnet")
    p.add_argument("--modele-cartographe", default="haiku")
    p.add_argument("--sans-verification", action="store_true", help="désactive l'agent vérificateur")
    p.add_argument("--sans-cartographe", action="store_true", help="désactive l'agent cartographe")
    p.add_argument("--sans-cache", action="store_true", help="ignore le cache des réponses (work/cache/)")
    p.add_argument("--sans-npm-audit", action="store_true",
                   help="n'interroge pas la base de vulnérabilités npm (audit hors ligne)")
    p.add_argument("--paralleles", type=int, default=6)
    a = p.parse_args()

    racine, nom = preparer_depot(a.cible)
    commit = subprocess.run(["git", "-C", str(racine), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip() or "?"
    cfg = Config(a.modele_detection, a.modele_verification, a.modele_cartographe,
                 not a.sans_verification, not a.sans_cartographe, a.paralleles, npm_audit=not a.sans_npm_audit)
    stats = Statistiques()
    try:
        client = ClientClaude(None if a.sans_cache else RACINE / "work" / "cache" / nom, stats)
    except ErreurLLM as e:
        sys.exit(str(e))
    print(f"Audit de « {nom} » (commit {commit})")
    res = Auditeur(racine, nom, client, cfg).executer()
    sortie = Path(a.sortie) if a.sortie else RACINE / "rapports" / nom
    ecrire(res, sortie, cfg, stats.en_dict(), {"source": a.cible, "commit": commit})
    print(f"Rapport : {sortie / 'rapport.md'}")


if __name__ == "__main__":
    main()
