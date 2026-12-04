# Hackaton-OnePoint : workflow agentique d'audit de code

Rendu d'équipe du **Hackathon Epitech × onepoint** (vendredi 4 décembre 2026). Un workflow agentique qui, **lancé en une commande** sur n'importe quel dépôt, l'explore seul et génère un **rapport d'audit** sur trois axes : **accessibilité, sécurité, green IT**. Chaque constat est situé (`fichier:ligne`), classé par axe, avec une sévérité (critique / majeure / mineure) et une correction.

> **Rapports générés par l'agent** (une commande, sans retouche) : [`audit-finale`](rapports/audit-finale/rapport.md) · [`audit-05-piscine`](rapports/audit-05-piscine/rapport.md) · [`audit-00-echauffement`](rapports/audit-00-echauffement/rapport.md) · [`audit-01-vitrine`](rapports/audit-01-vitrine/rapport.md) · [`audit-02-api-node`](rapports/audit-02-api-node/rapport.md) · [`audit-04-spa-react`](rapports/audit-04-spa-react/rapport.md). Chacun existe aussi en JSON (`rapport.json`).

Choix techniques, alternatives écartées et démarche de mise au point : [`docs/choix-et-demarche.md`](docs/choix-et-demarche.md). Installation et lancement : [en fin de page](#installation-et-lancement).

## Résultats et sobriété

Rapports de rendu générés par `./auditer-tout.sh --sans-cache` (un seul run par dépôt, aucun appel servi par le cache, aucune retouche) :

| Dépôt | Accessibilité | Sécurité | Green IT | Total | Rejetés à la vérification | Appels au modèle | Tokens (entrée / sortie) | Coût estimé | Durée |
|---|---|---|---|---|---|---|---|---|---|
| [audit-finale](rapports/audit-finale/rapport.md) | 17 | 26 | 13 | 56 | 9 | 45 | 397 k / 114 k | 0,33 $ | 187 s |
| [audit-05-piscine](rapports/audit-05-piscine/rapport.md) | 3 | 7 | 4 | 14 | 3 | 38 | 346 k / 54 k | 0,16 $ | 115 s |
| [audit-00-echauffement](rapports/audit-00-echauffement/rapport.md) | 10 | 3 | 7 | 20 | 0 | 15 | 137 k / 39 k | 0,11 $ | 69 s |
| [audit-01-vitrine](rapports/audit-01-vitrine/rapport.md) | 37 | 35 | 23 | 95 | 7 | 51 | 493 k / 153 k | 0,47 $ | 225 s |
| [audit-02-api-node](rapports/audit-02-api-node/rapport.md) | 9 | 47 | 14 | 70 | 15 | 48 | 423 k / 122 k | 0,39 $ | 188 s |
| [audit-04-spa-react](rapports/audit-04-spa-react/rapport.md) | 26 | 26 | 31 | 83 | 8 | 68 | 587 k / 130 k | 0,43 $ | 214 s |

- **Rejetés à la vérification** : constats proposés par la détection, puis rejetés par le vérificateur après relecture du code, parce que c'était un faux positif, un piège (code correct qui a l'air fautif) ou un doublon. Ils n'apparaissent pas dans `rapport.md` ; `rapport.json` les liste avec la raison du rejet (`ecartes_par_le_verificateur`).
- **Harness** : Claude Code en mode headless (`claude -p`), un appel isolé par tâche (voir « Choix principaux »).
- **Modèles** : Haiku pour le cartographe, la détection et la tâche structure ; Sonnet pour la vérification seulement. L'identifiant exact du modèle servi à chaque étape est enregistré dans chaque `rapport.json` (`sobriete.par_etape.*.modele_servi`).
- **Coût** : prix catalogue calculé par Claude Code (`total_cost_usd`), soit 1,9 $ pour les six dépôts et environ 17 minutes en tout. Les tokens d'entrée comprennent les prompts système (environ 1 650 tokens fixes par appel).
- **Contrôle des résultats** : chaque dépôt a aussi été audité par un modèle plus gros, en lecture exhaustive et indépendamment de l'agent, et chaque désaccord a été tranché en relisant le code. L'agent retrouve de 82 à 100 % des défauts de ce corrigé selon le dépôt, sans constat posé sur un piège identifié ([démarche et chiffres](docs/choix-et-demarche.md)).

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

