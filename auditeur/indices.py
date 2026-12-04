"""Indices automatiques : détecteurs déterministes par expressions régulières.

Ils ne produisent PAS de constat. Ce sont des pistes, avec leur ligne,
transmises à l'agent qui les confirme ou les écarte en lisant le code (un
indice peut être un piège : `alt=""` décoratif, requête paramétrée…). Ils
aident à ne rien oublier et à ancrer précisément les numéros de ligne.

Ce module masque aussi les secrets dans tout ce qui est écrit dans les
rapports, pour ne pas recommiter dans notre dépôt les secrets trouvés.
"""
from __future__ import annotations

import re
import threading

# --- Détecteurs (axe, nature de fichier concernée, motif, libellé) -----------------------------
_BALISAGE = {"balisage"}
_STYLE = {"style", "balisage"}
_CODE = {"script", "balisage", "test", "config", "env", "donnees"}
_SERVEUR = {"script", "config"}

DETECTEURS: list[tuple[str, set[str], re.Pattern, str]] = [
    # Accessibilité
    ("accessibilite", _BALISAGE, re.compile(r"<html(?![^>]*\blang=)[^>]*>", re.I), "<html> sans attribut lang"),
    ("accessibilite", _BALISAGE, re.compile(r"<img\b(?![^>]*\balt\s*=)[^>]*>", re.I | re.S), "<img> sans attribut alt"),
    ("accessibilite", _BALISAGE, re.compile(r"<img\b[^>]*\balt\s*=\s*[\"']\s*[\"'][^>]*>", re.I | re.S),
     "<img> avec alt vide : correct seulement si l'image est décorative"),
    ("accessibilite", _BALISAGE, re.compile(r"<(?:div|span|li|p|td|img)\b[^>]*\bon(?:click|mousedown|mouseup)\s*=", re.I),
     "gestionnaire de clic sur un élément non interactif (clavier ?)"),
    ("accessibilite", _BALISAGE, re.compile(r"<(?:div|span)\b[^>]*\bonClick\s*=\s*\{", re.S), "onClick JSX sur div/span"),
    ("accessibilite", _BALISAGE, re.compile(r"\btabindex\s*=\s*[\"'{]?\s*[1-9]", re.I), "tabindex positif"),
    ("accessibilite", _BALISAGE, re.compile(r"(?:user-scalable\s*=\s*no|maximum-scale\s*=\s*1(?:\.0)?\b)", re.I), "zoom bloqué dans le viewport"),
    ("accessibilite", _BALISAGE, re.compile(r"<a\b[^>]*href\s*=\s*[\"'](?:#|javascript:[^\"']*)[\"']", re.I), "lien sans destination réelle"),
    ("accessibilite", _BALISAGE, re.compile(r"<(?:input|select|textarea)\b[^>]*>", re.I | re.S), "champ de formulaire : a-t-il un label associé ?"),
    ("accessibilite", _BALISAGE, re.compile(r"<h[1-6]\b", re.I), "titre (vérifier la hiérarchie)"),
    ("accessibilite", _BALISAGE, re.compile(r"\b(?:autoplay|<marquee|<blink)\b", re.I), "animation/lecture automatique"),
    ("accessibilite", _BALISAGE, re.compile(r"<(?:iframe)(?![^>]*\btitle=)[^>]*>", re.I), "<iframe> sans title"),
    ("accessibilite", _STYLE, re.compile(r"outline\s*:\s*(?:none|0)\b", re.I), "outline supprimé (focus invisible ?)"),
    ("accessibilite", _STYLE, re.compile(r"(?<![\w-])(?:color|background(?:-color)?)\s*:\s*#[0-9a-f]{3,6}\b", re.I), "couleur (vérifier le contraste)"),
    ("accessibilite", _STYLE, re.compile(r"font-size\s*:\s*(?:[0-9]|1[01])px", re.I), "taille de police très petite en px"),
    # Sécurité
    ("securite", _CODE, re.compile(r"AIza[0-9A-Za-z_\-]{30,}"), "ressemble à une clé d'API Google"),
    ("securite", _CODE, re.compile(r"\b(?:sk|pk|rk)_(?:live|test)_[0-9A-Za-z]{10,}"), "ressemble à une clé Stripe"),
    ("securite", _CODE, re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "ressemble à une clé AWS"),
    ("securite", _CODE, re.compile(r"\bgh[pousr]_[0-9A-Za-z]{20,}"), "ressemble à un jeton GitHub"),
    ("securite", _CODE, re.compile(r"\bxox[abpr]-[0-9A-Za-z-]{10,}"), "ressemble à un jeton Slack"),
    ("securite", _CODE, re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "clé privée"),
    ("securite", _CODE, re.compile(r"(?i)(?:secret|passw(?:or)?d|pwd|api[_-]?key|token|private[_-]?key|access[_-]?key|jwt)\w*[\"']?\s*[:=]\s*[\"'`][^\"'`\s]{4,}[\"'`]"),
     "valeur sensible écrite en dur"),
    ("securite", _CODE, re.compile(r"(?i)^\s*\w*(?:SECRET|PASSWORD|PASS|KEY|TOKEN|DSN|DATABASE_URL)\w*\s*=\s*\S+"), "variable sensible (fichier d'environnement)"),
    ("securite", _CODE, re.compile(r"\b(?:mongodb(?:\+srv)?|postgres(?:ql)?|mysql|redis|amqp)://[^\s\"']*:[^\s\"'@]*@"), "URL de connexion avec identifiants"),
    ("securite", _CODE, re.compile(r"\.(?:innerHTML|outerHTML)\s*\+?=|document\.write\s*\(|insertAdjacentHTML\s*\(|dangerouslySetInnerHTML|v-html\s*=|\.html\(\s*[^)\s]"),
     "insertion HTML brute (XSS si la donnée est contrôlable)"),
    ("securite", _CODE, re.compile(r"<%-(?!\s*include)"), "EJS : sortie non échappée <%-"),
    ("securite", _CODE, re.compile(r"\{\{\{|\|\s*safe\b"), "gabarit : sortie non échappée"),
    ("securite", _CODE, re.compile(r"\beval\s*\(|new\s+Function\s*\(|set(?:Timeout|Interval)\s*\(\s*[\"'`]"), "évaluation de code dynamique"),
    ("securite", _CODE, re.compile(r"\b(?:child_process|execSync|exec|spawn|execFile)\s*\("), "exécution de commande système"),
    ("securite", _CODE, re.compile(r"(?i)[\"'`]\s*(?:select|insert|update|delete|drop)\b[^\"'`]*[\"'`]\s*\+|`\s*(?:select|insert|update|delete)\b[^`]*\$\{"),
     "requête SQL construite par concaténation/interpolation"),
    ("securite", _CODE, re.compile(r"(?i)\b(?:createHash|hashlib\.)\s*\(?\s*[\"']?(?:md5|sha1)\b"), "hachage faible (md5/sha1)"),
    ("securite", _CODE, re.compile(r"Math\.random\s*\("), "Math.random (non cryptographique)"),
    ("securite", _CODE, re.compile(r"(?i)(?:origin\s*:\s*[\"']\*[\"']|Access-Control-Allow-Origin[\"']?\s*[,:]\s*[\"']\*|\bcors\(\s*\))"), "CORS ouvert à toutes les origines"),
    ("securite", _CODE, re.compile(r"(?i)credentials\s*:\s*true"), "CORS avec credentials"),
    ("securite", _CODE, re.compile(r"(?i)(?:httpOnly|secure)\s*:\s*false|sameSite\s*:\s*[\"']none"), "cookie mal protégé"),
    ("securite", _CODE, re.compile(r"jwt\.(?:sign|verify)\s*\("), "JWT (algorithme, expiration, secret ?)"),
    ("securite", _CODE, re.compile(r"jwt\.decode\s*\("), "jwt.decode : signature non vérifiée ?"),
    ("securite", _CODE, re.compile(r"\bunserialize\s*\(|node-serialize|pickle\.loads|yaml\.load\((?![^)]*SafeLoader)"), "désérialisation potentiellement non sûre"),
    ("securite", _CODE, re.compile(r"Object\.assign\([^)]*req\.body|\.\.\.\s*req\.body|\.update\(\s*req\.body"), "mass assignment depuis req.body"),
    ("securite", _CODE, re.compile(r"localStorage\.(?:setItem|getItem)\s*\(\s*[\"'](?:admin|auth|benevole|connecte|role|token|jeton|logged)", re.I), "droit d'accès stocké côté client"),
    ("securite", _CODE, re.compile(r"serve-?[iI]ndex|express\.static\(\s*[\"']\.[\"']|express\.static\(\s*__dirname\s*\)"), "service de fichiers / listing de répertoire"),
    ("securite", _CODE, re.compile(r"limit\s*:\s*[\"']\d{2,}mb[\"']", re.I), "limite de taille de requête élevée"),
    ("securite", _CODE, re.compile(r"(?i)\bstack\b|err(?:or)?\.message"), "détail d'erreur potentiellement renvoyé au client"),
    ("securite", _CODE, re.compile(r"(?:req|request)\.(?:params|query|body|cookies)\b"), "entrée utilisateur (validée ?)"),
    ("securite", _CODE, re.compile(r"(?i)\b(?:readFile|createReadStream|sendFile|res\.download|unlink|writeFile)\w*\s*\("), "accès fichier (chemin contrôlable ?)"),
    ("securite", _CODE, re.compile(r"(?i)rejectUnauthorized\s*:\s*false|NODE_TLS_REJECT_UNAUTHORIZED"), "vérification TLS désactivée"),
    ("securite", _CODE, re.compile(r"\bhttp://(?!localhost|127\.0\.0\.1|0\.0\.0\.0|www\.w3\.org)"), "URL en http (non chiffré)"),
    ("securite", _SERVEUR, re.compile(r"(?i)autoindex\s+on|server_tokens\s+on|add_header\s+Access-Control-Allow-Origin\s+\"?\*"), "nginx trop permissif"),
    ("securite", _SERVEUR, re.compile(r"(?i)^\s*USER\s+root|^\s*FROM\s+\S+:latest|--privileged|chmod\s+(?:-R\s+)?777"), "conteneur / droits trop larges"),
    ("securite", _SERVEUR, re.compile(r"(?i)(?:listen|host)\s*\(?\s*[\"']?0\.0\.0\.0"), "écoute sur toutes les interfaces"),
    ("securite", _SERVEUR, re.compile(r"(?i)\bdebug\s*[:=]\s*true|NODE_ENV\s*[:=]\s*[\"']?development"), "mode debug / développement"),
    # Green IT
    ("green-it", _CODE | _STYLE, re.compile(r"fonts\.(?:googleapis|gstatic)\.com|use\.typekit|@font-face|@import\s+url"), "police web externe ou chargée"),
    ("green-it", _CODE | _STYLE, re.compile(r"<script\b[^>]*\bsrc\s*=\s*[\"']https?://", re.I), "script tiers externe"),
    ("green-it", _CODE | _STYLE, re.compile(r"<link\b[^>]*\bhref\s*=\s*[\"']https?://", re.I), "ressource tierce externe"),
    ("green-it", _CODE, re.compile(r"set(?:Interval|Timeout)\s*\([^;]*?,\s*\d{1,4}\s*\)"), "minuterie à intervalle court"),
    ("green-it", _CODE, re.compile(r"\bsetInterval\s*\("), "polling périodique"),
    ("green-it", _CODE, re.compile(r"(?i)select\s+\*"), "SELECT * (colonnes inutiles ?)"),
    ("green-it", _CODE, re.compile(r"\bfor\s*\(|\.forEach\s*\(|\.map\s*\(|\bwhile\s*\("), "boucle (requête ou traitement coûteux dedans ?)"),
    ("green-it", _CODE, re.compile(r"\bfetch\s*\(|axios\.|\$\.(?:ajax|get|post|getJSON)\s*\(|XMLHttpRequest"), "appel réseau (répété ? mis en cache ?)"),
    ("green-it", _CODE, re.compile(r"""(?:require\(|from\s+)['"](?:lodash|moment|jquery|underscore|rxjs|core-js|bootstrap|@fortawesome[^'"]*|chart\.js|three)['"]"""), "dépendance lourde"),
    ("green-it", _CODE, re.compile(r"(?i)<video\b|<audio\b|\.gif\b"), "média lourd"),
    ("green-it", _CODE, re.compile(r"addEventListener\(\s*[\"'](?:scroll|resize|mousemove)[\"']|\bon(?:scroll|resize)\s*="), "écouteur d'événement fréquent (throttle ?)"),
    ("green-it", _CODE, re.compile(r"\b(?:readFileSync|writeFileSync|existsSync)\s*\("), "E/S synchrone (dans une route ou à chaque appel ?)"),
    ("green-it", _CODE, re.compile(r"new\s+Image\s*\(\s*\)"), "préchargement d'image"),
    ("green-it", _CODE, re.compile(r"(?i)loading\s*=\s*[\"']eager|preload\s*=\s*[\"']auto"), "préchargement agressif"),
    ("green-it", _CODE, re.compile(r"(?i)cache-control[^\n]*no-store|maxAge\s*:\s*0\b|etag\s*:\s*false|expires\s+-1|expires\s+off"), "cache HTTP désactivé"),
    ("green-it", _SERVEUR, re.compile(r"(?i)gzip\s+off"), "compression désactivée"),
]

