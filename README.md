# Hackaton-OnePoint : workflow agentique d'audit de code

Rendu d'équipe du **Hackathon Epitech × onepoint** (vendredi 4 décembre 2026). Un workflow agentique qui, **lancé en une commande** sur n'importe quel dépôt, l'explore seul et génère un **rapport d'audit** sur trois axes : **accessibilité, sécurité, green IT**. Chaque constat est situé (`fichier:ligne`), classé par axe, avec une sévérité (critique / majeure / mineure) et une correction.

> **Rapports générés par l'agent** (une commande, sans retouche) : [`audit-finale`](rapports/audit-finale/rapport.md) · [`audit-05-piscine`](rapports/audit-05-piscine/rapport.md) · [`audit-00-echauffement`](rapports/audit-00-echauffement/rapport.md) · [`audit-01-vitrine`](rapports/audit-01-vitrine/rapport.md) · [`audit-02-api-node`](rapports/audit-02-api-node/rapport.md) · [`audit-04-spa-react`](rapports/audit-04-spa-react/rapport.md). Chacun existe aussi en JSON (`rapport.json`) et en SARIF (`rapport.sarif`).

**Harness** : Claude Code en mode headless (`claude -p`) · **Modèles** : Haiku pour l'exploration et la détection, Sonnet pour la seule vérification · **Coût** : 0,33 $ et 3 minutes sur `audit-finale`.

**Ce qui distingue cet agent**

