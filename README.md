# Hackaton-OnePoint : workflow agentique d'audit de code

Rendu d'équipe du **Hackathon Epitech × onepoint** (vendredi 4 décembre 2026). Un workflow agentique qui, **lancé en une commande** sur n'importe quel dépôt, l'explore seul et génère un **rapport d'audit** sur trois axes : **accessibilité, sécurité, green IT**. Chaque constat est situé (`fichier:ligne`), classé par axe, avec une sévérité (critique / majeure / mineure) et une correction.

> **Statut : base de travail pour l'équipe.** Le squelette tourne de bout en bout (rapport d'essai : [`rapports/audit-00-echauffement/rapport.md`](rapports/audit-00-echauffement/rapport.md)). Les rapports évalués (`audit-finale`, `audit-05-piscine`) restent à générer : voir [Feuille de route](#feuille-de-route-pour-léquipe).

📚 Contexte du hackathon : [sujet](docs/01-sujet.md) · [grille du jury](docs/02-evaluation.md) (à lire en premier) · [stack locale et référentiels](docs/03-prise-en-main-et-ressources.md) · [organisation à deux](docs/04-organisation.md) · [`CLAUDE.md`](CLAUDE.md) (règles impératives).

## Démarrage rapide

Prérequis : Python ≥ 3.10, git, [Claude Code](https://claude.com/claude-code) installé et connecté (`claude` dans le PATH). Facultatifs : Pillow (dimensions des images), Node.js/npm (vulnérabilités des dépendances via `npm audit`).

```bash
./auditer.sh https://github.com/RoxaneGall/audit-00-echauffement
```

Le dépôt est cloné dans `work/depots/` (ignoré par git), le rapport écrit dans `rapports/<nom-du-dépôt>/` :

- `rapport.md` : rapport lisible (synthèse, index `fichier:ligne`, constats par axe, bilan de sobriété) ;
- `rapport.json` : mêmes constats en JSON, plus les constats écartés, la carte du dépôt, l'inventaire et les métriques.

Options utiles (`./auditer.sh --help`) :

```bash
./auditer.sh ../mon-projet --modele-detection sonnet   # chemin local, modèle plus fort
./auditer.sh <url> --sans-cache                         # run « propre » (métriques réelles)
./auditer.sh <url> --sans-verification --sans-cartographe  # run minimal, le plus sobre
./auditer.sh <url> --sans-npm-audit                        # sans accès au registre npm
```

Les 6 dépôts du sujet en une commande (les deux dépôts évalués d'abord, un bilan à la fin) :

```bash
./auditer-tout.sh --sans-cache                                          # tous les dépôts
DEPOTS="audit-finale audit-05-piscine" ./auditer-tout.sh --sans-cache   # seulement les dépôts évalués
```

Les réponses du modèle sont mises en cache dans `work/cache/` : relancer sur le même dépôt avec les mêmes prompts ne coûte rien. **Pour un rendu, toujours utiliser `--sans-cache`.**

## Architecture

```
            ┌──────────────────────────────────────────────────────────────────┐
dépôt ───▶  │ 1. inventaire (Python, déterministe)                             │
            │    tri : balisage / style / script / config / env / test /       │
            │    généré (dist/, .map, .min.js) / lockfile / binaire ;          │
            │    poids, lignes, dimensions des images, qui cite chaque asset ; │
            │    npm audit --package-lock-only : vulnérabilités et paquets     │
            │    dépréciés des dépendances directes (base GitHub Advisory)     │
            └──────────────┬───────────────────────────────────────────────────┘
                           ▼
            ┌──────────────────────────────────────────────────────────────────┐
            │ 2. cartographe (agent haiku, outils Read/Glob/Grep, lecture seule)│
            │    résumé de l'app, rôle de chaque fichier (front/back/mort…),   │
            │    pistes transverses (flux multi-fichiers)                      │
            └──────────────┬───────────────────────────────────────────────────┘
                           ▼
            ┌──────────────────────────────────────────────────────────────────┐
            │ 3. détection (agents haiku, SANS outils, en parallèle)           │
            │    1 tâche = 1 fichier (ou tranche de 250 lignes) × 1 axe        │
            │    entrée : code numéroté + checklist de l'axe + indices regex   │
            │    + 1 tâche « structure » : assets lourds, dist/, dépendances   │
            └──────────────┬───────────────────────────────────────────────────┘
                           ▼
            ┌──────────────────────────────────────────────────────────────────┐
            │ 4. ancrage (déterministe) : l'extrait cité est recherché dans le │
            │    fichier pour corriger le numéro de ligne                      │
            │ 5. vérification (agent sonnet, 1 appel par fichier lu + 1 pour   │
            │    tous les fichiers non lus) : élimine pièges et doublons,      │
            │    recalibre la sévérité                                         │
            │    puis fusion (déterministe) des doublons inter-fichiers :      │
            │    image + ligne qui la cite, manifeste + import → 1 constat     │
            └──────────────┬───────────────────────────────────────────────────┘
                           ▼
              6. rapport.md + rapport.json (secrets masqués partout)
```

| Fichier | Rôle |
|---|---|
| [`auditer.sh`](auditer.sh) | La commande unique |
| [`auditer-tout.sh`](auditer-tout.sh) | Lance `auditer.sh` sur les 6 dépôts du sujet, continue si l'un échoue, affiche le bilan (constats, appels, tokens, coût, durée) ; journaux dans `work/journaux/` |
| [`auditeur/__main__.py`](auditeur/__main__.py) | CLI : clonage, options, écriture du rapport |
| [`auditeur/inventaire.py`](auditeur/inventaire.py) | Étape 1 : tri des fichiers, découpage en tranches, dépendances du `package.json` |
| [`auditeur/vulnerabilites.py`](auditeur/vulnerabilites.py) | Étape 1 : `npm audit --package-lock-only --json` (lockfile du dépôt, ou résolu dans un dossier temporaire sans rien installer) ; vulnérabilités et dépréciations des dépendances directes, avec leur ligne dans le manifeste |
| [`auditeur/indices.py`](auditeur/indices.py) | Détecteurs regex (pistes pour les agents, pas des constats) + **masquage des secrets** |
| [`auditeur/pipeline.py`](auditeur/pipeline.py) | Orchestration des étapes 2 à 5, schémas JSON des sorties, choix des axes par fichier, fusion des doublons inter-fichiers |
| [`auditeur/llm.py`](auditeur/llm.py) | Appel de `claude -p` (prompt système dédié, sortie JSON validée par schéma, cache, métriques) |
| [`auditeur/rapport.py`](auditeur/rapport.py) | Rendu Markdown + JSON |
| [`prompts/`](prompts/) | **Tous les prompts, versionnés** : `commun.md` (format, barème de sévérité, pièges), une checklist par axe, `structure.md`, `cartographe.md`, `verificateur.md` |

### Pourquoi ces choix

- **Claude Code en mode headless comme harness.** Il tourne partout où l'équipe a Claude Code, sans clé d'API à gérer. Chaque appel est isolé : prompt système dédié (le prompt par défaut de Claude Code n'est pas envoyé), ni MCP ni réglages utilisateur, sortie validée par un **JSON Schema**. Surcoût mesuré : environ 1 650 tokens par appel.
- **Petites tâches vérifiables.** Un fichier × un axe × une checklist courte, plutôt qu'un « audite ce dépôt » : c'est le conseil de l'orga, et c'est ce qui donne des constats précis et localisés.
- **Le code d'abord, le modèle ensuite.** Tri, poids, dimensions, dépendances et indices sont calculés par Python, gratuitement. Le modèle ne lit que ce qui en vaut la peine : pas de binaires, pas de `dist/`, pas de lockfiles.
- **Des faits plutôt que la mémoire du modèle pour les dépendances.** `npm audit` (base GitHub Advisory) donne les vulnérabilités réelles des dépendances directes, avec leurs identifiants GHSA, à la tâche structure, à la détection sécurité du `package.json` et au vérificateur : le modèle n'invente pas de CVE et ne signale pas une dépendance saine. Il tourne en quelques secondes, en parallèle du cartographe ; sans npm ni réseau, l'audit continue sans lui (et le dit dans le rapport).
- **Précision avant rappel.** Chaque faux positif coûte un point au jury (pièges : `alt=""` décoratif, requête paramétrée, `.env.example`…). Les pièges sont listés dans les prompts, et un vérificateur plus fort relit chaque fichier.
- **Lignes fiables.** La pré-correction du jury compare fichier et ligne. Les agents doivent citer un extrait exact, et le code retrouve la vraie ligne à partir de cet extrait.
- **Sobriété mesurée.** Haiku pour le volume, Sonnet seulement pour la vérification, appels en parallèle, cache. Appels, tokens, coût et durée sont publiés dans chaque rapport.

### Haiku ou Sonnet pour la détection ?

Mesuré sur `audit-04-spa-react` (commit `0ffb5e5`), mêmes prompts et même code, `--sans-cache`, un run chacun ; seul `--modele-detection` change (cartographe haiku et vérificateur sonnet dans les deux cas) :

| Détection | Constats retenus (a11y / sécu / green) | Critiques | Écartés par le vérificateur | Appels | Tokens (entrée / sortie) | Coût estimé | Durée |
|---|---|---|---|---|---|---|---|
| **haiku** (défaut) | 89 (24 / 36 / 29) | 18 | 13 | 69 | 457 k / 132 k | **0,46 $** | 205 s |
| sonnet | 83 (23 / 32 / 28) | 11 | 16 | 69 | 470 k / 59 k | 1,26 $ | 142 s |

- **Même noyau.** 68 constats identiques (fichier, ligne, axe). Les deux runs relèvent les défauts majeurs du dépôt : JWT admin dans `src/config.js` et le bundle, `pull_request_target` qui exécute le code de la PR avec les secrets, identifiants FTP dans les logs, dépendances vulnérables (avis GHSA fournis par `npm audit`), images de plusieurs Mo, `dist/` versionné. Une bonne part du reste est le même défaut cité sur une ligne voisine.
- **Haiku trouve plus** : CSP absente, traceurs tiers (`index.html:8-10`) signalés un par un, absence de `permissions` dans la CI, `caption` manquante, nouvel onglet non annoncé. Il est aussi plus redondant (même défaut de CI sur deux lignes) et classe plus volontiers en critique.
- **Sonnet est plus mesuré** : il regroupe davantage, gradue plus finement, et ajoute quelques angles que haiku n'a pas pris : `COPY . .` sans `.dockerignore` vu comme un risque de fuite du `.env` (haiku ne le voit qu'en green IT), icônes décoratives non masquées aux lecteurs d'écran. Il est plus rapide, car il écrit 2,2 fois moins de tokens de sortie, mais coûte **2,7 fois plus**.
- **Choix : haiku par défaut.** Le vérificateur sonnet filtre déjà les faux positifs et les doublons de haiku. Le rappel de haiku est au moins égal, pour un coût presque trois fois plus bas, ce qui compte aussi au critère sobriété. `--modele-detection sonnet` reste disponible pour un audit ponctuel où la finesse de sévérité prime sur le coût.
- Limite de la mesure : un seul run par modèle, sur un seul dépôt ; les sorties d'un LLM varient d'un run à l'autre.
- **Hygiène.** Les secrets trouvés sont masqués dans tous les rapports, et les dépôts audités ne sont jamais commités (`work/` est ignoré).

### Limites connues

- Audit **statique** : contrastes estimés depuis le code, sans rendu ; pas d'exécution de l'application.
- Vulnérabilités des dépendances : seul l'écosystème npm est couvert par une base (`npm audit`) ; ailleurs (Python, PHP…), elles viennent des connaissances du modèle. Sans lockfile dans le dépôt audité, les dépendances transitives sont résolues le jour de l'audit : un avis « par une dépendance transitive » peut ne pas concerner les versions réellement installées par le projet.
- Les doublons inter-fichiers ne sont fusionnés que s'ils portent sur une ressource identifiable (une image et les lignes qui la citent, une dépendance et ses imports). Un même défaut décrit depuis deux fichiers sans ressource commune (ex. un jeton codé en dur puis utilisé ailleurs) peut encore sortir deux fois.
- Les flux entre fichiers ne sont vus qu'à travers les pistes du cartographe.

## Contribuer (équipe)

**Règles d'or** (détail dans [`CLAUDE.md`](CLAUDE.md) et [`docs/02-evaluation.md`](docs/02-evaluation.md)) :

1. **Ne jamais écrire ni retoucher un rapport à la main** : on améliore les prompts ou le code, puis on relance.
2. **Aucun secret dans le dépôt** : pas de `.env`, pas de clone des dépôts audités hors de `work/`.
3. **Jamais de texte adressé à l'évaluateur** dans les rapports ou les prompts.
4. **Dernier commit avant 17h00** : c'est lui qui est noté.

**Où intervenir :**

| Pour… | Modifier |
|---|---|
| améliorer la détection d'un axe | `prompts/<axe>.md` (checklist en petites règles vérifiables) |
| réduire les faux positifs | la section « Pièges » de `prompts/commun.md` et `prompts/verificateur.md` |
| ajouter un indice automatique | la liste `DETECTEURS` de `auditeur/indices.py` (axe, natures de fichiers, regex, libellé) |
| changer quels axes s'appliquent à quel type de fichier | `axes_pour()` dans `auditeur/pipeline.py` |
| mieux trier les fichiers | `_nature()` dans `auditeur/inventaire.py` |
| changer le format du rapport | `auditeur/rapport.py` (garder `fichier:ligne` visible) |

**Boucle de travail :** modifier → `./auditer.sh <dépôt d'entraînement>` (cache = gratuit pour ce qui n'a pas changé) → comparer `rapports/<dépôt>/rapport.md` et la liste des écartés dans `rapport.json` → commiter prompts, code **et** rapport régénéré.

## Feuille de route pour l'équipe

- [ ] Itérer sur `audit-01-vitrine` (accessibilité), `audit-02-api-node` (sécurité serveur), `audit-04-spa-react` (`dist/` et gros volumes).
- [x] Dédupliquer les constats d'un même défaut vus depuis deux fichiers (asset + HTML, manifeste + import).
- [x] Ajouter `npm audit --package-lock-only` pour les dépendances vulnérables.
- [x] Évaluer `--modele-detection sonnet` contre haiku : haiku gardé par défaut (voir « Haiku ou Sonnet pour la détection ? »).
- [ ] Facultatif : un backend Ollama `qwen3.5:4b` dans `auditeur/llm.py` (stack de l'orga).
- [ ] **Avant 16h30** : `./auditer.sh https://github.com/RoxaneGall/audit-finale --sans-cache` et `./auditer.sh https://github.com/RoxaneGall/audit-05-piscine --sans-cache`, puis commit et push.