## Les prompts

Tous les prompts sont dans [`prompts/`](prompts/), en Markdown, versionnés avec le code : 181 lignes en tout. Chaque appel au modèle reçoit un prompt système composé de ces fichiers, puis un message construit par le code (code numéroté, faits déterministes, pistes du cartographe) et un JSON Schema qui impose la forme de la réponse.

| Prompt | Utilisé par | Contenu |
|---|---|---|
| [`cartographe.md`](prompts/cartographe.md) | Cartographe (Haiku, outils en lecture seule) | Comprendre le dépôt : rôle de chaque fichier, ce qui est exposé, flux qui traversent plusieurs fichiers |
| [`commun.md`](prompts/commun.md) | Toute tâche de détection | Règles de sortie (ligne exacte, extrait copié, correction applicable), barème de sévérité, **30 pièges** : code correct qui a l'air fautif |
| [`accessibilite.md`](prompts/accessibilite.md), [`securite.md`](prompts/securite.md), [`green-it.md`](prompts/green-it.md) | Détection (Haiku), avec `commun.md` | Checklist de l'axe en points courts et vérifiables, avec le référentiel (RGAA/WCAG, OWASP, RGESN) |
| [`structure.md`](prompts/structure.md) | Tâche structure (Haiku), avec `commun.md` | Défauts visibles seulement dans l'inventaire : assets lourds, `dist/` versionné, dépendances, secrets recopiés |
| [`verificateur.md`](prompts/verificateur.md) | Vérification (Sonnet) | Relire le code à la ligne citée ; garder, corriger ou rejeter chaque constat ; recalibrer la sévérité |

Les prompts ne contiennent que des règles générales, sans nom de fichier ni valeur propre à un dépôt. Leur mise au point est décrite dans [`docs/choix-et-demarche.md`](docs/choix-et-demarche.md).

## Choix principaux

Détail, alternatives écartées, démarche et mesures : [`docs/choix-et-demarche.md`](docs/choix-et-demarche.md).

- **Harness : Claude Code en mode headless** (`claude -p`). Un appel isolé par tâche, avec un prompt système dédié, sans MCP ni réglage utilisateur, et une sortie validée par JSON Schema. Aucune clé d'API à gérer.
- **Petites tâches vérifiables** : un fichier × un axe × une checklist courte, en parallèle, plutôt qu'un « audite ce dépôt ».
- **Le code d'abord, le modèle ensuite** : tri des fichiers, poids des images, `npm audit`, secrets recopiés dans les bundles et ancrage des lignes sont calculés par Python. Le modèle n'invente ni CVE ni numéro de ligne.
- **Précision avant rappel** : les pièges sont listés dans les prompts, et un vérificateur relit chaque fichier pour écarter faux positifs et doublons.
- **Modèle proportionné** : Haiku pour le volume, Sonnet seulement pour la vérification. Comparaison mesurée : Haiku trouve autant pour 2,7 fois moins cher.
- **Aucun axe vide, aucun secret publié** : filet de sécurité sur les axes, et masquage de toute valeur secrète vue dans le dépôt audité.

## Lire un rapport

Chaque `rapport.md` contient :

1. **L'application en bref** : résumé du cartographe (stack, rôle des fichiers, ce qui est exposé).
2. **Synthèse** : nombre de constats par axe et par sévérité.
3. **Index des constats** : une ligne par constat, avec son emplacement `chemin/relatif:ligne`.
4. **Constats par axe** : extrait du code, problème, correction applicable, référence (RGAA/WCAG, OWASP, RGESN).
5. **Méthode et sobriété**, puis **Limites** : modèles, appels, tokens, coût et durée de chaque étape, et ce que l'audit n'a pas pu voir.