MAX_INDICES_PAR_MOTIF = 12


def _ligne_de(texte: str, position: int) -> int:
    return texte.count("\n", 0, position) + 1


def indices(texte: str, nature: str, axe: str) -> list[str]:
    """Liste « Lnn : libellé — `extrait` » pour un fichier et un axe."""
    enregistrer_secrets(texte)
    res: list[str] = []
    lignes = texte.splitlines()
    for ax, natures, motif, libelle in DETECTEURS:
        if ax != axe or nature not in natures:
            continue
        flags = motif.flags
        if flags & re.M or motif.pattern.startswith("(?i)^"):
            trouves = [(i, l) for i, l in enumerate(lignes, 1) if motif.search(l)]
        else:
            trouves = []
            for m in motif.finditer(texte):
                n = _ligne_de(texte, m.start())
                trouves.append((n, lignes[n - 1] if n - 1 < len(lignes) else ""))
        vus = set()
        for n, l in trouves[:MAX_INDICES_PAR_MOTIF]:
            if n in vus:
                continue
            vus.add(n)
            res.append(f"L{n} : {libelle} — `{masquer(l.strip())[:140]}`")
    if axe == "accessibilite" and nature == "balisage":
        titres = [(n, int(m.group(1))) for n, l in enumerate(lignes, 1) for m in re.finditer(r"<h([1-6])\b", l, re.I)]
        if titres:
            res.append("Séquence des titres : " + ", ".join(f"h{niv} (L{n})" for n, niv in titres))
        labels = set(re.findall(r"<label\b[^>]*\bfor\s*=\s*[\"']([^\"']+)", texte, re.I))
        if labels:
            res.append("Identifiants ciblés par un <label for> : " + ", ".join(sorted(labels)))
    return sorted(set(res), key=lambda s: (int(re.match(r"L(\d+)", s).group(1)) if s.startswith("L") else 10**9, s))


