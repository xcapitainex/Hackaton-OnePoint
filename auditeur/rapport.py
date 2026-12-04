"""Rendu du rapport : Markdown lisible + JSON exploitable par une machine.

Chaque constat cite `chemin:ligne` (chemin relatif à la racine du dépôt audité).
Le Markdown et le SARIF se régénèrent depuis le JSON, sans appel au modèle :
    python3 -m auditeur.rapport rapports/<dépôt>/rapport.json
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from dataclasses import asdict
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

from .indices import masquer
from .vulnerabilites import resume as resume_dependances
from .inventaire import Fichier, en_dict, taille_lisible
from .pipeline import AXES, LIBELLES, SEVERITES, Config, Constat, Resultat

def _maintenant() -> datetime:
    return datetime.now(ZoneInfo("Europe/Paris"))


ICONES = {"critique": "🔴", "majeure": "🟠", "mineure": "🟡"}
_CODE = re.compile(r"(`[^`\n]*`)")


def _md(texte: str) -> str:
    """Texte rédigé par un agent, rendu tel quel : le HTML qu'il cite (`<select …>` dans une correction)
    est échappé hors des `code`, sinon le lecteur Markdown l'interprète et peut masquer la suite du rapport."""
    morceaux = _CODE.split(texte or "")
    return "".join(m if i % 2 else m.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                   for i, m in enumerate(morceaux))


def _champ(texte: str) -> str:
    """Champ d'un élément de liste : échappé, lignes suivantes indentées pour rester dans l'élément."""
    return "\n  ".join(_md(l.strip()) for l in (texte or "").splitlines() or [""])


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
    ecrire_sarif(sortie / "rapport.json")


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


def markdown(res: Resultat, cfg: Config, stats: dict, meta: dict, genere_le: datetime | None = None) -> str:
    par_chemin = {f.chemin: f for f in res.fichiers}
    compte = Counter((c.axe, c.severite) for c in res.constats)
    L = [f"# Rapport d'audit : `{res.depot}`", "",
         f"Dépôt audité : {meta.get('source', res.depot)} · commit `{meta.get('commit', '?')}` · "
         f"généré le {(genere_le or _maintenant()):%d/%m/%Y %H:%M} (heure de Paris) par le workflow agentique de ce dépôt, sans retouche manuelle.", ""]
    if res.carte.get("resume"):
        L += ["## L'application en bref", "", _champ(res.carte["resume"]), ""]
    L += ["## Synthèse", "", "| Axe | 🔴 Critique | 🟠 Majeure | 🟡 Mineure | Total |", "|---|---|---|---|---|"]
    for axe in AXES:
        n = [compte[(axe, s)] for s in SEVERITES]
        L.append(f"| {LIBELLES[axe]} | {n[0]} | {n[1]} | {n[2]} | **{sum(n)}** |")
    L.append(f"| **Total** | {sum(compte[(a, 'critique')] for a in AXES)} | {sum(compte[(a, 'majeure')] for a in AXES)} | "
             f"{sum(compte[(a, 'mineure')] for a in AXES)} | **{len(res.constats)}** |")
    L += ["", "## Index des constats", "", "| # | Axe | Sévérité | Emplacement | Constat |", "|---|---|---|---|---|"]
    for i, c in enumerate(res.constats, 1):
        lies = "".join(f" · `{e}`" for e in c.emplacements_lies)
        L.append(f"| {i} | {LIBELLES[c.axe]} | {ICONES[c.severite]} {c.severite} | `{c.fichier}:{c.ligne}`{lies} | {_md(c.titre).replace('|', '/')} |")
    num = 0
    for axe in AXES:
        L += ["", f"## {LIBELLES[axe]}", ""]
        cs = [c for c in res.constats if c.axe == axe]
        if not cs:
            L.append("_Aucun constat retenu sur cet axe._")
        for c in cs:
            num += 1
            L += [f"### {num}. {ICONES[c.severite]} [{c.severite.upper()}] {_md(c.titre)}", "",
                  f"- **Emplacement** : `{c.fichier}:{c.ligne}`",
                  f"- **Même défaut, vu aussi depuis** : {_lies(c, par_chemin)}" if c.emplacements_lies else "",
                  f"- **Extrait** : `{c.extrait.replace('`', '´')}`" if c.extrait else "",
                  f"- **Problème** : {_champ(c.probleme)}",
                  f"- **Correction** : {_champ(c.correction)}",
                  f"- **Référence** : {_champ(c.reference)}", ""]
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
        L += ["### Erreurs pendant l'exécution", ""] + [f"- {_champ(e)}" for e in res.erreurs] + [""]
    L += ["## Limites", "",
          "Audit statique automatisé : les contrastes sont estimés depuis le code, sans rendu ; les vulnérabilités des "
          "dépendances npm viennent de `npm audit` (base GitHub Advisory) quand il est disponible, sinon des connaissances "
          "du modèle ; sans lockfile dans le dépôt, les dépendances transitives sont résolues le jour de l'audit ; "
          "le comportement à l'exécution n'est pas testé. Les constats sont à valider par un humain avant correction.", ""]
    return "\n".join(x for x in L if x is not None)