- **Le code calcule, le modèle juge.** Tri des fichiers, poids des images, vulnérabilités réelles (`npm audit`), secrets recopiés dans les bundles et numéros de ligne sont établis par Python. Exemple : le jeton d'administration recopié dans le bundle minifié d'`audit-04` est trouvé à la ligne exacte, alors qu'aucun modèle ne lit ce fichier.
- **La précision d'abord.** Un vérificateur relit chaque constat dans le code et écarte les pièges (30 sont décrits dans les prompts). Sur nos corrigés, aucun constat publié ne tombe sur un piège.
- **Un modèle léger, choisi par la mesure.** Haiku trouve autant que Sonnet pour 2,7 fois moins cher et, selon la méthode EcoLogits, de 12 à 20 fois moins d'énergie par token ([détail](#pourquoi-un-modèle-léger)).
- **Des résultats contrôlés.** Chaque dépôt a aussi été audité par un modèle plus gros, en lecture exhaustive : l'agent retrouve de 82 à 100 % de ses défauts. Ce qu'il rate est analysé dans le [regard critique](#regard-critique).
- **Un rapport exploitable par les outils.** En plus du Markdown et du JSON, chaque audit produit un fichier SARIF, le format standard de l'analyse statique, lu par GitHub code scanning et les éditeurs.

Choix techniques, alternatives écartées et démarche de mise au point : [`docs/choix-et-demarche.md`](docs/choix-et-demarche.md). Installation et lancement : [en fin de page](#installation-et-lancement).

## Stratégie

Un audit n'a de valeur que si on peut le croire et agir dessus. Six principes ont guidé chaque décision :

1. **Un constat faux coûte plus qu'un oubli.** Un faux positif fait perdre du temps et décrédibilise tout le rapport. On vise d'abord la précision, puis l'exhaustivité.
2. **Chaque constat doit se vérifier en dix secondes** : un emplacement `chemin:ligne` exact, l'extrait de code cité, une correction applicable telle quelle.
3. **Les trois axes sont toujours couverts.** Un rapport qui oublie un axe est incomplet, même s'il est bon sur les deux autres.
4. **Le code calcule, le modèle juge.** Tout ce qui se calcule (tri des fichiers, poids, vulnérabilités, lignes) est fait par Python, gratuitement et sans erreur. Le modèle ne reçoit que ce qui demande du jugement.
5. **Le plus petit modèle qui suffit.** La taille du modèle est choisie par la mesure, étape par étape : c'est le green IT appliqué à l'agent lui-même.
6. **Mesurer, puis décider.** Chaque changement est comparé à un audit de référence indépendant. Une règle n'entre dans les prompts que si elle est générale, et un changement qui dégrade la précision est annulé, même s'il fait trouver plus.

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
- **Harness** : Claude Code en mode headless (`claude -p`), un appel isolé par tâche (voir « Choix et alternatives écartées »).
- **Modèles** : Haiku pour le cartographe, la détection et la tâche structure ; Sonnet pour la vérification seulement. L'identifiant exact du modèle servi à chaque étape est enregistré dans chaque `rapport.json` (`sobriete.par_etape.*.modele_servi`).
- **Coût** : prix catalogue calculé par Claude Code (`total_cost_usd`), soit 1,9 $ pour les six dépôts et environ 17 minutes en tout. Les tokens d'entrée comprennent les prompts système (environ 1 650 tokens fixes par appel).
- **Contrôle des résultats** : chaque dépôt a aussi été audité par un modèle plus gros, en lecture exhaustive et indépendamment de l'agent, et chaque désaccord a été tranché en relisant le code. L'agent retrouve de 82 à 100 % des défauts de ce corrigé selon le dépôt, sans constat posé sur un piège identifié ([démarche et chiffres](docs/choix-et-demarche.md)). À titre de comparaison, un audit du même dépôt `audit-05-piscine` demandé à un autre modèle (GPT) donnait 34 constats, dont 20 faux : des pièges, ou des bugs fonctionnels hors des trois axes.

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
| [`auditeur/rapport.py`](auditeur/rapport.py) | Rendu Markdown, JSON et SARIF |
| [`auditeur/energie.py`](auditeur/energie.py) | Estimation de l'énergie et des émissions d'un audit (méthode EcoLogits), à partir de `rapport.json` |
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

## Pourquoi un modèle léger

Un audit de code se découpe en centaines de petites décisions locales : ce champ a-t-il un label ? Cette requête est-elle paramétrée ? Pour ce travail, un petit modèle bien guidé suffit, et un gros modèle coûte beaucoup plus sans trouver davantage.

- **Mesuré, pas supposé.** Sur `audit-04`, Haiku en détection relève 89 constats contre 83 pour Sonnet, avec 68 constats communs dont tous les défauts majeurs, pour 0,46 $ au lieu de 1,26 $ ([mesure complète](docs/choix-et-demarche.md#3-mesure--haiku-ou-sonnet-pour-la-détection-)).
- **Le gros modèle seulement là où il compte.** Sonnet ne sert qu'à la vérification : il écrit peu, 6 776 tokens de sortie sur `audit-finale` contre 107 165 pour Haiku. C'est pourtant déjà l'étape qui consomme le plus d'énergie.
- **L'énergie estimée.** Anthropic ne publie ni la taille de ses modèles ni leur consommation. On applique donc la méthode ouverte [EcoLogits](https://ecologits.ai) (GenAI Impact), avec ses propres estimations de paramètres, d'où des fourchettes. Par token de sortie, Sonnet consomme de 12 à 20 fois plus que Haiku. Calcul reproductible : `python3 -m auditeur.energie rapports/*/rapport.json`.

| Dépôt | Énergie estimée | Émissions estimées (mix électrique des États-Unis) |
|---|---|---|
| `audit-finale` | 13,6 à 28,0 Wh | 5,2 à 10,8 g CO2e |
| `audit-05-piscine` | 6,4 à 13,1 Wh | 2,4 à 5,1 g CO2e |
| Les 6 dépôts | 86 à 171 Wh | 33 à 66 g CO2e |

L'estimation ne compte que la génération des tokens de sortie, comme EcoLogits : ni les tokens d'entrée, ni la fabrication du matériel, ni le poste de travail. Elle donne un ordre de grandeur, pas une mesure.

**Le prix de ce choix** : un petit modèle, lancé une seule fois sur chaque fichier, laisse passer des défauts qu'un modèle plus gros aurait vus. C'est l'objet de la section suivante.

## Regard critique

**Ce que l'agent rate.** Sur `audit-finale`, l'audit de référence relève 55 défauts et l'agent en retrouve 48. Les 7 manques sont surtout des défauts green IT côté serveur, qui demandent de croiser plusieurs fichiers :

- un index absent dans le schéma de la base, alors que les requêtes filtrent sur ces colonnes dans un autre fichier ;
- une carte initialisée sur toutes les pages, alors que la CSS masque son conteneur ;
- une liste renvoyée sans `LIMIT`, filtrée en mémoire au lieu d'un `WHERE`, avec une colonne lue mais jamais affichée ;
- un titre de page identique sur toutes les pages, défini une fois dans le gabarit commun.

**Pourquoi.**

- **Le découpage fichier × axe**, qui fait la précision de l'agent, l'empêche aussi de voir ce qui n'apparaît qu'en croisant deux fichiers. Seules les pistes du cartographe font ce lien, et elles ne couvrent pas tout.
- **Le petit modèle**, lancé une seule fois, ne repasse pas sur chaque point de sa checklist. D'un run à l'autre, il trouve ou rate certains de ces défauts.
- **La précision passe avant l'exhaustivité.** Le vérificateur écarte ce qu'il ne peut pas démontrer dans le code. Certains vrais défauts mineurs sont donc rejetés avec les faux positifs.

**Ce qu'on a essayé.** Forcer une revue point par point de la checklist fait passer `audit-finale` de 48 à 50 défauts retrouvés, mais fait signaler 2 pièges sur `audit-05-piscine` et coûte 27 % de plus. On a gardé la version précise ([essai documenté](docs/choix-et-demarche.md#2-démarche--comment-les-prompts-ont-été-mis-au-point)). Le nombre de constats ne dit pas la qualité d'un audit : un constat de plus qui tombe sur un piège retire de la valeur au rapport.

**Ce qu'on ferait ensuite.**

- Donner au modèle les faits qui relient les fichiers, calculés par le code : requêtes SQL du dépôt fournies avec le schéma, sélecteurs CSS masqués fournis au JavaScript qui les utilise. Un premier essai a retrouvé l'index manquant sur les deux dépôts.
- Faire un second passage ciblé, par Sonnet, sur les seuls fichiers serveur.
- Mesurer chaque changement sur plusieurs runs plutôt qu'un seul, pour séparer le vrai progrès de la variabilité.

## Bonus : auditer une pull request

Un prototype applique l'agent à une pull request, pour ne juger que ce qu'elle introduit : seuls les fichiers modifiés sont lus, et seuls les constats posés sur une ligne modifiée sont gardés. Sur une PR de démonstration, il signale les défauts introduits, ignore les 10 défauts déjà présents dans le dépôt et ne signale pas la correction apportée, pour 0,07 $ et 36 secondes. Détails, démonstration rejouable et exemple de CI : [`bonus/audit-pr/`](bonus/audit-pr/README.md).

## Choix et alternatives écartées

| Question | Choix retenu | Écarté | Pourquoi |
|---|---|---|---|
| Harness | **Claude Code en mode headless** (`claude -p`), un appel isolé par tâche : prompt système dédié, aucun MCP, sortie validée par JSON Schema | API directe ; un seul agent qui explore et rédige tout | Pas de clé d'API à gérer ni à commiter, sortie structurée garantie. Un agent unique perd le fil sur un gros dépôt et cite des lignes approximatives. |
| Découpage | **1 tâche = 1 fichier (tranches de 250 lignes) × 1 axe × une checklist courte**, en parallèle | « Audite ce dépôt » en un prompt | Constats précis et localisés, contexte maîtrisé, appels parallélisables. |
| Vue d'ensemble | **Cartographe** en lecture seule avant la détection | Aucune vue globale | Relie les défauts qui traversent plusieurs fichiers : valeur exécutée côté serveur, route jamais déclarée, fichier jamais chargé. |
| Faits | **Inventaire, `npm audit`, secrets recopiés, ancrage des lignes** calculés par Python | Laisser le modèle tout deviner | Le modèle ne lit ni binaires, ni bundles, ni lockfiles. Il n'invente pas de CVE et ne cite pas de mauvaise ligne. |
| Précision | **Vérificateur** : un appel par fichier, qui relit le code et rejette pièges et doublons | Publier la détection brute | Il écarte de 0 à 15 constats par dépôt. |
| Modèles | **Haiku** pour le volume, **Sonnet** pour la vérification seulement | Sonnet partout ; un modèle plus gros | Haiku trouve autant pour 2,7 fois moins cher (voir [Pourquoi un modèle léger](#pourquoi-un-modèle-léger)). |
| Couverture | **Aucun axe vide** : jusqu'à 3 candidats écartés pour *faible impact* sont repris en mineure si un axe se vide | Accepter un axe vide | Le filet ne reprend jamais un constat écarté comme piège, erreur ou doublon. |
| Hygiène | **Secrets masqués partout**, même recopiés par un agent dans une phrase | Masquer seulement les motifs connus | Les valeurs vues dans le dépôt audité sont retenues puis effacées de tous les rapports. Ce dépôt passe gitleaks sur tout son historique sans aucune fuite. |
| Généralité | **Règles génériques uniquement** dans les prompts | Ajuster les prompts aux dépôts d'essai | L'agent doit valoir sur un dépôt inconnu. |
| Sorties | **Markdown, JSON et SARIF** produits depuis les mêmes données | Un seul format | Un humain lit le Markdown, un script le JSON, GitHub et les éditeurs le SARIF. |

Démarche de mise au point, écarts devenus des règles et essai non retenu : [`docs/choix-et-demarche.md`](docs/choix-et-demarche.md).

## Questions fréquentes

**Pourquoi pas un seul agent qui audite tout le dépôt ?** Sur un gros dépôt, il perd le fil, survole et cite des lignes approximatives. De petites tâches fichier × axe donnent des constats précis, s'exécutent en parallèle et coûtent moins cher.

**Pourquoi pas le modèle local proposé (Ollama et qwen3.5:4b) ?** Nous n'avons pas eu le temps de mesurer sa qualité face aux pièges, et nous n'intégrons rien que nous n'avons pas mesuré. Tous les appels au modèle passent par `auditeur/llm.py` : c'est le seul fichier à adapter pour le brancher.

**Pourquoi pas plus de constats ?** Parce que le nombre de constats ne mesure pas la qualité d'un audit. Un réglage testé faisait trouver 2 défauts de plus sur `audit-finale`, mais signalait 2 pièges sur `audit-05-piscine` : nous l'avons annulé. Ce que l'agent rate est identifié et expliqué dans le [regard critique](#regard-critique).

**Comment évitez-vous les faux positifs ?** De trois façons :
- les prompts décrivent 30 pièges, du code correct qui a l'air fautif ;
- un vérificateur plus fort que la détection relit chaque constat dans le code ;
- la ligne de chaque constat est recalée par le code à partir de l'extrait cité.

**Comment savez-vous que les résultats sont justes ?** Chaque dépôt a été audité indépendamment par un modèle plus gros, en lecture exhaustive, et chaque désaccord a été tranché en relisant le code. L'agent retrouve de 82 à 100 % de ces défauts, sans constat posé sur un piège identifié.

**Pourquoi Haiku plutôt que Sonnet ?** Parce que la mesure le montre : à prompts identiques, Haiku trouve autant, pour 2,7 fois moins cher et 12 à 20 fois moins d'énergie par token. Sonnet est réservé à la vérification, où son jugement compte.

**Et sur un très gros dépôt ?** Les fichiers sont découpés en tranches de 250 lignes. Les binaires, `dist/` et les lockfiles sont traités par Python, sans les envoyer au modèle. Le secret recopié dans le bundle minifié d'`audit-04` est trouvé ainsi, à la ligne exacte.

**Et pour un autre langage que JavaScript ?** Les checklists sont génériques : HTML, CSS, scripts, configuration, Docker, CI. La base de vulnérabilités ne couvre que npm ; ailleurs, les dépendances vulnérables viennent des connaissances du modèle (voir [Limites connues](#limites-connues)).

**Est-ce reproductible ?** Oui : `./auditer.sh <url>` relance l'audit complet depuis un clone neuf. Le `rapport.md` et le `rapport.sarif` se régénèrent depuis `rapport.json` sans appel au modèle. Deux runs ne donnent pas exactement les mêmes constats mineurs, et les rapports publiés viennent d'un seul run, sans sélection.

**Combien ça coûte ?** 0,33 $ et 3 minutes pour `audit-finale`, 1,9 $ et 17 minutes pour les six dépôts du sujet. L'énergie est estimée entre 86 et 171 Wh pour les six dépôts (méthode EcoLogits).

## Lire un rapport

Chaque `rapport.md` contient :

1. **L'application en bref** : résumé du cartographe (stack, rôle des fichiers, ce qui est exposé).
2. **Synthèse** : nombre de constats par axe et par sévérité.
3. **Index des constats** : une ligne par constat, avec son emplacement `chemin/relatif:ligne`.
4. **Constats par axe** : extrait du code, problème, correction applicable, référence (RGAA/WCAG, OWASP, RGESN).
5. **Méthode et sobriété**, puis **Limites** : modèles, appels, tokens, coût et durée de chaque étape, et ce que l'audit n'a pas pu voir.

`rapport.json` reprend les mêmes constats. Pour chacun, `source` indique l'étape qui l'a produit (détection d'un axe, ou tâche structure), `ancrage` dit comment la ligne a été établie (extrait exact, fait déterministe, recalée) et `verification` donne l'avis du vérificateur. Le fichier ajoute les constats **rejetés à la vérification** avec leur raison, les doublons fusionnés, la carte du dépôt et l'inventaire. `rapport.md` n'est qu'une vue de `rapport.json` : il se régénère, avec le SARIF, sans appel au modèle : `python3 -m auditeur.rapport rapports/<dépôt>/rapport.json`, en gardant les mêmes constats, métriques et date.

`rapport.sarif` reprend les constats au format [SARIF 2.1.0](https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html), validé contre le schéma officiel. Chaque constat y a son emplacement, son niveau (critique = `error`, majeure = `warning`, mineure = `note`), sa correction et sa référence. Les constats de sécurité portent une `security-severity` que GitHub code scanning sait trier. Une fois téléversé sur le dépôt audité, chaque constat s'affiche en annotation sur la bonne ligne du code.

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

Installer Claude Code (macOS, Linux, WSL), puis se connecter une fois en lançant `claude` :

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Sous Windows, on peut l'installer en PowerShell avec `irm https://claude.ai/install.ps1 | iex`, puis lancer l'agent sans bash : `python -m auditeur <url>`.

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
