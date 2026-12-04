"""Orchestration du workflow agentique.

  1. inventaire   (déterministe) : tri des fichiers, poids, dimensions, dépendances
  2. cartographe  (agent, outils lecture seule) : rôle des fichiers, pistes transverses
  3. détection    (agents, sans outils) : 1 appel = 1 fichier (ou tranche) × 1 axe
     + structure  (agent) : assets lourds, artefacts commités, dépendances
  4. ancrage      (déterministe) : l'extrait cité est recherché dans le fichier
                  pour corriger le numéro de ligne ; secrets masqués
  5. vérification (agent) : 1 appel par fichier, élimine faux positifs et doublons,
                  recalibre la sévérité
  6. rapport      (déterministe) : Markdown + JSON
"""
from __future__ import annotations

import re
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from . import indices as ind
from .inventaire import (Fichier, dependances_package_json, inventorier, lire_texte, numeroter,
                         resume_inventaire, tranches)
from .llm import ClientClaude, ErreurLLM

PROMPTS = Path(__file__).resolve().parent.parent / "prompts"
AXES = ("accessibilite", "securite", "green-it")
LIBELLES = {"accessibilite": "Accessibilité", "securite": "Sécurité", "green-it": "Green IT"}
SEVERITES = ("critique", "majeure", "mineure")

_CONSTAT = {
    "type": "object",
    "properties": {
        "ligne": {"type": "integer"},
        "extrait": {"type": "string"},
        "titre": {"type": "string"},
        "probleme": {"type": "string"},
        "severite": {"type": "string", "enum": list(SEVERITES)},
        "correction": {"type": "string"},
        "reference": {"type": "string"},
    },
    "required": ["ligne", "extrait", "titre", "probleme", "severite", "correction", "reference"],
}
SCHEMA_DETECTION = {"type": "object", "properties": {"constats": {"type": "array", "items": _CONSTAT}},
                    "required": ["constats"]}
SCHEMA_STRUCTURE = {"type": "object", "properties": {"constats": {"type": "array", "items": {
    **_CONSTAT, "properties": {**_CONSTAT["properties"], "fichier": {"type": "string"},
                               "axe": {"type": "string", "enum": ["securite", "green-it"]}},
    "required": _CONSTAT["required"] + ["fichier", "axe"]}}}, "required": ["constats"]}
SCHEMA_CARTE = {"type": "object", "properties": {
    "resume": {"type": "string"},
    "roles": {"type": "array", "items": {"type": "object", "properties": {
        "chemin": {"type": "string"}, "role": {"type": "string", "enum": ["front", "back", "config", "test", "outil", "mort"]}},
        "required": ["chemin", "role"]}},
    "pistes": {"type": "array", "items": {"type": "object", "properties": {
        "axe": {"type": "string", "enum": list(AXES)}, "fichiers": {"type": "array", "items": {"type": "string"}},
        "description": {"type": "string"}}, "required": ["axe", "fichiers", "description"]}}},
    "required": ["resume", "roles", "pistes"]}
SCHEMA_VERIF = {"type": "object", "properties": {"decisions": {"type": "array", "items": {"type": "object", "properties": {
    "id": {"type": "integer"}, "garder": {"type": "boolean"}, "doublon_de": {"type": ["integer", "null"]},
    "ligne": {"type": "integer"}, "severite": {"type": "string", "enum": list(SEVERITES)}, "raison": {"type": "string"}},
    "required": ["id", "garder", "ligne", "severite", "raison"]}}}, "required": ["decisions"]}


@dataclass
class Config:
    modele_detection: str = "haiku"
    modele_verification: str = "sonnet"
    modele_cartographe: str = "haiku"
    verification: bool = True
    cartographe: bool = True
    paralleles: int = 6


@dataclass
class Constat:
    axe: str
    fichier: str
    ligne: int
    extrait: str
    titre: str
    probleme: str
    severite: str
    correction: str
    reference: str
    source: str = ""            # tâche qui l'a produit
    ancrage: str = "exact"      # exact | corrigé | approximatif
    verification: str = ""      # raison donnée par le vérificateur


