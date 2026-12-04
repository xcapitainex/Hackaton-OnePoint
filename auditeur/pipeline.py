"""Orchestration du workflow agentique.

  1. inventaire   (déterministe) : tri des fichiers, poids, dimensions, dépendances
  2. cartographe  (agent, outils lecture seule) : rôle des fichiers, pistes transverses
  3. détection    (agents, sans outils) : 1 appel = 1 fichier (ou tranche) × 1 axe
     + structure  (agent) : assets lourds, artefacts commités, dépendances
  1 bis. npm audit (déterministe, en parallèle du cartographe) : vulnérabilités et
                  paquets dépréciés des dépendances directes, donnés comme faits aux agents
  4. ancrage      (déterministe) : l'extrait cité est recherché dans le fichier
                  pour corriger le numéro de ligne ; secrets masqués
  5. vérification (agent) : 1 appel par fichier lu (+ 1 pour tous les fichiers non lus),
                  élimine faux positifs et doublons, recalibre la sévérité
     fusion       (déterministe) : un même défaut vu depuis deux fichiers (image lourde
                  vue depuis l'asset et depuis la ligne qui la cite, dépendance vue depuis
                  le manifeste et depuis son import) devient un seul constat
  6. rapport      (déterministe) : Markdown + JSON
"""
from __future__ import annotations

import re
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field, replace
from pathlib import Path

from . import indices as ind
from . import vulnerabilites as vuln
from .inventaire import (EXT_IMAGES, EXT_MEDIAS, EXT_POLICES, Fichier, dependances_package_json, inventorier,
                         lire_texte, numeroter, resume_inventaire, tranches)
from .llm import ClientClaude, ErreurLLM

PROMPTS = Path(__file__).resolve().parent.parent / "prompts"
AXES = ("accessibilite", "securite", "green-it")
LIBELLES = {"accessibilite": "Accessibilité", "securite": "Sécurité", "green-it": "Green IT"}
SEVERITES = ("critique", "majeure", "mineure")
NON_LUS = "(fichiers non lus ligne à ligne)"
_CREATE_TABLE = re.compile(r"(?i)\bCREATE\s+TABLE\b")
_REQUETE = re.compile(r"\b(WHERE|ORDER\s+BY|JOIN|GROUP\s+BY)\s+[\w.]+")  # mots-clés SQL en capitales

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
SCHEMA_DETECTION = {"type": "object", "properties": {
    "revue": {"type": "array", "items": {"type": "object", "properties": {
        "point": {"type": "integer"}, "verdict": {"type": "string"}}, "required": ["point", "verdict"]}},
    "constats": {"type": "array", "items": _CONSTAT}},
    "required": ["revue", "constats"]}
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
    npm_audit: bool = True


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
    # Autres emplacements du même défaut : « chemin » (asset) ou « chemin:ligne » (vu depuis un autre fichier)
    emplacements_lies: list[str] = field(default_factory=list)


@dataclass
class Resultat:
    depot: str
    fichiers: list[Fichier]
    carte: dict = field(default_factory=dict)
    constats: list[Constat] = field(default_factory=list)
    ecartes: list[dict] = field(default_factory=list)
    fusions: list[dict] = field(default_factory=list)
    dependances: dict = field(default_factory=dict)   # faits npm audit (vulnérabilités, dépréciations)
    erreurs: list[str] = field(default_factory=list)
    duree_s: float = 0.0


def _relatif(chemin: str) -> str:
    """Chemin relatif à la racine du dépôt, tel que l'inventaire l'écrit (« ./src/a.js » → « src/a.js »).
    Ne pas utiliser lstrip("./") : il retirerait aussi le point de « .gitignore » ou de « .github/ »."""
    chemin = chemin.strip().replace("\\", "/")
    while chemin.startswith(("./", "/")):
        chemin = chemin[2:] if chemin.startswith("./") else chemin[1:]
    return chemin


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


