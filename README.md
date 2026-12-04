# Hackaton-OnePoint : workflow agentique d'audit de code

Rendu d'équipe du **Hackathon Epitech × onepoint** (vendredi 4 décembre 2026). Un workflow agentique qui, **lancé en une commande** sur n'importe quel dépôt, l'explore seul et génère un **rapport d'audit** sur trois axes : **accessibilité, sécurité, green IT**. Chaque constat est situé (`fichier:ligne`), classé par axe, avec une sévérité (critique / majeure / mineure) et une correction.

> **Rapports générés par l'agent** (une commande, sans retouche) : [`audit-finale`](rapports/audit-finale/rapport.md) · [`audit-05-piscine`](rapports/audit-05-piscine/rapport.md) · [`audit-00-echauffement`](rapports/audit-00-echauffement/rapport.md) · [`audit-01-vitrine`](rapports/audit-01-vitrine/rapport.md) · [`audit-02-api-node`](rapports/audit-02-api-node/rapport.md) · [`audit-04-spa-react`](rapports/audit-04-spa-react/rapport.md). Chacun existe aussi en JSON (`rapport.json`).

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

## Résultats et sobriété

Rapports de rendu générés par `./auditer-tout.sh --sans-cache` (un seul run par dépôt, aucun appel servi par le cache, aucune retouche) :

| Dépôt | Accessibilité | Sécurité | Green IT | Total | Écartés par le vérificateur | Appels au modèle | Tokens (entrée / sortie) | Coût estimé | Durée |
|---|---|---|---|---|---|---|---|---|---|
| [audit-finale](rapports/audit-finale/rapport.md) | 17 | 26 | 13 | 56 | 9 | 45 | 397 k / 114 k | 0,33 $ | 187 s |
| [audit-05-piscine](rapports/audit-05-piscine/rapport.md) | 3 | 7 | 4 | 14 | 3 | 38 | 346 k / 54 k | 0,16 $ | 115 s |
| [audit-00-echauffement](rapports/audit-00-echauffement/rapport.md) | 10 | 3 | 7 | 20 | 0 | 15 | 137 k / 39 k | 0,11 $ | 69 s |
| [audit-01-vitrine](rapports/audit-01-vitrine/rapport.md) | 37 | 35 | 23 | 95 | 7 | 51 | 493 k / 153 k | 0,47 $ | 225 s |
| [audit-02-api-node](rapports/audit-02-api-node/rapport.md) | 9 | 47 | 14 | 70 | 15 | 48 | 423 k / 122 k | 0,39 $ | 188 s |
| [audit-04-spa-react](rapports/audit-04-spa-react/rapport.md) | 26 | 26 | 31 | 83 | 8 | 68 | 587 k / 130 k | 0,43 $ | 214 s |

- **Harness** : Claude Code en mode headless (`claude -p`), un appel isolé par tâche (voir « Pourquoi ces choix »).
- **Modèles** : Haiku pour le cartographe, la détection et la tâche structure ; Sonnet pour la vérification seulement. L'identifiant exact du modèle servi à chaque étape est enregistré dans chaque `rapport.json` (`sobriete.par_etape.*.modele_servi`).
- **Coût** : prix catalogue calculé par Claude Code (`total_cost_usd`), soit 1,9 $ pour les six dépôts et environ 17 minutes en tout. Les tokens d'entrée comprennent les prompts système (environ 1 650 tokens fixes par appel).
- Le rappel mesuré contre nos corrigés internes (voir « Comment les prompts ont été mis au point ») est de l'ordre de 85 à 100 % selon le dépôt, sans constat posé sur un piège identifié.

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
- **Aucun axe vide.** Un rapport sans constat sur un axe ne serait pas exploitable. Si, après la vérification, un axe n'a plus aucun constat, le code reprend jusqu'à 3 candidats que le vérificateur avait écartés pour **faible impact** (jamais ceux écartés comme piège, erreur ou doublon), en sévérité mineure ; la raison de l'écart reste visible dans `rapport.json` (champ `verification`).
- **Lignes fiables.** La pré-correction du jury compare fichier et ligne. Les agents doivent citer un extrait exact, et le code retrouve la vraie ligne à partir de cet extrait.
- **Hygiène.** Les secrets trouvés sont masqués dans tous les rapports (on garde 4 caractères), y compris quand un agent les recopie dans une phrase : les valeurs vues dans le dépôt audité sont retenues par le code puis effacées partout. Les dépôts audités ne sont jamais commités (`work/` est ignoré).
- **Faits déterministes pour ce que le modèle ne lit pas.** Un secret du code source recopié dans un bundle `dist/` ou une source map est retrouvé par Python (`indices.secrets_recopies`) et donné à la tâche structure avec sa ligne exacte, sans que la valeur ne soit jamais envoyée au modèle.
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