`rapport.json` reprend les mêmes constats. Pour chacun, `source` indique l'étape qui l'a produit (détection d'un axe, ou tâche structure), `ancrage` dit comment la ligne a été établie (extrait exact, fait déterministe, recalée) et `verification` donne l'avis du vérificateur. Le fichier ajoute les constats **rejetés à la vérification** avec leur raison, les doublons fusionnés, la carte du dépôt et l'inventaire. `rapport.md` n'est qu'une vue de `rapport.json` : il se régénère sans appel au modèle avec `python3 -m auditeur.rapport rapports/<dépôt>/rapport.json`, en gardant les mêmes constats, métriques et date.

## Limites connues

- Audit **statique** : contrastes estimés depuis le code, sans rendu ; pas d'exécution de l'application.
- Vulnérabilités des dépendances : seul l'écosystème npm est couvert par une base (`npm audit`) ; ailleurs (Python, PHP…), elles viennent des connaissances du modèle. Sans lockfile dans le dépôt audité, les dépendances transitives sont résolues le jour de l'audit : un avis « par une dépendance transitive » peut ne pas concerner les versions réellement installées par le projet.
- Les doublons inter-fichiers ne sont fusionnés que s'ils portent sur une ressource identifiable (une image et les lignes qui la citent, une dépendance et ses imports). Un même défaut décrit depuis deux fichiers sans ressource commune (ex. un jeton codé en dur puis utilisé ailleurs) peut encore sortir deux fois.
- Les flux entre fichiers ne sont vus qu'à travers les pistes du cartographe : un défaut qui n'apparaît qu'en croisant deux fichiers (menu masqué par une media query du CSS sur une page HTML sans bouton, carte initialisée dans un conteneur masqué) peut être manqué.
- Contrastes : calculés seulement quand les deux couleurs sont lisibles dans le même fichier ; un texte posé sur une image ou une vidéo n'est pas mesurable.
- **Variabilité.** Deux runs sur le même dépôt ne donnent pas exactement les mêmes constats (quelques constats mineurs apparaissent ou disparaissent). Les rapports publiés viennent tous d'un seul run `--sans-cache`, sans sélection.

## Installation et lancement

<details>
<summary>Prérequis, commande unique, options</summary>

Prérequis : Python ≥ 3.10, git, [Claude Code](https://claude.com/claude-code) installé et connecté (`claude` dans le PATH). Facultatifs : Pillow (dimensions des images), Node.js/npm (vulnérabilités des dépendances via `npm audit`).

```bash
./auditer.sh https://github.com/RoxaneGall/audit-00-echauffement
```

Le dépôt est cloné dans `work/depots/` (ignoré par git), le rapport écrit dans `rapports/<nom-du-dépôt>/` :

- `rapport.md` : rapport lisible (synthèse, index `fichier:ligne`, constats par axe, bilan de sobriété) ;
- `rapport.json` : mêmes constats en JSON, plus les constats rejetés à la vérification, la carte du dépôt, l'inventaire et les métriques.

Options utiles (`./auditer.sh --help`) :

```bash
./auditer.sh ../mon-projet --modele-detection sonnet   # chemin local, modèle plus fort
./auditer.sh <url> --sans-cache                         # run « propre » (métriques réelles)
./auditer.sh <url> --sans-verification --sans-cartographe  # run minimal, le plus sobre
./auditer.sh <url> --sans-npm-audit                        # sans accès au registre npm
```

Les 6 dépôts du sujet en une commande (`audit-finale` et `audit-05-piscine` d’abord, un bilan à la fin) :

```bash
./auditer-tout.sh --sans-cache                                          # tous les dépôts
DEPOTS="audit-finale audit-05-piscine" ./auditer-tout.sh --sans-cache   # seulement ces deux dépôts
```

Les réponses du modèle sont mises en cache dans `work/cache/` : relancer sur le même dépôt avec les mêmes prompts ne coûte rien. **Pour un rendu, toujours utiliser `--sans-cache`.**

</details>