# -- fusion des doublons inter-fichiers (déterministe) ------------------------------------------
# Le vérificateur travaille fichier par fichier : il ne peut pas voir qu'une image lourde signalée
# sur `img/logo.png` (tâche structure) et sur `index.html:13` (tâche index.html × green IT) est
# un seul et même défaut. Ce regroupement-là est fait ici, par le code, après la vérification
# (avant, seuls les poids et dimensions mesurés des images sont rattachés aux constats).

NATURES_ASSET = {"image", "svg", "police", "media"}
EXT_ASSET = EXT_IMAGES | EXT_POLICES | EXT_MEDIAS | {".svg"}
# Un constat sur le poids d'un asset parle de poids, de format ou de dimensions…
_SUJET_POIDS = re.compile(r"\d\s*(?:[kKmM][oObB]|octets)\b|\bpoids\b|\blourd|volumineu|compress|\bwebp\b|\bavif\b|"
                          r"redimension|dimension|résolution|\d+\s*[x×]\s*\d+|srcset|optimis", re.I)
# … et non d'artefact de build commité (un autre défaut, même s'il cite la même image).
_SUJET_ARTEFACT = re.compile(r"artefact|commit|versionn|source ?maps?|\.map\b|\bbuild\b", re.I)


@dataclass
class _Ressource:
    nom: str                    # nom recherché dans le texte des constats (fichier ou paquet)
    fichiers: set[str]          # fichiers qui SONT la ressource (l'asset et ses copies identiques)
    lignes: set[str]            # « chemin:ligne » qui la citent (asset) ou la déclarent / l'importent (paquet)
    preferees: set[str]         # emplacements préférés pour le constat fusionné
    asset: bool


def _ressources(fichiers: list[Fichier], deps: list[dict]) -> list[_Ressource]:
    res: list[_Ressource] = []
    assets = [f for f in fichiers if f.nature in NATURES_ASSET
              or (f.nature == "genere" and Path(f.chemin).suffix.lower() in EXT_ASSET)]
    copies: dict[tuple[str, int], list[Fichier]] = {}
    for f in assets:  # même nom et même poids : la même image (ex. public/img/x.png et sa copie dist/img/x.png)
        copies.setdefault((f.chemin.rsplit("/", 1)[-1], f.octets), []).append(f)
    for (nom, _), fs in copies.items():
        refs = {r for f in fs for r in f.references}
        res.append(_Ressource(nom, {f.chemin for f in fs}, refs, refs, asset=True))
    for d in deps:
        if d["ligne"]:
            decl = f"{d['manifeste']}:{d['ligne']}"
            res.append(_Ressource(d["nom"], set(), {decl, *d["usages"]}, {decl}, asset=False))
    return res


def _mentionne(texte: str, nom: str) -> bool:
    return re.search(r"(?<![\w.-])" + re.escape(nom) + r"(?![\w-])", texte, re.I) is not None


def _liens(c: Constat, ressources: list[_Ressource]) -> list[int]:
    """Ressources dont le constat parle, à partir de faits vérifiables (fichier ou ligne qui la cite)."""
    loc = f"{c.fichier}:{c.ligne}"
    texte = f"{c.titre} {c.probleme} {c.extrait}"
    sujet = f"{c.titre} {c.probleme}"
    poids = c.axe == "green-it" and bool(_SUJET_POIDS.search(sujet)) and not _SUJET_ARTEFACT.search(sujet)
    out = []
    for i, r in enumerate(ressources):
        if r.asset:
            if poids and (c.fichier in r.fichiers or loc in r.lignes):
                out.append(i)
        elif loc in r.preferees or (loc in r.lignes and _mentionne(texte, r.nom)):
            out.append(i)
    if poids and not any(ressources[i].asset for i in out):
        # Constat placé ailleurs (ex. la feuille de style) mais qui nomme une seule image : même défaut.
        nommees = [i for i, r in enumerate(ressources) if r.asset and _mentionne(texte, r.nom)]
        if len(nommees) == 1:
            out += nommees
    return out


