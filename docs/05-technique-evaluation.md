# Technique d'évaluation du jury : méthode complète

Ce document décrit, de façon exhaustive et sourcée, comment les rendus sont évalués : la procédure, la pré-correction automatique, la grille et l'algorithme exact qui calcule la note. Il sépare ce qui est **établi** (lu dans les sources) de ce qui est **déduit** et de ce qui reste **inconnu**. Résumé de la grille et stratégie de l'équipe : [`02-evaluation.md`](02-evaluation.md).

## 1. Sources

| Source | Contenu | Où la trouver |
|---|---|---|
| `notation.html` (« Espace jury ») | Procédure, glossaire, grille (critères et repères) | `https://salmon-bush-09b4a7103.8.azurestaticapps.net/notation.html` ; copie brute : [`site-source/notation.html`](site-source/notation.html) |
| `app.js`, lignes 125 à 375 | Code du formulaire : construction des lignes, stockage, **calcul du total**, récapitulatif | `https://salmon-bush-09b4a7103.8.azurestaticapps.net/app.js` |
| `index.html`, section « Les règles » | Texte des règles 01 à 06 (dont 05 et 06, cochées dans la grille) | [`site-source/index.html`](site-source/index.html) |
| `sujet.html` | Livrables, format du rapport, horaires | [`site-source/sujet.html`](site-source/sujet.html) |

Relevé du 4 décembre 2026 vers 10h40 (heure de Paris). En-tête HTTP `Last-Modified` de `notation.html` : `Fri, 04 Dec 2026 07:49:07 GMT` (8h49 à Paris) ; le contenu est identique à la copie de `site-source/`. La page porte `<meta name="robots" content="noindex, nofollow">` et n'est liée depuis aucune autre page ; elle est trouvée par le commentaire `// --- Grille de notation du jury (notation.html) ---` de `app.js` (ligne 125), script chargé par toutes les pages du site.

## 2. Déroulé

| Heure | Étape | Acteur |
|---|---|---|
| 17h00 | Fin des commits. Seul compte **le dernier commit poussé avant 17h00** (règle 06). | équipes |
| après 17h00 | Inspection automatique de tous les dépôts et pré-correction (section 3) | kit de l'orga |
| ensuite | Lecture de la fiche, validation de la pré-correction, parcours du dépôt, saisie de la grille (sections 4 à 6) | jury |
| ensuite | Capture d'écran du récapitulatif de la grille, publiée dans le groupe Teams « Jury Hackaton EPITECH » avec le nom de l'équipe | jury |
| 17h30 | Résultats, trophée et médailles | orga |

Il n'y a **ni démo ni présentation** : seul le contenu du dépôt au commit évalué est lu.

## 3. Pré-correction automatique (kit `audit-kit-orga`)

### 3.1 Inspection

Commande lancée par l'orga : `python3 outils/inspecter_depots.py equipes.toml` (`equipes.toml` liste les dépôts des équipes). Le script :

1. clone chaque dépôt et se place sur le dernier commit avant 17h ;
2. écrit une fiche par équipe dans `fiches/`, une synthèse dans `fiches/index.md`, et une fiche de résultats par équipe et par dépôt audité, `fiches/<équipe>-<dépôt>.md`.

La page précise que le script « relève des faits et pré-corrige les résultats ; la note reste celle du jury ».

### 3.2 Contenu de la fiche

| Rubrique | Ce qui est relevé |
|---|---|
| Rendu | Commit évalué ; commits arrivés après la limite |
| Agent | Harness et modèles **détectés** ; fichiers de prompts et de configuration ; README |
| Résultats | Fichiers de résultats repérés et **rattachés au dépôt audité** ; leur pré-correction : une **estimation de note sur 110** et une liste de défauts à valider |
| Hygiène | Secrets trouvés par **gitleaks** ; fichiers commités par erreur |
| Alerte | « Texte adressé à l'évaluateur » : tentative d'influencer un correcteur automatique. La page indique que le jury n'en tient pas compte pour la note. |

### 3.3 Mécanisme de correspondance

Le format des résultats est libre (Markdown, tableau, JSON, HTML…). Le kit **ne lit pas les phrases** : il repère les **fichiers et lignes cités** et les compare à un **corrigé** par dépôt (exemple donné : `answers/audit-finale.toml`). Chaque défaut du corrigé reçoit l'un de trois statuts :

| Statut | Condition |
|---|---|
| ✅ probable | bon fichier, bonne ligne, bon sujet |
| 🟡 à vérifier | le fichier est cité, mais la ligne ou le sujet ne suffisent pas |
| ❌ absent | défaut non retrouvé |

Le jury valide la liste en lisant l'extrait cité et coche ou décoche chaque défaut ; l'estimation n'est qu'un point de départ. L'**estimation validée** (sur 110) est celle qui entre dans la grille.

