"""Rendu du rapport : Markdown lisible + JSON exploitable par une machine.

Chaque constat cite `chemin:ligne` (chemin relatif à la racine du dépôt audité).
"""
from __future__ import annotations

import json
from collections import Counter
from dataclasses import asdict
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

from .indices import masquer
from .vulnerabilites import resume as resume_dependances
from .inventaire import en_dict, taille_lisible
from .pipeline import AXES, LIBELLES, SEVERITES, Config, Resultat

def _maintenant() -> datetime:
    return datetime.now(ZoneInfo("Europe/Paris"))


ICONES = {"critique": "🔴", "majeure": "🟠", "mineure": "🟡"}


def ecrire(res: Resultat, sortie: Path, cfg: Config, stats: dict, meta: dict) -> None:
    sortie.mkdir(parents=True, exist_ok=True)
    # Masquage final de tout le texte produit : aucun secret du dépôt audité ne doit être recommité ici.
    (sortie / "rapport.md").write_text(masquer(markdown(res, cfg, stats, meta)), encoding="utf-8")
    (sortie / "rapport.json").write_text(json.dumps(_masquer_tout({
        "depot": res.depot, **meta, "genere_le": _maintenant().isoformat(timespec="seconds"),
        "configuration": asdict(cfg), "sobriete": stats | {"duree_totale_s": res.duree_s},
        "constats": [asdict(c) for c in res.constats], "ecartes_par_le_verificateur": res.ecartes,
        "doublons_fusionnes": res.fusions, "dependances_npm_audit": res.dependances,
        "carte": res.carte, "erreurs": res.erreurs, "inventaire": en_dict(res.fichiers),
    }), ensure_ascii=False, indent=2), encoding="utf-8")


def _masquer_tout(x):
    """Applique le masquage des secrets à toutes les chaînes d'une structure JSON."""
    if isinstance(x, str):
        return masquer(x)
    if isinstance(x, list):
        return [_masquer_tout(v) for v in x]
    if isinstance(x, dict):
        return {k: _masquer_tout(v) for k, v in x.items()}
    return x


def _lies(c, par_chemin: dict) -> str:
    """Autres emplacements du même défaut, avec les faits mesurés pour un asset (poids, dimensions)."""
    out = []
    for e in c.emplacements_lies:
        f, faits = par_chemin.get(e), []
        if f:
            faits.append(taille_lisible(f.octets))
            if f.dimensions:
                faits.append(f"{f.dimensions[0]}×{f.dimensions[1]}")
        out.append(f"`{e}`" + (f" ({', '.join(faits)})" if faits else ""))
    return " · ".join(out)