def fusionner_doublons(constats: list[Constat], fichiers: list[Fichier], deps: list[dict],
                       fusionner: bool = True) -> tuple[list[Constat], list[dict]]:
    """Fusionne les constats d'un même défaut vus depuis plusieurs fichiers.

    Deux constats du même axe sont le même défaut s'ils portent sur la même ressource : une image
    (le fichier lui-même, ou une ligne qui le cite) ou une dépendance (sa ligne dans le manifeste,
    ou une ligne qui l'importe). Seuls les groupes qui couvrent plusieurs fichiers sont fusionnés :
    les doublons d'un même fichier sont laissés au vérificateur, qui voit le code. Le constat gardé
    est placé sur la ligne de code qui cite l'image (ou sur la déclaration de la dépendance) et
    reçoit les autres emplacements dans `emplacements_lies`. Renvoie (constats, fusions).

    Avec `fusionner=False`, rien n'est fusionné : chaque constat sur le poids d'une image reçoit
    seulement le chemin de l'image dans `emplacements_lies` (avant la vérification, pour que le
    vérificateur dispose du poids et des dimensions mesurés).
    """
    ressources = _ressources(fichiers, deps)
    if not ressources:
        return constats, []
    lus = {f.chemin for f in fichiers if f.texte and f.lu_par_agents}
    parent = list(range(len(constats)))

    def racine(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    liens = [_liens(c, ressources) for c in constats]
    premier: dict[tuple[int, str], int] = {}
    for i, (c, rs) in enumerate(zip(constats, liens)):
        for r in rs:
            j = premier.setdefault((r, c.axe), i)
            parent[racine(i)] = racine(j)
    groupes: dict[int, list[int]] = {}
    for i in range(len(constats)):
        groupes.setdefault(racine(i), []).append(i)

    ordre = {s: k for k, s in enumerate(SEVERITES)}
    sortie, fusions = [], []
    for membres in groupes.values():
        rs = [ressources[r] for i in membres for r in liens[i]]
        fichiers_asset = sorted({f for r in rs if r.asset for f in r.fichiers})
        if not fusionner or len(membres) == 1 or len({constats[i].fichier for i in membres}) == 1:
            for i in membres:  # pas de fusion ; un constat de poids sur une ligne qui cite une image nomme l'image
                c = constats[i]
                if c.fichier not in fichiers_asset:
                    c.emplacements_lies = sorted(set(c.emplacements_lies) | set(fichiers_asset))
                else:  # constat posé sur l'asset lui-même : il nomme aussi les lignes qui le chargent
                    cites = sorted({l for r in rs if r.asset and c.fichier in r.fichiers for l in r.lignes})[:4]
                    c.emplacements_lies = sorted(set(c.emplacements_lies) | set(cites), key=lambda e: (":" in e, e))
                sortie.append(c)
            continue
        preferees = {l for r in rs for l in r.preferees}
        cles = lambda i: (  # noqa: E731 — ligne qui cite l'image / déclare le paquet > l'asset lui-même > le reste
            0 if f"{constats[i].fichier}:{constats[i].ligne}" in preferees and constats[i].fichier in lus
            else 1 if constats[i].fichier in fichiers_asset else 2,
            ordre[constats[i].severite], 0 if constats[i].source.startswith("detection") else 1,
            constats[i].fichier, constats[i].ligne)
        membres.sort(key=cles)
        garde = replace(constats[membres[0]])
        garde.severite = min((constats[i].severite for i in membres), key=ordre.get)
        factuels = set(fichiers_asset)  # emplacements vérifiables : l'asset, les lignes qui le citent / l'importent
        for i in membres[1:]:
            c, loc = constats[i], f"{constats[i].fichier}:{constats[i].ligne}"
            if c.fichier in fichiers_asset:
                continue
            if any(loc in r.lignes for r in rs):
                factuels.add(loc)
        factuels.discard(garde.fichier)
        factuels.discard(f"{garde.fichier}:{garde.ligne}")
        garde.emplacements_lies = sorted(factuels, key=lambda e: (":" in e, e))
        garde.source = f"{garde.source} + fusion"
        sortie.append(garde)
        fusions.append({
            "garde": f"{garde.fichier}:{garde.ligne}", "axe": garde.axe, "titre": garde.titre,
            "ressources": sorted({r.nom for r in rs}),
            "fusionnes": [{"fichier": constats[i].fichier, "ligne": constats[i].ligne, "source": constats[i].source,
                           "severite": constats[i].severite, "titre": constats[i].titre} for i in membres[1:]],
        })
    return sortie, fusions


class Auditeur:
    def __init__(self, racine: Path, nom: str, client: ClientClaude, config: Config, journal=print):
        self.racine, self.nom, self.client, self.cfg, self.log = racine, nom, client, config, journal
        self.faits_secrets: list[str] = []
        self.fichiers_code: list[str] = []
        self.rejetes: list[tuple[Constat, dict]] = []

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
            *(self._faits_dependances(f.chemin) if axe == "securite" else []),
            *(self._requetes_sql(f.chemin) if axe == "green-it" and _CREATE_TABLE.search(texte) else []),
            "",
            "Commence par `revue` : un élément par point de la checklist de l'axe, avec en quelques mots ce que tu "
            "as vérifié et les lignes concernées (ou « sans objet »). Chaque défaut réel trouvé pendant la revue "
            "devient un constat.",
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

    def _requetes_sql(self, schema: str) -> list[str]:
        """Requêtes du dépôt qui filtrent, trient ou joignent : un index se justifie par elles (fait déterministe)."""
        trouvees = []
        for g in self.fichiers_code:
            if g == schema:
                continue
            for n, l in enumerate(lire_texte(self.racine / g).splitlines(), 1):
                if _REQUETE.search(l):
                    trouvees.append(f"- `{g}:{n}` : {l.strip()[:160]}")
        if not trouvees:
            return []
        return ["", "Requêtes SQL du dépôt qui filtrent, trient ou joignent (faits). Une colonne "
                    "filtrée, triée ou jointe ici sans index déclaré dans le schéma est un constat ; une clé "
                    "primaire ou une colonne UNIQUE est déjà indexée :", *trouvees[:30]]

    def _faits_dependances(self, manifeste: str | None = None) -> list[str]:
        """Faits npm audit sur les dépendances directes (de tout le dépôt, ou d'un manifeste)."""
        d = self.dependances
        if manifeste and not any(x["manifeste"] == manifeste for x in self.deps):
            return []
        if not d or d.get("statut") == "sans manifeste npm":
            return []
        if d.get("statut") != "ok":
            return ["", f"Base de vulnérabilités : {vuln.resume(d)}"]
        lignes = vuln.faits(d, manifeste)
        entete = (f"Vulnérabilités connues et paquets dépréciés des dépendances directes, d'après {d['outil']} "
                  f"(faits vérifiés ; les autres dépendances directes n'ont aucun avis de sécurité connu) :")
        return ["", entete, *(lignes or ["- aucune dépendance directe vulnérable ni dépréciée"])]

    def _structure(self, res: Resultat) -> list[Constat]:
        deps = self.deps
        confs = [f for f in res.fichiers if f.chemin.rsplit("/", 1)[-1] in {".gitignore", ".dockerignore"}]
        message = "\n".join([
            f"Dépôt : {self.nom}", f"Contexte : {self.carte_resume or 'non disponible'}", "",
            "Inventaire :", resume_inventaire(res.fichiers), "",
            "Dépendances déclarées (manifeste:ligne, nom, version, usages trouvés dans le code) :",
            *[f"- {d['manifeste']}:{d['ligne']} {d['nom']}@{d['version']} ({d['section']}) — {d['nb_usages']} usage(s) {', '.join(d['usages'])}" for d in deps],
            *self._faits_dependances(),
            *(["", "Secrets du code source retrouvés dans des fichiers générés ou publiés (faits vérifiés par le code) :",
                *[f"- {x}" for x in self.faits_secrets]] if self.faits_secrets else []),
            "", *[f"Contenu de `{f.chemin}` :\n{numeroter(lire_texte(self.racine / f.chemin))}" for f in confs],
        ])
        sortie = self.client.appeler(etape="structure", modele=self.cfg.modele_detection,
                                     systeme=_prompt("commun", "structure"), message=message, schema=SCHEMA_STRUCTURE)
        chemins = {f.chemin: f for f in res.fichiers}
        out = []
        for c in sortie.get("constats", []):
            fichier = _relatif(c["fichier"])
            k = Constat(fichier=fichier, source="structure", **{x: c[x] for x in _CONSTAT["required"] + ["axe"] if x != "fichier"})
            f = chemins.get(fichier)
            if f and f.texte and f.lu_par_agents:
                _ancrer(k, lire_texte(self.racine / fichier).splitlines())
            elif f and f.texte and 1 <= k.ligne <= max(f.lignes, 1):
                k.ancrage = "fait déterministe"  # fichier texte non lu (bundle…) : ligne donnée par les faits
            elif f:
                k.ligne, k.ancrage = 1, "fichier binaire"
            else:
                k.ancrage = "fichier introuvable"
            out.append(k)
        return out

    # -- étape 5 ----------------------------------------------------------------------------
    def _verifier(self, fichier: str, constats: list[Constat], res: Resultat) -> list[Constat]:
        """Vérifie les constats d'un fichier lu par les agents, ou (fichier == NON_LUS) ceux de
        tous les fichiers non lus ligne à ligne (images, polices, dist/…) en un seul appel : le
        vérificateur juge alors sur les faits de l'inventaire et calibre ces constats entre eux."""
        f = next((x for x in res.fichiers if x.chemin == fichier), None)
        if fichier == NON_LUS:
            chemins = {c.fichier for c in constats}
            contexte = "(fichiers non lus ligne à ligne : faits de l'inventaire)\n" + \
                resume_inventaire([x for x in res.fichiers if x.chemin in chemins])
            if self.faits_secrets:
                contexte += "\n\nSecrets retrouvés dans des fichiers générés (faits vérifiés par le code) :\n" + \
                    "\n".join(f"- {x}" for x in self.faits_secrets)
            fichier = "plusieurs fichiers non textuels ou non lus ligne à ligne (voir chaque constat)"
        elif f and f.texte and f.lu_par_agents:
            contexte = numeroter(lire_texte(self.racine / fichier))
            if any(d["manifeste"] == fichier for d in self.deps):
                contexte = "\n".join(self._faits_dependances(fichier)) + "\n\n" + contexte
        else:
            contexte = "(fichier non textuel : faits de l'inventaire)\n" + resume_inventaire([x for x in res.fichiers if x.chemin == fichier])
        propositions = "\n".join(
            f"- id {i} |" + (f" fichier `{c.fichier}` |" if f is None else "")
            + f" axe {c.axe} | ligne {c.ligne} | {c.severite} | {c.titre} — {c.probleme} | extrait : `{c.extrait}`"
            + (f" | même défaut vu aussi depuis : {', '.join(c.emplacements_lies)}" if c.emplacements_lies else "")
            for i, c in enumerate(constats))
        # Faits mesurés sur les fichiers liés (poids et dimensions d'une image citée par ce fichier…),
        # que le contenu du fichier seul ne montre pas.
        lies = {e for c in constats for e in c.emplacements_lies if ":" not in e} - {fichier}
        faits = [x for x in res.fichiers if x.chemin in lies]
        if faits:
            contexte = f"Faits de l'inventaire sur les fichiers liés :\n{resume_inventaire(faits)}\n\n{contexte}"
        # Pistes transverses du cartographe sur ce fichier : ce que le fichier seul ne montre pas
        # (route jamais déclarée, valeur jamais lue par la vue…), pour ne pas rejeter un vrai défaut transverse.
        pistes = [p for p in self.carte_pistes if f is not None and fichier in p.get("fichiers", [])]
        if pistes:
            contexte = "Pistes du cartographe (exploration de tout le dépôt) :\n" + \
                "\n".join(f"- [{p['axe']}] {ind.masquer(p['description'])}" for p in pistes) + "\n\n" + contexte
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
            elif isinstance(d.get("doublon_de"), int) and 0 <= d["doublon_de"] < len(constats) \
                    and abs(constats[d["doublon_de"]].ligne - c.ligne) > 2:
                # « doublon » d'un constat posé sur une autre ligne : c'est une autre occurrence du même
                # type de défaut (deux onglets, deux champs…), pas le même défaut. On la garde.
                c.verification = f"occurrence distincte gardée (proposée comme doublon : {d['raison']})"
                gardes.append(c)
            else:
                res.ecartes.append({"fichier": c.fichier, "ligne": c.ligne, "axe": c.axe, "titre": c.titre,
                                    "raison": d["raison"], "doublon_de": d.get("doublon_de")})
                self.rejetes.append((c, d))
        return gardes

    _REJET_FORT = re.compile(r"(?i)piège|paramétr|échapp|n'existe pas|introuvable|inexact|faux|erron|correct|hors sujet|doublon")

    def _aucun_axe_vide(self, res: Resultat) -> None:
        """Filet de sécurité : un axe qui n'a plus aucun constat après la vérification récupère jusqu'à
        3 candidats écartés pour faible impact (jamais ceux écartés comme piège, erreur ou doublon),
        en sévérité mineure, avec la raison de l'écart dans le champ `verification`."""
        for axe in AXES:
            if any(c.axe == axe for c in res.constats):
                continue
            repris = [(c, d) for c, d in self.rejetes if c.axe == axe and d.get("doublon_de") is None
                      and not self._REJET_FORT.search(d.get("raison", ""))][:3]
            if not repris:
                res.erreurs.append(f"axe {axe} : aucun constat retenu")
                continue
            for c, d in repris:
                c.severite = "mineure"
                c.verification = f"impact faible selon le vérificateur : {d['raison']}"
                res.constats.append(c)
                res.ecartes = [e for e in res.ecartes if not (e["fichier"] == c.fichier and e["ligne"] == c.ligne
                                                             and e["axe"] == axe and e["titre"] == c.titre)]
            self.log(f"      axe {axe} vide après vérification : {len(repris)} constat(s) de faible impact repris en mineure")

    # -- enchaînement -----------------------------------------------------------------------
    def executer(self) -> Resultat:
        t0 = time.time()
        res = Resultat(depot=self.nom, fichiers=inventorier(self.racine))
        lus = [f for f in res.fichiers if f.lu_par_agents]
        self.fichiers_code = [f.chemin for f in lus if f.nature not in ("test", "doc")]
        self.deps = dependances_package_json(self.racine, res.fichiers)
        self.log(f"[1/5] inventaire : {len(res.fichiers)} fichiers, {len(lus)} lus par les agents")
        # npm audit (déterministe, quelques secondes) tourne pendant que le cartographe explore.
        fond = ThreadPoolExecutor(1)
        futur_npm = fond.submit(vuln.auditer_dependances, self.racine, self.deps, self.client.cache) \
            if self.cfg.npm_audit and self.deps else None

        if self.cfg.cartographe:
            self.log("[2/5] cartographe : exploration du dépôt…")
            self.cartographier(res)
        try:
            self.dependances = futur_npm.result() if futur_npm else {
                "outil": "npm audit", "statut": "désactivé" if self.deps else "sans manifeste npm", "paquets": []}
        except Exception as e:  # npm audit ne doit jamais faire échouer l'audit
            self.dependances = {"outil": "npm audit", "statut": "indisponible", "detail": str(e)[:300], "paquets": []}
        fond.shutdown()
        res.dependances = self.dependances
        if futur_npm:
            self.log(f"      {vuln.resume(self.dependances)}")
        self.carte_resume = ind.masquer(res.carte.get("resume", ""))
        self.carte_pistes = res.carte.get("pistes", [])
        self.roles = {_relatif(r["chemin"]): r["role"] for r in res.carte.get("roles", [])}
        # Secrets du code source recopiés dans un fichier généré (bundle, source map) : fait déterministe,
        # car les agents ne lisent pas ces fichiers ligne à ligne. Les valeurs ne quittent jamais Python.
        textes = lambda fs: {f.chemin: lire_texte(self.racine / f.chemin) for f in fs}
        self.faits_secrets = ind.secrets_recopies(
            textes(lus), textes([f for f in res.fichiers if f.texte and not f.lu_par_agents and f.nature != "lockfile"]))
        if self.faits_secrets:
            self.log(f"      {len(self.faits_secrets)} secret(s) du code retrouvé(s) dans des fichiers générés")

        # Un fichier « mort » (jamais chargé) n'a pas de défaut d'exécution, mais il reste versionné :
        # il passe seulement à l'axe sécurité (secrets, données sensibles commités). Le fait qu'il soit
        # mort est signalé par la tâche structure (green IT).
        def axes_de(f: Fichier) -> tuple[str, ...]:
            role = self.roles.get(f.chemin)
            defaut = "front" if f.nature == "script" and not re.search(r"(server|routes?|api|db|middleware|jobs?|src/utils)", f.chemin) else "back"
            axes = axes_pour(f, defaut if role in (None, "mort") else role)
            return tuple(a for a in axes if a == "securite") if role == "mort" else axes

        taches = [(f, axe, d, fn) for f in lus for axe in axes_de(f) for d, fn in tranches(f.lignes)]
        self.log(f"[3/5] détection : {len(taches)} tâches (fichier × axe) + structure, {self.cfg.paralleles} en parallèle")
        bruts: list[Constat] = []
        with ThreadPoolExecutor(self.cfg.paralleles) as pool:
            futurs = [pool.submit(self._detecter, *t) for t in taches] + [pool.submit(self._structure, res)]
            for fu in futurs:
                try:
                    bruts.extend(fu.result())
                except ErreurLLM as e:
                    res.erreurs.append(str(e))
        self.log(f"      {len(bruts)} constats candidats")
        # Chaque constat est vérifié dans son propre fichier ; la fusion des doublons inter-fichiers vient
        # après, sur les constats gardés : un constat écarté ne peut pas emporter avec lui un vrai défaut.
        bruts, _ = fusionner_doublons(bruts, res.fichiers, self.deps, fusionner=False)

        if self.cfg.verification and bruts:
            par_fichier: dict[str, list[Constat]] = {}
            lisibles = {f.chemin for f in res.fichiers if f.texte and f.lu_par_agents}
            for c in bruts:  # 1 appel par fichier lu ; 1 seul appel pour tous les fichiers non lus (images, dist/…)
                par_fichier.setdefault(c.fichier if c.fichier in lisibles else NON_LUS, []).append(c)
            self.log(f"[4/5] vérification : {len(par_fichier)} appels (1 par fichier lu, 1 pour les fichiers non lus)")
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
        self._aucun_axe_vide(res)
        nb = len(res.constats)
        res.constats, res.fusions = fusionner_doublons(res.constats, res.fichiers, self.deps)
        if nb != len(res.constats):
            self.log(f"      doublons inter-fichiers fusionnés : {nb - len(res.constats)}")

        # Un nom de fichier cité sans son dossier (« initialiser.js:7 ») est complété par son chemin
        # depuis la racine quand il est unique dans l'inventaire : la citation reste exploitable.
        par_nom: dict[str, list[str]] = {}
        for x in res.fichiers:
            par_nom.setdefault(x.chemin.rsplit("/", 1)[-1], []).append(x.chemin)

        def completer(texte: str) -> str:
            return re.sub(r"(?<![\w/.-])([\w.-]+\.[A-Za-z]{1,5}):(\d+)",
                          lambda m: f"{par_nom[m.group(1)][0]}:{m.group(2)}" if len(par_nom.get(m.group(1), [])) == 1 else m.group(0),
                          texte or "")
        for c in res.constats:
            c.probleme, c.correction = completer(c.probleme), completer(c.correction)

        for c in res.constats:  # jamais de secret en clair dans nos rapports
            for champ in ("extrait", "titre", "probleme", "correction", "verification"):
                setattr(c, champ, ind.masquer(getattr(c, champ)))
        ordre = {s: i for i, s in enumerate(SEVERITES)}
        res.constats.sort(key=lambda c: (AXES.index(c.axe), ordre[c.severite], c.fichier, c.ligne))
        res.duree_s = round(time.time() - t0, 1)
        self.log(f"[5/5] {len(res.constats)} constats retenus, {len(res.ecartes)} écartés, en {res.duree_s} s")
        return res