@dataclass
class Resultat:
    depot: str
    fichiers: list[Fichier]
    carte: dict = field(default_factory=dict)
    constats: list[Constat] = field(default_factory=list)
    ecartes: list[dict] = field(default_factory=list)
    erreurs: list[str] = field(default_factory=list)
    duree_s: float = 0.0


def _prompt(*noms: str) -> str:
    return "\n\n".join((PROMPTS / f"{n}.md").read_text(encoding="utf-8") for n in noms)


def axes_pour(f: Fichier, role: str) -> tuple[str, ...]:
    """Découpage en tâches : quels axes ont un sens pour ce fichier."""
    n = f.nature
    if n == "balisage":
        return AXES
    if n == "style":
        return ("accessibilite", "green-it")
    if n == "script":
        return AXES if role == "front" else ("securite", "green-it")
    if n in {"config", "autre", "svg"}:
        return ("securite", "green-it") if n != "svg" else ()
    if n in {"env", "test", "donnees"}:
        return ("securite",)
    return ()


def _ancrer(c: Constat, lignes: list[str]) -> None:
    """Corrige le numéro de ligne en retrouvant l'extrait cité dans le fichier."""
    norm = lambda s: re.sub(r"\s+", " ", s).strip()
    extrait = norm(c.extrait)
    if not lignes:
        c.ligne, c.ancrage = 1, "approximatif"
        return
    if 1 <= c.ligne <= len(lignes) and extrait and extrait in norm(lignes[c.ligne - 1]):
        return
    if extrait:
        candidats = [i for i, l in enumerate(lignes, 1) if extrait in norm(l)]
        if not candidats and len(extrait) > 25:  # extrait recopié sur plusieurs lignes : on prend le début
            candidats = [i for i, l in enumerate(lignes, 1) if extrait[:25] in norm(l)]
        if candidats:
            c.ligne = min(candidats, key=lambda i: abs(i - c.ligne))
            c.ancrage = "corrigé"
            return
    c.ligne = min(max(c.ligne, 1), len(lignes))
    c.ancrage = "approximatif"