# --- Masquage des secrets ----------------------------------------------------------------------
_SECRETS = [
    re.compile(r"AIza[0-9A-Za-z_\-]{4,}"),
    re.compile(r"\b(?:sk|pk|rk)_(?:live|test)_[0-9A-Za-z]{10,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bgh[pousr]_[0-9A-Za-z]{20,}"),
    re.compile(r"\bxox[abpr]-[0-9A-Za-z-]{10,}"),
    re.compile(r"\beyJ[0-9A-Za-z_\-]{10,}\.[0-9A-Za-z_\-]{10,}\.[0-9A-Za-z_\-]{5,}"),  # JWT
    re.compile(r"(?<=://)[^\s:/\"'@]+:[^\s\"'@]+(?=@)"),  # identifiants dans une URL
]
_AFFECTATION = re.compile(
    r"(?i)((?:secret|passw(?:or)?d|pwd|pass|api[_-]?key|apikey|token|private[_-]?key|access[_-]?key|jwt|key|dsn|auth)\w*[\"']?\s*[:=]\s*[\"'`]?)([^\"'`\s,;)]{6,})")


def _caviarder(valeur: str) -> str:
    return valeur[:4] + "…[masqué]" if len(valeur) > 6 else "[masqué]"


# Valeurs secrètes vues dans le dépôt audité. indices() les enregistre en lisant chaque fichier ;
# masquer() les masque ensuite partout où un agent les recopie, même dans une phrase
# (« un mot de passe de repli codé en dur ("…") ») où rien n'indique un nom de variable.
_SECRETS_VUS: set[str] = set()
_VERROU_SECRETS = threading.Lock()
_LIGNE_SENSIBLE = re.compile(r"(?i)secret|passw|pwd|\bpass\b|api[_-]?key|apikey|token|private[_-]?key|access[_-]?key|"
                             r"\bjwt|credential|\bauth\b|smtp|\bdsn\b|\bkey\b|key\s*[:=]|"
                             r"mot.?de.?passe|motdepasse|\bmdp\b|\bcl[ée]s?\b|jeton")