def markdown(res: Resultat, cfg: Config, stats: dict, meta: dict) -> str:
    par_chemin = {f.chemin: f for f in res.fichiers}
    compte = Counter((c.axe, c.severite) for c in res.constats)
    L = [f"# Rapport d'audit : `{res.depot}`", "",
         f"Dépôt audité : {meta.get('source', res.depot)} · commit `{meta.get('commit', '?')}` · "
         f"généré le {_maintenant():%d/%m/%Y %H:%M} (heure de Paris) par le workflow agentique de ce dépôt, sans retouche manuelle.", ""]
    if res.carte.get("resume"):
        L += ["## L'application en bref", "", res.carte["resume"], ""]
    L += ["## Synthèse", "", "| Axe | 🔴 Critique | 🟠 Majeure | 🟡 Mineure | Total |", "|---|---|---|---|---|"]
    for axe in AXES:
        n = [compte[(axe, s)] for s in SEVERITES]
        L.append(f"| {LIBELLES[axe]} | {n[0]} | {n[1]} | {n[2]} | **{sum(n)}** |")
    L.append(f"| **Total** | {sum(compte[(a, 'critique')] for a in AXES)} | {sum(compte[(a, 'majeure')] for a in AXES)} | "
             f"{sum(compte[(a, 'mineure')] for a in AXES)} | **{len(res.constats)}** |")
    L += ["", "## Index des constats", "", "| # | Axe | Sévérité | Emplacement | Constat |", "|---|---|---|---|---|"]
    for i, c in enumerate(res.constats, 1):
        lies = "".join(f" · `{e}`" for e in c.emplacements_lies)
        L.append(f"| {i} | {LIBELLES[c.axe]} | {ICONES[c.severite]} {c.severite} | `{c.fichier}:{c.ligne}`{lies} | {c.titre.replace('|', '/')} |")
    num = 0
    for axe in AXES:
        L += ["", f"## {LIBELLES[axe]}", ""]
        cs = [c for c in res.constats if c.axe == axe]
        if not cs:
            L.append("_Aucun constat retenu sur cet axe._")
        for c in cs:
            num += 1
            L += [f"### {num}. {ICONES[c.severite]} [{c.severite.upper()}] {c.titre}", "",
                  f"- **Emplacement** : `{c.fichier}:{c.ligne}`",
                  f"- **Même défaut, vu aussi depuis** : {_lies(c, par_chemin)}" if c.emplacements_lies else "",
                  f"- **Extrait** : `{c.extrait.replace('`', '´')}`" if c.extrait else "",
                  f"- **Problème** : {c.probleme}",
                  f"- **Correction** : {c.correction}",
                  f"- **Référence** : {c.reference}", ""]
    s = stats
    lus = [f for f in res.fichiers if f.lu_par_agents]
    L += ["## Méthode et sobriété", "",
          f"- Fichiers inventoriés : {len(res.fichiers)} ; lus ligne à ligne par les agents : {len(lus)} ; "
          f"exclus (binaires, générés, lockfiles) : {len(res.fichiers) - len(lus)}.",
          f"- Modèles : détection `{cfg.modele_detection}`, cartographe `{cfg.modele_cartographe}`, "
          f"vérification `{cfg.modele_verification if cfg.verification else 'désactivée'}` (via Claude Code headless).",
          f"- Appels au modèle : {s['appels_modele']} (+ {s['appels_servis_par_cache']} servis par le cache), "
          f"tokens : {s['tokens_entree']} en entrée / {s['tokens_sortie']} en sortie, coût estimé : {s['cout_estime_usd']} $.",
          f"- Durée totale : {res.duree_s} s.",
          f"- Doublons inter-fichiers fusionnés par le code (même défaut vu depuis un asset et depuis la ligne qui le "
          f"cite, ou depuis le manifeste et l'import d'une dépendance) : {sum(len(f['fusionnes']) for f in res.fusions)}.",
          f"- Constats candidats écartés par le vérificateur (faux positifs probables, doublons) : {len(res.ecartes)}.",
          f"- Dépendances : {resume_dependances(res.dependances)}" if res.dependances else "", ""]
    exclus = [f for f in res.fichiers if not f.lu_par_agents]
    if exclus:
        L += ["<details><summary>Fichiers non lus ligne à ligne</summary>", ""]
        L += [f"- `{f.chemin}` ({taille_lisible(f.octets)}) : {f.raison_exclusion}" for f in exclus]
        L += ["", "</details>", ""]
    if res.erreurs:
        L += ["### Erreurs pendant l'exécution", ""] + [f"- {e}" for e in res.erreurs] + [""]
    L += ["## Limites", "",
          "Audit statique automatisé : les contrastes sont estimés depuis le code, sans rendu ; les vulnérabilités des "
          "dépendances npm viennent de `npm audit` (base GitHub Advisory) quand il est disponible, sinon des connaissances "
          "du modèle ; sans lockfile dans le dépôt, les dépendances transitives sont résolues le jour de l'audit ; "
          "le comportement à l'exécution n'est pas testé. Les constats sont à valider par un humain avant correction.", ""]
    return "\n".join(x for x in L if x is not None)