### Comment les prompts ont été mis au point

Les checklists et les pièges des `prompts/` ont été ajustés en boucle sur les dépôts d'entraînement, avec deux contrôles indépendants de l'agent :

- **Corrigés de référence.** Pour chaque dépôt, une session séparée lit tout le code et dresse la liste des défauts réels (`fichier:ligne`, axe, sévérité) et des pièges. On mesure ensuite, pour chaque rapport de l'agent, le rappel (défauts du corrigé retrouvés au même fichier, à ±1 ligne, sur le même axe) et les constats posés sur un piège. Ces corrigés servent seulement à la mesure : ils ne sont ni donnés à l'agent ni commités.
- **Audit externe par un autre modèle** (GPT), sur `audit-01-vitrine` et `audit-02-api-node`, comparé constat par constat. Chaque écart a été vérifié dans le code : les défauts réels manqués sont devenus des points de checklist génériques (ex. menu masqué en responsive sans bouton), et nos faux positifs des pièges (ex. défauts dans du code jamais appelé, `target="_blank"` sans `noopener`, colonne de tri en liste blanche).

Une règle n'est ajoutée que si elle est générale : pas de nom de fichier ni de valeur propre à un dépôt dans les prompts.

### Limites connues

- Audit **statique** : contrastes estimés depuis le code, sans rendu ; pas d'exécution de l'application.
- Vulnérabilités des dépendances : seul l'écosystème npm est couvert par une base (`npm audit`) ; ailleurs (Python, PHP…), elles viennent des connaissances du modèle. Sans lockfile dans le dépôt audité, les dépendances transitives sont résolues le jour de l'audit : un avis « par une dépendance transitive » peut ne pas concerner les versions réellement installées par le projet.
- Les doublons inter-fichiers ne sont fusionnés que s'ils portent sur une ressource identifiable (une image et les lignes qui la citent, une dépendance et ses imports). Un même défaut décrit depuis deux fichiers sans ressource commune (ex. un jeton codé en dur puis utilisé ailleurs) peut encore sortir deux fois.
- Les flux entre fichiers ne sont vus qu'à travers les pistes du cartographe : un défaut qui n'apparaît qu'en croisant deux fichiers (menu masqué par une media query du CSS sur une page HTML sans bouton, carte initialisée dans un conteneur masqué) peut être manqué.
- Contrastes : calculés seulement quand les deux couleurs sont lisibles dans le même fichier ; un texte posé sur une image ou une vidéo n'est pas mesurable.
- **Variabilité.** Deux runs sur le même dépôt ne donnent pas exactement les mêmes constats (quelques constats mineurs apparaissent ou disparaissent). Les rapports publiés viennent tous d'un seul run `--sans-cache`, sans sélection.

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

- [x] Itérer sur `audit-01-vitrine`, `audit-02-api-node`, `audit-04-spa-react` (corrigés internes + audit externe comparé).
- [x] Dédupliquer les constats d'un même défaut vus depuis deux fichiers (asset + HTML, manifeste + import).
- [x] Ajouter `npm audit --package-lock-only` pour les dépendances vulnérables.
- [x] Évaluer `--modele-detection sonnet` contre haiku : haiku gardé par défaut (voir « Haiku ou Sonnet pour la détection ? »).
- [ ] Facultatif : un backend Ollama `qwen3.5:4b` dans `auditeur/llm.py` (stack de l'orga).
- [x] Rapports de rendu des 6 dépôts (`./auditer-tout.sh --sans-cache`), commités dans `rapports/`.
