"""Étape 1 : inventaire déterministe du dépôt (sans LLM).

Parcourt l'arborescence, classe chaque fichier (balisage, style, script,
configuration, généré, binaire…), mesure poids et lignes, lit les dimensions
des images et repère où chaque asset est référencé. Ce tri décide ce que les
agents liront ligne à ligne et ce qui ne leur sera résumé que par des faits.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field, asdict
from pathlib import Path

DOSSIERS_IGNORES = {".git", "node_modules", ".venv", "venv", "__pycache__", ".idea", ".vscode"}
DOSSIERS_GENERES = {"dist", "build", "out", "coverage", ".next", ".nuxt", ".output", "target"}
LOCKFILES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "composer.lock",
    "Gemfile.lock", "poetry.lock", "Cargo.lock", "npm-shrinkwrap.json",
}
EXT_IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".bmp", ".ico", ".tif", ".tiff"}
EXT_POLICES = {".woff", ".woff2", ".ttf", ".otf", ".eot"}
EXT_MEDIAS = {".mp4", ".webm", ".mp3", ".wav", ".ogg", ".mov", ".pdf", ".zip", ".gz"}
EXT_BALISAGE = {".html", ".htm", ".ejs", ".hbs", ".handlebars", ".vue", ".svelte", ".jsx", ".tsx",
                ".php", ".twig", ".njk", ".pug", ".erb", ".astro"}
EXT_STYLE = {".css", ".scss", ".sass", ".less"}
EXT_SCRIPT = {".js", ".mjs", ".cjs", ".ts", ".py", ".rb", ".go", ".java", ".cs", ".sh"}
EXT_CONFIG = {".conf", ".yml", ".yaml", ".toml", ".ini", ".xml", ".properties"}
NOMS_CONFIG = {"dockerfile", "package.json", ".gitignore", ".dockerignore", ".htaccess", "nginx.conf",
               "docker-compose.yml", "docker-compose.yaml", "procfile", "makefile", "tsconfig.json",
               "vercel.json", "netlify.toml", "firebase.json", "web.config"}
EXT_DONNEES = {".json", ".csv", ".sql", ".db", ".sqlite"}
EXT_DOC = {".md", ".txt", ".rst"}

# Au-delà, un fichier texte est découpé en tranches pour tenir le contexte.
LIGNES_PAR_TRANCHE = 250
CHEVAUCHEMENT = 15


@dataclass
class Fichier:
    chemin: str                 # relatif à la racine du dépôt, séparateur « / »
    octets: int
    nature: str                 # balisage | style | script | config | env | donnees | doc | test
                                # | image | svg | police | media | genere | lockfile | binaire
    texte: bool
    lignes: int = 0
    dimensions: tuple[int, int] | None = None
    references: list[str] = field(default_factory=list)  # « fichier:ligne » où l'asset est cité
    raison_exclusion: str = ""  # pourquoi les agents ne le lisent pas ligne à ligne

    @property
    def lu_par_agents(self) -> bool:
        return not self.raison_exclusion


def _est_texte(chemin: Path) -> bool:
    try:
        debut = chemin.read_bytes()[:8192]
    except OSError:
        return False
    if b"\x00" in debut:
        return False
    try:
        debut.decode("utf-8")
    except UnicodeDecodeError:
        try:
            chemin.read_text(encoding="latin-1")
        except Exception:
            return False
    return True


def lire_texte(chemin: Path) -> str:
    try:
        return chemin.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return chemin.read_text(encoding="latin-1")


def _dimensions_image(chemin: Path) -> tuple[int, int] | None:
    try:
        from PIL import Image  # facultatif
        with Image.open(chemin) as im:
            return im.size
    except Exception:
        return None


def _dimensions_svg(texte: str) -> tuple[int, int] | None:
    m = re.search(r"<svg[^>]*?viewBox=\"[\d.\-]+[ ,]+[\d.\-]+[ ,]+([\d.]+)[ ,]+([\d.]+)\"", texte)
    if m:
        return int(float(m.group(1))), int(float(m.group(2)))
    return None


def _nature(rel: str, ext: str, nom: str, texte: bool) -> tuple[str, str]:
    """Renvoie (nature, raison_exclusion)."""
    parties = rel.split("/")
    if nom in LOCKFILES:
        return "lockfile", "fichier de verrouillage des dépendances (généré)"
    if any(p in DOSSIERS_GENERES for p in parties[:-1]):
        return "genere", "artefact de build commité (dossier " + next(p for p in parties if p in DOSSIERS_GENERES) + "/)"
    if nom.endswith((".min.js", ".min.css")) or ext == ".map":
        return "genere", "fichier minifié ou source map (généré)"
    if ext in EXT_IMAGES:
        return "image", "binaire (image) : seuls poids et dimensions sont analysés"
    if ext == ".svg":
        return "svg", ""
    if ext in EXT_POLICES:
        return "police", "binaire (police) : seul le poids est analysé"
    if ext in EXT_MEDIAS:
        return "media", "binaire (média) : seul le poids est analysé"
    if not texte:
        return "binaire", "binaire"
    if nom == ".env" or nom.startswith(".env."):
        return "env", ""
    if any(p in {"test", "tests", "__tests__", "spec"} for p in parties[:-1]) or re.search(r"\.(test|spec)\.\w+$", nom):
        return "test", ""
    if nom.lower() in NOMS_CONFIG or nom.lower().startswith("dockerfile") or ext in EXT_CONFIG \
            or re.match(r"^(vite|webpack|rollup|babel|eslint|next|nuxt|tailwind|postcss)\.config\.", nom) \
            or parties[0] == ".github":
        return "config", ""
    if ext in EXT_BALISAGE:
        return "balisage", ""
    if ext in EXT_STYLE:
        return "style", ""
    if ext in EXT_SCRIPT:
        return "script", ""
    if ext in EXT_DONNEES:
        return "donnees", ""
    if ext in EXT_DOC or nom.lower().startswith(("readme", "license", "changelog")):
        return "doc", "documentation"
    return "autre", ""


def inventorier(racine: Path) -> list[Fichier]:
    fichiers: list[Fichier] = []
    for chemin in sorted(racine.rglob("*")):
        if not chemin.is_file() or chemin.is_symlink():
            continue
        rel = chemin.relative_to(racine).as_posix()
        if any(p in DOSSIERS_IGNORES for p in rel.split("/")):
            continue
        if chemin.name in {".gitattributes", ".gitkeep"}:
            continue
        ext = chemin.suffix.lower()
        texte = _est_texte(chemin) and ext not in EXT_IMAGES | EXT_POLICES | EXT_MEDIAS
        nature, exclusion = _nature(rel, ext, chemin.name, texte)
        f = Fichier(chemin=rel, octets=chemin.stat().st_size, nature=nature, texte=texte,
                    raison_exclusion=exclusion)
        if texte:
            contenu = lire_texte(chemin)
            f.lignes = contenu.count("\n") + (0 if contenu.endswith("\n") or not contenu else 1)
            if nature == "svg":
                f.dimensions = _dimensions_svg(contenu)
                if f.octets > 30_000:
                    f.raison_exclusion = "SVG volumineux : seuls poids et dimensions sont analysés"
            elif nature == "donnees" and f.octets > 20_000:
                f.raison_exclusion = "fichier de données volumineux"
            elif f.lignes > 4000 or f.octets > 300_000:
                f.raison_exclusion = "fichier texte trop volumineux (probablement généré)"
        elif nature == "image":
            f.dimensions = _dimensions_image(chemin)
        fichiers.append(f)
    _relier_references(racine, fichiers)
    return fichiers


def _relier_references(racine: Path, fichiers: list[Fichier]) -> None:
    """Pour chaque asset (image, svg, police, média), liste les lignes qui le citent."""
    assets = [f for f in fichiers if f.nature in {"image", "svg", "police", "media"}]
    if not assets:
        return
    sources = [f for f in fichiers if f.texte and f.nature not in {"genere", "lockfile"} and f.octets < 300_000]
    for src in sources:
        lignes = lire_texte(racine / src.chemin).splitlines()
        for a in assets:
            nom = a.chemin.rsplit("/", 1)[-1]
            for i, l in enumerate(lignes, 1):
                if nom in l and len(a.references) < 8:
                    a.references.append(f"{src.chemin}:{i}")
    # Chemin construit dynamiquement (`/img/avatars/<%= t.avatar %>`, `${dossier}/…`) : la ligne qui cite
    # le dossier suivi d'une expression compte comme référence de chaque asset de ce dossier.
    sans_reference = [a for a in assets if not a.references and "/" in a.chemin]
    for src in sources:
        lignes = lire_texte(racine / src.chemin).splitlines()
        for a in sans_reference:
            dossier = a.chemin.rsplit("/", 1)[0].split("/", 1)[-1] + "/"  # sans le dossier racine (public/, static/)
            for i, l in enumerate(lignes, 1):
                j = l.find(dossier)
                if j >= 0 and re.match(r"\s*(<%|\$\{|\{\{|[\"'`]\s*\+)", l[j + len(dossier):]) and len(a.references) < 8:
                    a.references.append(f"{src.chemin}:{i}")


def tranches(nb_lignes: int) -> list[tuple[int, int]]:
    """Découpe [1, nb_lignes] en tranches qui se chevauchent légèrement."""
    if nb_lignes <= LIGNES_PAR_TRANCHE + CHEVAUCHEMENT:
        return [(1, max(nb_lignes, 1))]
    res, debut = [], 1
    while debut <= nb_lignes:
        fin = min(debut + LIGNES_PAR_TRANCHE - 1, nb_lignes)
        res.append((debut, fin))
        if fin == nb_lignes:
            break
        debut = fin - CHEVAUCHEMENT + 1
    return res


def numeroter(texte: str, debut: int = 1, fin: int | None = None) -> str:
    lignes = texte.splitlines()
    fin = fin or len(lignes)
    largeur = len(str(fin))
    return "\n".join(f"{i:>{largeur}} | {lignes[i - 1]}" for i in range(debut, fin + 1) if i - 1 < len(lignes))


def taille_lisible(octets: int) -> str:
    for unite in ("o", "Ko", "Mo", "Go"):
        if octets < 1024 or unite == "Go":
            return f"{octets:.0f} {unite}" if unite == "o" else f"{octets:.1f} {unite}"
        octets /= 1024
    return f"{octets} o"


def dependances_package_json(racine: Path, fichiers: list[Fichier]) -> list[dict]:
    """Dépendances déclarées (avec leur ligne) et nombre d'utilisations dans le code source."""
    res = []
    sources = [f for f in fichiers if f.nature in {"script", "balisage", "test"} and f.lu_par_agents]
    textes = {f.chemin: lire_texte(racine / f.chemin) for f in sources}
    for pj in (f for f in fichiers if f.chemin.endswith("package.json")):
        brut = lire_texte(racine / pj.chemin)
        try:
            data = json.loads(brut)
        except json.JSONDecodeError:
            continue
        lignes = brut.splitlines()
        for section in ("dependencies", "devDependencies"):
            debut = next((i for i, l in enumerate(lignes, 1) if re.search(rf'"{section}"\s*:', l)), 1)
            for nom, version in (data.get(section) or {}).items():
                # La clé « "nom": » dans sa section (et non la première mention, ex. "dev": "vite").
                cle = re.compile('"' + re.escape(nom) + r'"\s*:')
                ligne = next((i for i, l in enumerate(lignes, 1) if i > debut and cle.search(l)), 0) \
                    or next((i for i, l in enumerate(lignes, 1) if cle.search(l)), 0)
                motif = re.compile(r"""(?:require\(\s*|from\s+|import\s+|import\(\s*)['"]""" + re.escape(nom) + r"""(?:/[^'"]*)?['"]""")
                usages = [f"{c}:{i}" for c, t in textes.items() for i, l in enumerate(t.splitlines(), 1) if motif.search(l)]
                res.append({"manifeste": pj.chemin, "section": section, "nom": nom, "version": version,
                            "ligne": ligne, "usages": usages[:6], "nb_usages": len(usages)})
    return res


def resume_inventaire(fichiers: list[Fichier]) -> str:
    """Tableau texte compact de l'inventaire, donné tel quel aux agents."""
    lignes = ["chemin | nature | poids | lignes | dimensions | lu par les agents | cité dans"]
    for f in fichiers:
        dim = f"{f.dimensions[0]}×{f.dimensions[1]}" if f.dimensions else ""
        lu = "oui" if f.lu_par_agents else f"non ({f.raison_exclusion})"
        refs = ", ".join(f.references[:4])
        lignes.append(f"{f.chemin} | {f.nature} | {taille_lisible(f.octets)} | {f.lignes or ''} | {dim} | {lu} | {refs}")
    return "\n".join(lignes)


def en_dict(fichiers: list[Fichier]) -> list[dict]:
    return [asdict(f) | {"lu_par_agents": f.lu_par_agents} for f in fichiers]