_LITTERAL = re.compile(r"[\"'`]([^\"'`\s]{8,})[\"'`]")
_FACTICES = re.compile(r"(?i)change.?me|remplacer|replace|example|exemple|your|votre|xxx|placeholder|dummy|\*{3}|<|\$\{")


def _semble_secret(v: str) -> bool:
    """Valeur assez longue et assez « aléatoire » pour être un secret, et pas une valeur factice."""
    if len(v) < 8 or "masqué" in v or _FACTICES.search(v) or v.startswith(("process.env", "os.environ", "http", "./", "/")) \
            or re.search(r"[()\[\]{}]", v):  # du code entre deux chaînes, pas une valeur
        return False
    return (bool(re.search(r"\d", v)) and bool(re.search(r"[A-Za-z]", v))) or len(v) >= 20


def enregistrer_secrets(texte: str) -> None:
    """Retient les valeurs secrètes d'un fichier du dépôt audité (pour les masquer dans les rapports)."""
    trouves = set()
    for motif in _SECRETS:
        trouves.update(m.group(0) for m in motif.finditer(texte))
    for ligne in texte.splitlines():
        if not _LIGNE_SENSIBLE.search(ligne):
            continue
        trouves.update(m.group(2) for m in _AFFECTATION.finditer(ligne) if _semble_secret(m.group(2)))
        trouves.update(m.group(1) for m in _LITTERAL.finditer(ligne) if _semble_secret(m.group(1)))
    if trouves:
        with _VERROU_SECRETS:
            _SECRETS_VUS.update(trouves)