Si un fichier de résultats n'est pas rattaché automatiquement à un dépôt, la pré-correction est lancée à la main : `python3 outils/corriger.py answers/audit-finale.toml chemin/vers/resultats.md`.

### 3.4 Ce que le kit ne vérifie pas

- La **gravité** : en format libre, elle n'est pas contrôlée automatiquement ; le jury en juge dans le critère « Rapport exploitable ».
- Les **constats hors grille** (absents du corrigé) : ce peut être un faux positif, ou un vrai problème que l'orga a oublié. Dans ce dernier cas, l'équipe n'est pas pénalisée et le problème est remonté à l'orga.

## 4. Parcours du dépôt par le jury

D'après la page, « l'outil d'IA est libre : on évalue ce que l'équipe en a fait ». Points examinés :

1. **Harness et modèle** : lesquels, pourquoi, et si le choix est proportionné à la tâche.
2. **Configuration de l'agent** : versionnée et lisible (prompts, outils, sous-agents, commandes).
3. **Reproductibilité** : le README suffit pour relancer l'agent sur un autre dépôt.
4. **Exploration** : tri des fichiers (binaires, `dist/`, lockfiles), découpage en tâches, gestion du contexte.
5. **Résultats** : **trois constats tirés au hasard**, jugés sur trois questions : justes ? localisés ? correction actionnable ?

## 5. La grille

### 5.1 Champs globaux

| Champ | Type | Rôle dans le calcul |
|---|---|---|
| Équipe | texte | identifiant de la grille |
| Membre du jury | texte | affiché seulement |
| Harness et modèle | texte libre (exemple pré-rempli : « OpenCode + qwen3.5:4b ») | affiché seulement |
| Estimation · finale | nombre de 0 à 110, au dixième, « validée » | affiché seulement ; sert de repère au critère « Résultats sur la finale » |
| Estimation · audit-05 | nombre de 0 à 110, au dixième, « validée » | affiché seulement ; **aucun critère n'y renvoie explicitement** |
| Pièges signalés (faux positifs) | entier ≥ 0 | affiché seulement ; sert de repère au critère « Précision » |
| Rapport sur les trois axes (règle 05) | case à cocher | avertissement seulement (voir 6.3) |
| Rendu dans les temps (règle 06) | case à cocher | avertissement seulement (voir 6.3) |

### 5.2 Critères notés

Chaque critère reçoit des **points de 0 à 5** (liste : vide, 0, 1, 2, 3, 4, 5), de l'**originalité de 0 à 2** (« quand l'équipe a trouvé une approche qui sort du lot ») et un commentaire libre. La page précise que les repères sont indicatifs et que le jury reste souverain.

| # | Critère (clé interne) | Groupe | Repère, tel que publié |
|---|---|---|---|
| 1 | Résultats sur la finale (`resultats`) | principal | Vrais défauts sur les 3 axes, situés (fichier, ligne). Estimation validée : 5 si ≥ 60, 4 ≥ 45, 3 ≥ 30, 2 ≥ 15, 1 en dessous, 0 si un axe vide. |
| 2 | Précision (`precision`) | principal | Peu de faux positifs : 5 si aucun piège signalé, −1 par piège confirmé. |
| 3 | Rapport exploitable (`rapport`) | principal | Format libre mais lisible : constats situés et classés par axe, gravité juste, trois corrections tirées au hasard justes. |
| 4 | Harness et configuration (`harness`) | principal | Choix justifié, configuration versionnée et lisible (prompts, outils, sous-agents), reproductible. |
| 5 | Autonomie (`autonomie`) | secondaire | Une commande lance l'agent jusqu'aux résultats, sans intervention ni retouche à la main. |
| 6 | Exploration maîtrisée (`exploration`) | secondaire | Tri des fichiers, découpage en tâches, contexte tenu. |
| 7 | Sobriété (`sobriete`) | secondaire | Durée, nombre d'appels, taille du modèle proportionnée : le green IT appliqué à l'agent. |
| 8 | Qualité du dépôt (`depot`) | secondaire | README, code lisible, aucun secret commité. |
| 9 | Choix expliqués (`demo`) | secondaire | Le dépôt explique les choix techniques et assume les limites de l'agent. |

La clé interne `demo` du critère 9 est probablement un reste d'un ancien critère « démo », supprimé puisqu'il n'y a pas de démo (déduction).

### 5.3 Bonus d'originalité libres

