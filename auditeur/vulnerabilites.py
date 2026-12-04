"""Faits sur les dépendances npm : vulnérabilités connues et paquets dépréciés (sans LLM).

Source : `npm audit --package-lock-only --json`, qui interroge la base GitHub Advisory,
plutôt que la mémoire du modèle (qui peut inventer ou dater une CVE).

`npm audit` a besoin d'un lockfile. Si le dépôt fournit le sien (`package-lock.json` ou
`npm-shrinkwrap.json`), il est utilisé tel quel : versions exactes. Sinon, l'arbre est résolu
dans un dossier temporaire par `npm install --package-lock-only --ignore-scripts`, qui ne lit
que les métadonnées du registre : rien n'est téléchargé ni exécuté, et le dépôt audité n'est
pas modifié. Les dépendances directes déclarées en version exacte gardent alors cette version ;
les dépendances transitives sont résolues au jour de l'audit.

Seules les dépendances directes sont rapportées, avec la ligne du manifeste qui les déclare.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

GRAVITES = {"critical": "critique", "high": "haute", "moderate": "modérée", "low": "faible", "info": "info"}
_ORDRE = list(GRAVITES)
LOCKS_NPM = ("package-lock.json", "npm-shrinkwrap.json")
DELAI_S = 240


def _npm(args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["npm", *args, "--no-fund", "--loglevel=error", "--no-update-notifier"],
                          cwd=cwd, capture_output=True, text=True, timeout=DELAI_S)


def _auditer_manifeste(racine: Path, manifeste: str, cache: Path | None) -> dict:
    """Renvoie {"audit": <json npm audit>, "lock": <json package-lock>, "lock_du_depot": bool} ou lève RuntimeError."""
    dossier = (racine / manifeste).parent
    pj = (racine / manifeste).read_bytes()
    lock = next((dossier / n for n in LOCKS_NPM if (dossier / n).is_file()), None)
    cle = hashlib.sha256(pj + (lock.read_bytes() if lock else b"")).hexdigest()[:24]
    fichier_cache = cache / f"npm-audit-{cle}.json" if cache else None
    if fichier_cache and fichier_cache.exists():
        return json.loads(fichier_cache.read_text(encoding="utf-8"))

    tmp = Path(tempfile.mkdtemp(prefix="auditeur-npm-"))
    try:
        (tmp / "package.json").write_bytes(pj)
        if lock:
            shutil.copy(lock, tmp / lock.name)
        else:
            p = _npm(["install", "--package-lock-only", "--ignore-scripts", "--no-audit", "--legacy-peer-deps",
                      "--engine-strict=false"], tmp)
            if p.returncode != 0 or not (tmp / "package-lock.json").exists():
                raise RuntimeError(f"résolution des dépendances impossible : {(p.stderr or p.stdout).strip()[-300:]}")
        p = _npm(["audit", "--package-lock-only", "--json"], tmp)  # code de sortie 1 = vulnérabilités trouvées
        try:
            audit = json.loads(p.stdout)
        except json.JSONDecodeError:
            raise RuntimeError(f"réponse de npm audit illisible : {(p.stderr or p.stdout).strip()[-300:]}") from None
        if "error" in audit and "vulnerabilities" not in audit:
            raise RuntimeError(f"npm audit : {str(audit['error'].get('summary') or audit['error'])[:300]}")
        lock_json = json.loads(next(tmp / n for n in LOCKS_NPM if (tmp / n).exists()).read_text(encoding="utf-8"))
        res = {"audit": audit, "lock": {"packages": {k: {c: v[c] for c in ("version", "deprecated") if c in v}
                                                      for k, v in lock_json.get("packages", {}).items()
                                                      if k.count("node_modules/") == 1}},
               "lock_du_depot": lock is not None}
        if fichier_cache:
            fichier_cache.parent.mkdir(parents=True, exist_ok=True)
            fichier_cache.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
        return res
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def auditer_dependances(racine: Path, deps: list[dict], cache: Path | None = None) -> dict:
    """Vulnérabilités et dépréciations des dépendances directes de chaque package.json.

    `deps` : sortie de inventaire.dependances_package_json (manifeste, ligne, nom, version, section).
    Renvoie {"outil", "statut": ok | indisponible | sans manifeste npm, "detail", "duree_s", "paquets": [...]}.
    """
    t0 = time.time()
    res = {"outil": "npm audit --package-lock-only (base GitHub Advisory)", "statut": "ok", "detail": "",
           "duree_s": 0.0, "manifestes": [], "paquets": []}
    manifestes = sorted({d["manifeste"] for d in deps})
    if not manifestes:
        res["statut"] = "sans manifeste npm"
        return res
    if shutil.which("npm") is None:
        res.update(statut="indisponible", detail="npm introuvable")
        return res
    erreurs = []
    for m in manifestes:
        try:
            brut = _auditer_manifeste(racine, m, cache)
        except (RuntimeError, OSError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            erreurs.append(f"{m} : {e}")
            continue
        res["manifestes"].append({"manifeste": m, "lockfile": "celui du dépôt" if brut["lock_du_depot"] else "résolu pour l'audit"})
        vulns = brut["audit"].get("vulnerabilities", {})
        paquets = brut["lock"]["packages"]
        for d in (x for x in deps if x["manifeste"] == m):
            v = vulns.get(d["nom"]) or {}
            p = paquets.get(f"node_modules/{d['nom']}", {})
            avis = [a for a in v.get("via", []) if isinstance(a, dict)] if v.get("isDirect") else []
            via = [a for a in v.get("via", []) if isinstance(a, str) and a != d["nom"]] if v.get("isDirect") else []
            if not avis and not via and not p.get("deprecated"):
                continue
            # La version proposée par `npm audit fix` (fixAvailable) peut rester touchée par d'autres avis
            # (ex. axios@0.21.4 face à des avis « <=0.31.0 ») : on ne garde que le fait « aucun correctif ».
            correctif = "aucune version corrigée publiée" if v.get("fixAvailable") is False and avis else ""
            res["paquets"].append({
                "manifeste": m, "ligne": d["ligne"], "nom": d["nom"], "section": d["section"],
                "version_declaree": d["version"], "version_resolue": p.get("version", ""),
                "gravite": v.get("severity", "") if (avis or via) else "",
                "vulnerabilites": sorted(({"gravite": a.get("severity", ""), "titre": a.get("title", ""),
                                           "avis": a.get("url", "").rsplit("/", 1)[-1], "url": a.get("url", ""),
                                           "versions_touchees": a.get("range", "")} for a in avis),
                                         key=lambda a: _ORDRE.index(a["gravite"]) if a["gravite"] in _ORDRE else 9),
                "via": sorted(set(via)), "correctif": correctif, "deprecie": p.get("deprecated", ""),
            })
    if erreurs:
        res["detail"] = " ; ".join(erreurs)
        if not res["manifestes"]:
            res["statut"] = "indisponible"
    res["duree_s"] = round(time.time() - t0, 1)
    return res


def faits(resultat: dict, manifeste: str | None = None) -> list[str]:
    """Lignes de faits, prêtes à être données à un agent (une par dépendance directe concernée)."""
    locks = {m["manifeste"]: m["lockfile"] for m in resultat.get("manifestes", [])}
    lignes = []
    for p in resultat.get("paquets", []):
        if manifeste and p["manifeste"] != manifeste:
            continue
        parties = []
        if p["vulnerabilites"]:
            parties.append(f"avis sur le paquet lui-même ({len(p['vulnerabilites'])}) : " + " ; ".join(
                f"{GRAVITES.get(a['gravite'], a['gravite'])} — {a['titre']} ({a['avis']}, versions touchées {a['versions_touchees']})"
                for a in p["vulnerabilites"][:6]) + (" ; …" if len(p["vulnerabilites"]) > 6 else ""))
        if p["via"]:
            date = " résolues le jour de l'audit, faute de lockfile dans le dépôt" if locks.get(p["manifeste"]) != "celui du dépôt" else ""
            parties.append(f"vulnérable seulement par des dépendances transitives{date} : " + ", ".join(p["via"][:6])
                           if not p["vulnerabilites"] else "et par des dépendances transitives : " + ", ".join(p["via"][:6]))
        if p["deprecie"]:
            parties.append(f"paquet déprécié par son auteur : « {p['deprecie'][:200]} »")
        if p["correctif"]:
            parties.append(f"correctif : {p['correctif']}")
        lignes.append(f"- {p['manifeste']}:{p['ligne']} {p['nom']}@{p['version_declaree']} ({p['section']}, "
                      f"version résolue {p['version_resolue'] or '?'}) — " + " ; ".join(parties))
    return lignes


def resume(resultat: dict) -> str:
    """Une phrase pour la section « Méthode » du rapport."""
    if resultat.get("statut") != "ok":
        return f"{resultat.get('outil', 'npm audit')} : {resultat.get('statut')}" + (
            f" ({resultat['detail']})" if resultat.get("detail") else "") + "."
    vuln = sum(1 for p in resultat["paquets"] if p["vulnerabilites"] or p["via"])
    dep = sum(1 for p in resultat["paquets"] if p["deprecie"])
    locks = ", ".join(f"`{m['manifeste']}` (lockfile {m['lockfile']})" for m in resultat["manifestes"])
    return (f"{resultat['outil']} sur {locks} : {vuln} dépendance(s) directe(s) vulnérable(s), "
            f"{dep} dépréciée(s), en {resultat['duree_s']} s." + (f" Erreurs : {resultat['detail']}." if resultat.get("detail") else ""))