NIVEAUX_SARIF = {"critique": "error", "majeure": "warning", "mineure": "note"}
GRAVITE_SECURITE = {"critique": "9.0", "majeure": "7.0", "mineure": "4.0"}  # échelle lue par GitHub code scanning


def _emplacement(texte: str) -> dict:
    chemin, _, ligne = texte.rpartition(":")
    if not chemin or not ligne.isdigit():
        chemin, ligne = texte, "1"
    return {"physicalLocation": {"artifactLocation": {"uri": chemin, "uriBaseId": "SRCROOT"},
                                 "region": {"startLine": max(1, int(ligne))}}}


def sarif(d: dict) -> dict:
    """Constats de rapport.json au format SARIF 2.1.0 (GitHub code scanning, extensions d'éditeur)."""
    regles = [{"id": f"{axe}/{sev}", "name": f"{LIBELLES[axe]} ({sev})",
               "shortDescription": {"text": f"Constat {sev} sur l'axe {LIBELLES[axe]}"},
               "defaultConfiguration": {"level": NIVEAUX_SARIF[sev]},
               "properties": {"tags": [axe], **({"security-severity": GRAVITE_SECURITE[sev]} if axe == "securite" else {})}}
              for axe in AXES for sev in SEVERITES]
    index = {r["id"]: i for i, r in enumerate(regles)}
    resultats = []
    for c in d["constats"]:
        regle = f"{c['axe']}/{c['severite']}"
        r = {"ruleId": regle, "ruleIndex": index[regle], "level": NIVEAUX_SARIF[c["severite"]],
             "message": {"text": f"{c['titre']}. {c['probleme']} Correction : {c['correction']}"},
             "locations": [_emplacement(f"{c['fichier']}:{c['ligne']}")],
             "properties": {"axe": c["axe"], "severite": c["severite"], "correction": c["correction"],
                            "reference": c["reference"], "extrait": c["extrait"]}}
        if c.get("emplacements_lies"):
            r["relatedLocations"] = [{"id": i, **_emplacement(e)} for i, e in enumerate(c["emplacements_lies"])]
        resultats.append(r)
    run = {"tool": {"driver": {"name": "auditeur", "informationUri": "https://github.com/xcapitainex/Hackaton-OnePoint",
                               "rules": regles}},
           "originalUriBaseIds": {"SRCROOT": {"description": {"text": f"Racine du dépôt audité {d['depot']}"}}},
           "results": resultats}
    if str(d.get("source", "")).startswith(("http://", "https://")) and d.get("commit"):
        run["versionControlProvenance"] = [{"repositoryUri": d["source"], "revisionId": d["commit"]}]
    return {"$schema": "https://json.schemastore.org/sarif-2.1.0.json", "version": "2.1.0", "runs": [run]}


def ecrire_sarif(chemin_json: Path) -> Path:
    d = json.loads(chemin_json.read_text(encoding="utf-8"))
    sortie = chemin_json.with_name("rapport.sarif")
    sortie.write_text(json.dumps(sarif(d), ensure_ascii=False, indent=2), encoding="utf-8")
    return sortie


def rendre_depuis_json(chemin: Path) -> Path:
    """Réécrit rapport.md à partir de rapport.json (mêmes constats, mêmes métriques, même date de génération)."""
    d = json.loads(chemin.read_text(encoding="utf-8"))
    fichiers = [Fichier(**{k: v for k, v in f.items() if k != "lu_par_agents"}) for f in d["inventaire"]]
    for f in fichiers:
        f.dimensions = tuple(f.dimensions) if f.dimensions else None
    sobriete = dict(d["sobriete"])
    res = Resultat(depot=d["depot"], fichiers=fichiers, carte=d.get("carte") or {},
                   constats=[Constat(**c) for c in d["constats"]], ecartes=d["ecartes_par_le_verificateur"],
                   fusions=d["doublons_fusionnes"], dependances=d.get("dependances_npm_audit") or {},
                   erreurs=d.get("erreurs") or [], duree_s=sobriete.pop("duree_totale_s", 0.0))
    meta = {k: d[k] for k in ("source", "commit") if k in d}
    md = chemin.with_name("rapport.md")
    md.write_text(masquer(markdown(res, Config(**d["configuration"]), sobriete, meta,
                                   datetime.fromisoformat(d["genere_le"]))), encoding="utf-8")
    return md


if __name__ == "__main__":
    for x in sys.argv[1:] or sys.exit("usage : python3 -m auditeur.rapport rapports/<dépôt>/rapport.json …"):
        print(rendre_depuis_json(Path(x)), ecrire_sarif(Path(x)))