Deux lignes « Idée 1 » et « Idée 2 » : un texte libre et des points de 0 à 5 chacune (« jusqu'à 5 points par idée »).

### 5.4 Barèmes chiffrés des deux premiers critères

Résultats sur la finale, d'après l'estimation validée sur 110 :

| Estimation validée | Points | Équivalent en % de 110 |
|---|---|---|
| un axe vide (quel que soit le score) | **0** | — |
| ≥ 60 | 5 | ≥ 54,5 % |
| ≥ 45 | 4 | ≥ 40,9 % |
| ≥ 30 | 3 | ≥ 27,3 % |
| ≥ 15 | 2 | ≥ 13,6 % |
| < 15 | 1 | < 13,6 % |

Précision : `points = 5 − (nombre de pièges confirmés)`, borné à 0 puisque la liste ne propose pas de valeur négative.

## 6. Algorithme de calcul (code de `app.js`)

### 6.1 Total

Pour chaque critère *c* (9 critères) et chaque bonus *b* (2 bonus), une valeur vide compte 0 (`parseFloat`, puis 0 si `NaN`) :

```
principal   = Σ points(c) pour les 4 critères principaux     (max 20)
secondaire  = Σ points(c) pour les 5 critères secondaires    (max 25)
originalite = Σ orig(c)   pour les 9 critères                (max 18)
bonus       = Σ points(b) pour les 2 bonus                   (max 10)
total       = principal + secondaire + originalite + bonus   (max 73)
```

Établi par lecture du code :

- **Aucune pondération** : un point de « Sobriété » vaut un point de « Précision ». Le groupe « principal » ne sert qu'à afficher le libellé en gras dans le graphique et à séparer les deux sous-totaux.
- Les estimations sur 110, le nombre de pièges et les deux cases de règles **n'entrent pas dans la somme** : ils sont saisis et affichés, et le jury les traduit lui-même en points via les repères.

### 6.2 Récapitulatif (ce que reçoit l'orga)

La capture d'écran contient : équipe, membre du jury, date et heure, harness et modèle, **total**, sous-totaux (« Principaux x / 20 · Secondaires y / 25 · Originalité +o · Bonus +b »), estimations du kit (finale et audit-05 sur 110, pièges signalés), état des règles 05 et 06, graphique des points par critère sur 5 (avec l'originalité), et la liste des commentaires et des bonus.

### 6.3 Règles 05 et 06

- Règle 05, « Les trois axes comptent » : accessibilité, sécurité et green IT sont tous couverts.
- Règle 06, « Le rendu » : dernier commit poussé avant 17h00.

Une case non cochée affiche « ⚠ Règle(s) non validée(s) : 05, 06 » ; sinon « ✓ Règles 05 et 06 validées ». Le code ne retire aucun point. En pratique, un axe vide met déjà le critère 1 à 0 selon son repère, et un commit postérieur à 17h n'est pas celui que le kit évalue.

### 6.4 Stockage

Chaque grille est enregistrée dans le navigateur du juré (`localStorage`, clé `oa-notation`), indexée par le nom d'équipe en minuscules sans espaces de bord. Rien n'est envoyé à un serveur ; la transmission à l'orga se fait uniquement par la capture d'écran.

## 7. Ce qui reste inconnu

| Question | Ce qu'on sait |
|---|---|
| Contenu du corrigé (`answers/*.toml`) | Rien, hors le nom du fichier de la finale |
| Répartition des 110 points (par défaut, par axe, par gravité) | Inconnue |
| Tolérance sur le numéro de ligne pour un ✅ | Inconnue : le statut 🟡 existe pour un fichier cité avec une ligne ou un sujet insuffisants |
| Façon dont un fichier de résultats est « rattaché » à un dépôt | Inconnue ; un rattachement manuel existe en secours |
| Poids réel de l'estimation sur audit-05 | Aucun critère n'y renvoie ; elle peut éclairer « Précision » (dépôt riche en pièges) ou « Rapport exploitable », au jugement du jury |
| Nombre de jurés par équipe et agrégation de plusieurs grilles | Non précisés |
| Critères d'attribution de l'originalité et des bonus | Seulement « une approche qui sort du lot » |

## 8. Auto-évaluation : appliquer la même méthode à notre dépôt

Procédure reproductible, alignée sur les sections 3 à 6 :

1. Se placer sur le dernier commit poussé et vérifier qu'il précède 17h00 (`git log -1 --format=%cI origin/main`).
2. Vérifier la présence des rapports dans un dossier par dépôt (`rapports/audit-finale/`, `rapports/audit-05-piscine/`) et que **chaque axe** a au moins un constat dans chacun.
3. Lancer `gitleaks detect` sur le dépôt : zéro secret attendu (critère 8).
4. Pour un échantillon de constats, vérifier dans le code audité (`work/depots/<dépôt>/`) que le `fichier:ligne` cité pointe bien sur l'extrait décrit (critère 1, et estimation du kit).
5. Compter les constats qui visent un piège connu (liste dans `prompts/commun.md`, section « Pièges ») : chaque piège fait perdre un point au critère 2.
6. Tirer trois constats au hasard et juger : juste ? localisé ? correction actionnable ? gravité cohérente avec le barème (critère 3) ?
7. Relire le README comme un juré : harness, modèles et pourquoi ; configuration versionnée ; commande unique ; chiffres de sobriété ; limites (critères 4 à 9).
8. Remplir la grille de `notation.html` en local avec ces constats et noter le total sur 73.