def masquer(texte: str) -> str:
    """Masque les valeurs ressemblant à des secrets (on garde les 4 premiers caractères)."""
    if not texte:
        return texte
    with _VERROU_SECRETS:
        connus = sorted(_SECRETS_VUS, key=len, reverse=True)
    for valeur in connus:
        if valeur in texte:
            texte = texte.replace(valeur, _caviarder(valeur))
    for motif in _SECRETS:
        texte = motif.sub(lambda m: _caviarder(m.group(0)), texte)

    def _remplacer(m: re.Match) -> str:
        valeur = m.group(2)
        if re.search(r"[{}()\[\]]", valeur):  # expression de code (JSX `key={…}`, appel), pas une valeur littérale
            return m.group(0)
        if "masqué" in valeur or valeur.startswith(("process.env", "os.environ", "${", "<", "env(")) or valeur.lower() in {"true", "false", "null", "none", "undefined"}:
            return m.group(0)
        if not re.search(r"\d", valeur) and len(valeur) < 12 and valeur.isidentifier():
            return m.group(0)  # probablement un nom de variable, pas une valeur
        return m.group(1) + _caviarder(valeur)
    return _AFFECTATION.sub(_remplacer, texte)


def lignes_secretes(texte: str) -> dict[str, int]:
    """Valeurs secrètes du texte (celles qu'`enregistrer_secrets` retiendrait) → 1re ligne où chacune apparaît.
    Les valeurs ne servent qu'à des comparaisons internes : elles ne sont jamais envoyées au modèle."""
    avant = set(_SECRETS_VUS)
    enregistrer_secrets(texte)
    with _VERROU_SECRETS:
        valeurs = (_SECRETS_VUS - avant) | {v for v in avant if v in texte}
    out: dict[str, int] = {}
    for n, ligne in enumerate(texte.splitlines(), 1):
        for v in valeurs:
            if v not in out and v in ligne:
                out[v] = n
    return out


def secrets_recopies(sources: dict[str, str], cibles: dict[str, str]) -> list[str]:
    """Faits déterministes : un secret écrit dans un fichier source (`src/config.js:8`) se retrouve
    dans un fichier généré ou non lu par les agents (bundle `dist/…js`, source map). Renvoie des phrases
    « cible:ligne contient la valeur secrète de source:ligne », sans jamais citer la valeur."""
    origine: dict[str, str] = {}
    for chemin, texte in sources.items():
        for v, n in lignes_secretes(texte).items():
            origine.setdefault(v, f"{chemin}:{n}")
    faits = []
    for chemin, texte in cibles.items():
        lignes = texte.splitlines()
        for v, src in origine.items():
            n = next((i for i, l in enumerate(lignes, 1) if v in l), None)
            if n:
                faits.append(f"`{chemin}:{n}` contient en clair la valeur secrète définie en `{src}` (fichier publié/généré).")
    return faits