class Auditeur:
    def __init__(self, racine: Path, nom: str, client: ClientClaude, config: Config, journal=print):
        self.racine, self.nom, self.client, self.cfg, self.log = racine, nom, client, config, journal

    # -- étape 2 ----------------------------------------------------------------------------
    def cartographier(self, res: Resultat) -> None:
        message = (f"Dépôt « {self.nom} ». Inventaire déterministe :\n\n{resume_inventaire(res.fichiers)}\n\n"
                   "Explore le dépôt et rends ta carte.")
        try:
            res.carte = self.client.appeler(etape="cartographe", modele=self.cfg.modele_cartographe,
                                            systeme=_prompt("cartographe"), message=message, schema=SCHEMA_CARTE,
                                            outils=["Read", "Glob", "Grep"], cwd=self.racine)
        except ErreurLLM as e:
            res.erreurs.append(str(e))
            res.carte = {"resume": "", "roles": [], "pistes": []}

    # -- étape 3 ----------------------------------------------------------------------------
    def _detecter(self, f: Fichier, axe: str, debut: int, fin: int) -> list[Constat]:
        texte = lire_texte(self.racine / f.chemin)
        lignes = texte.splitlines()
        indices = [i for i in ind.indices(texte, f.nature, axe)
                   if not i.startswith("L") or debut <= int(re.match(r"L(\d+)", i).group(1)) <= fin]
        pistes = [p for p in self.carte_pistes if p["axe"] == axe and f.chemin in p["fichiers"]]
        tranche = f" (tranche lignes {debut}–{fin} sur {f.lignes})" if (debut, fin) != (1, max(f.lignes, 1)) else ""
        message = "\n".join([
            f"Dépôt : {self.nom}",
            f"Contexte de l'application : {self.carte_resume or 'non disponible'}",
            f"Fichier : `{f.chemin}` (nature : {f.nature}, rôle : {self.roles.get(f.chemin, 'inconnu')}, {f.lignes} lignes){tranche}",
            f"Axe : {LIBELLES[axe]}",
            "",
            "Pistes du cartographe (à vérifier) :" if pistes else "",
            *[f"- {ind.masquer(p['description'])}" for p in pistes],
            "Indices automatiques (à confirmer en lisant le code : peuvent être des faux positifs) :" if indices else "",
            *[f"- {i}" for i in indices[:60]],
            "",
            "Contenu (numéro | code) :",
            numeroter(texte, debut, fin),
        ])
        sortie = self.client.appeler(etape=f"detection-{axe}", modele=self.cfg.modele_detection,
                                     systeme=_prompt("commun", axe), message=message, schema=SCHEMA_DETECTION)
        res = []
        for c in sortie.get("constats", []):
            k = Constat(axe=axe, fichier=f.chemin, source=f"detection-{axe}", **{x: c[x] for x in _CONSTAT["required"]})
            _ancrer(k, lignes)
            res.append(k)
        return res

    def _structure(self, res: Resultat) -> list[Constat]:
        deps = dependances_package_json(self.racine, res.fichiers)
        confs = [f for f in res.fichiers if f.chemin.rsplit("/", 1)[-1] in {".gitignore", ".dockerignore"}]
        message = "\n".join([
            f"Dépôt : {self.nom}", f"Contexte : {self.carte_resume or 'non disponible'}", "",
            "Inventaire :", resume_inventaire(res.fichiers), "",
            "Dépendances déclarées (manifeste:ligne, nom, version, usages trouvés dans le code) :",
            *[f"- {d['manifeste']}:{d['ligne']} {d['nom']}@{d['version']} ({d['section']}) — {d['nb_usages']} usage(s) {', '.join(d['usages'])}" for d in deps],
            "", *[f"Contenu de `{f.chemin}` :\n{numeroter(lire_texte(self.racine / f.chemin))}" for f in confs],
        ])
        sortie = self.client.appeler(etape="structure", modele=self.cfg.modele_detection,
                                     systeme=_prompt("commun", "structure"), message=message, schema=SCHEMA_STRUCTURE)
        chemins = {f.chemin: f for f in res.fichiers}
        out = []
        for c in sortie.get("constats", []):
            fichier = c["fichier"].lstrip("./")
            k = Constat(fichier=fichier, source="structure", **{x: c[x] for x in _CONSTAT["required"] + ["axe"] if x != "fichier"})
            f = chemins.get(fichier)
            if f and f.texte and f.lu_par_agents:
                _ancrer(k, lire_texte(self.racine / fichier).splitlines())
            elif f:
                k.ligne, k.ancrage = 1, "fichier binaire"
            else:
                k.ancrage = "fichier introuvable"
            out.append(k)
        return out

    # -- étape 5 ----------------------------------------------------------------------------
    def _verifier(self, fichier: str, constats: list[Constat], res: Resultat) -> list[Constat]:
        f = next((x for x in res.fichiers if x.chemin == fichier), None)
        if f and f.texte and f.lu_par_agents:
            contexte = numeroter(lire_texte(self.racine / fichier))
        else:
            contexte = "(fichier non textuel : faits de l'inventaire)\n" + resume_inventaire([x for x in res.fichiers if x.chemin == fichier])
        propositions = "\n".join(
            f"- id {i} | axe {c.axe} | ligne {c.ligne} | {c.severite} | {c.titre} — {c.probleme} | extrait : `{c.extrait}`"
            for i, c in enumerate(constats))
        message = f"Dépôt : {self.nom}\nFichier : `{fichier}`\n\nConstats proposés :\n{propositions}\n\nContenu :\n{contexte}"
        sortie = self.client.appeler(etape="verification", modele=self.cfg.modele_verification,
                                     systeme=_prompt("verificateur"), message=message, schema=SCHEMA_VERIF)
        decisions = {d["id"]: d for d in sortie.get("decisions", [])}
        gardes = []
        for i, c in enumerate(constats):
            d = decisions.get(i)
            if d is None:  # pas de décision : on garde par prudence
                gardes.append(c)
                continue
            if d["garder"]:
                c.severite, c.verification = d["severite"], d["raison"]
                if d["ligne"] != c.ligne and f and f.texte:
                    c.ligne, c.ancrage = d["ligne"], "corrigé par le vérificateur"
                gardes.append(c)
            else:
                res.ecartes.append({"fichier": fichier, "ligne": c.ligne, "axe": c.axe, "titre": c.titre,
                                    "raison": d["raison"], "doublon_de": d.get("doublon_de")})
        return gardes

    # -- enchaînement -----------------------------------------------------------------------
    def executer(self) -> Resultat:
        t0 = time.time()
        res = Resultat(depot=self.nom, fichiers=inventorier(self.racine))
        lus = [f for f in res.fichiers if f.lu_par_agents]
        self.log(f"[1/5] inventaire : {len(res.fichiers)} fichiers, {len(lus)} lus par les agents")

        if self.cfg.cartographe:
            self.log("[2/5] cartographe : exploration du dépôt…")
            self.cartographier(res)
        self.carte_resume = ind.masquer(res.carte.get("resume", ""))
        self.carte_pistes = res.carte.get("pistes", [])
        self.roles = {r["chemin"].lstrip("./"): r["role"] for r in res.carte.get("roles", [])}

        taches = [(f, axe, d, fn) for f in lus if self.roles.get(f.chemin) != "mort"
                  for axe in axes_pour(f, self.roles.get(f.chemin, "front" if f.nature == "script" and not re.search(r"(server|routes?|api|db|middleware|jobs?|src/utils)", f.chemin) else "back"))
                  for d, fn in tranches(f.lignes)]
        self.log(f"[3/5] détection : {len(taches)} tâches (fichier × axe) + structure, {self.cfg.paralleles} en parallèle")
        bruts: list[Constat] = []
        with ThreadPoolExecutor(self.cfg.paralleles) as pool:
            futurs = [pool.submit(self._detecter, *t) for t in taches] + [pool.submit(self._structure, res)]
            for fu in futurs:
                try:
                    bruts.extend(fu.result())
                except ErreurLLM as e:
                    res.erreurs.append(str(e))
        # Les fichiers « morts » restent signalés comme tels par le cartographe.
        self.log(f"      {len(bruts)} constats candidats")

        if self.cfg.verification and bruts:
            par_fichier: dict[str, list[Constat]] = {}
            for c in bruts:
                par_fichier.setdefault(c.fichier, []).append(c)
            self.log(f"[4/5] vérification : {len(par_fichier)} fichiers")
            with ThreadPoolExecutor(self.cfg.paralleles) as pool:
                futurs = {pool.submit(self._verifier, fi, cs, res): cs for fi, cs in par_fichier.items()}
                for fu, cs in futurs.items():
                    try:
                        res.constats.extend(fu.result())
                    except ErreurLLM as e:
                        res.erreurs.append(str(e))
                        res.constats.extend(cs)
        else:
            res.constats = bruts

        for c in res.constats:  # jamais de secret en clair dans nos rapports
            for champ in ("extrait", "titre", "probleme", "correction", "verification"):
                setattr(c, champ, ind.masquer(getattr(c, champ)))
        ordre = {s: i for i, s in enumerate(SEVERITES)}
        res.constats.sort(key=lambda c: (AXES.index(c.axe), ordre[c.severite], c.fichier, c.ligne))
        res.duree_s = round(time.time() - t0, 1)
        self.log(f"[5/5] {len(res.constats)} constats retenus, {len(res.ecartes)} écartés, en {res.duree_s} s")
        return res
