# Technique d'évaluation du jury : méthode complète

Ce document décrit, de façon sourcée, comment les rendus sont évalués : la procédure, la pré-correction automatique, la grille et l'algorithme qui calcule le total. Chaque point est marqué comme **établi** (lu dans une source citée), **déduit** (raisonnement de l'équipe) ou **inconnu**. Sans mention, une affirmation est établie. Résumé de la grille et stratégie de l'équipe : [`02-evaluation.md`](02-evaluation.md).

## 1. Sources

| Source | Contenu | Copie dans le dépôt |
|---|---|---|
| `notation.html` (page « Espace jury ») | Procédure, glossaire, grille (critères et repères) | [`site-source/notation.html`](site-source/notation.html) |
| `app.js`, lignes 125 à 368 | Code du formulaire de la grille : construction des lignes, stockage, **calcul du total**, récapitulatif | [`site-source/app.js`](site-source/app.js) |
| `styles.css`, `favicon.svg` | Mise en forme ; rien qui touche à la notation | [`site-source/styles.css`](site-source/styles.css), [`site-source/favicon.svg`](site-source/favicon.svg) |
| `index.html`, section « Les règles » | Texte des règles 01 à 06 (05 et 06 sont cochées dans la grille) | [`site-source/index.html`](site-source/index.html) |
| `sujet.html` | Livrables, format du rapport, horaires | [`site-source/sujet.html`](site-source/sujet.html) |

Site : `https://salmon-bush-09b4a7103.8.azurestaticapps.net/`. Relevé le 4 décembre 2026 à 10h41 (heure de Paris). L'en-tête HTTP `Last-Modified` de `notation.html`, `app.js` et `styles.css` vaut `Fri, 04 Dec 2026 07:49:07 GMT`, soit 8h49 à Paris : le site peut encore changer dans la journée.

La page `notation.html` est publique, sans authentification. Elle porte `<meta name="robots" content="noindex, nofollow">` et aucune autre page du site n'y renvoie. Son nom apparaît dans un commentaire de `app.js` (ligne 125), script commun à toutes les pages. Les copies de `site-source/` forment un ensemble autonome : `notation.html` ouverte dans un navigateur depuis ce dossier affiche la grille fonctionnelle.

## 2. Déroulé

| Heure | Étape | Acteur |
|---|---|---|
| 17h00 | Fin des commits. Seul compte le **dernier commit poussé avant 17h00** (règle 06). | équipes |
| après 17h00 | Inspection automatique de tous les dépôts et pré-correction (section 3) | kit de l'orga |
| ensuite | Lecture de la fiche, validation de la pré-correction, parcours du dépôt, saisie de la grille (sections 4 à 6) | jury |
| ensuite | Capture d'écran du récapitulatif de la grille, publiée dans le groupe Teams du jury, « Jury Hackaton EPITECH », avec le nom de l'équipe en message | jury |
| 17h30 | Résultats, trophée et médailles | orga |

Il n'y a ni démo ni présentation : seul le contenu du dépôt au commit évalué est lu. D'après `sujet.html`, le jury évalue les rapports générés sur **les deux dépôts** `audit-finale` et `audit-05-piscine`, et lit en premier celui d'`audit-finale`.

## 3. Pré-correction automatique (kit `audit-kit-orga`)

### 3.1 Inspection

Commande lancée par l'orga : `python3 outils/inspecter_depots.py equipes.toml`, où `equipes.toml` liste les dépôts des équipes. Selon la page, le script :

1. clone chaque dépôt et se place sur le dernier commit avant 17h ;
2. écrit une fiche par équipe dans `fiches/` et une synthèse dans `fiches/index.md` ;
3. « relève des faits et pré-corrige les résultats ; la note reste celle du jury ».

La page cite aussi des fiches de résultats par équipe et par dépôt, `fiches/<équipe>-<dépôt>.md`, sans dire quel script les écrit. Qu'elles viennent de `inspecter_depots.py` est une **déduction**.

### 3.2 Rubriques de la fiche

| Rubrique | Ce qui est relevé |
|---|---|
| Rendu | Commit évalué ; commits arrivés après la limite |
| Agent | Harness et modèles **détectés** ; fichiers de prompts et de configuration ; README |
| Résultats | Fichiers de résultats repérés et **rattachés au dépôt audité** ; leur pré-correction : « une estimation de note et une liste à valider ». L'échelle sur 110 vient des libellés de la grille (« /110, validée »). |
| Hygiène | Secrets trouvés par **gitleaks** ; fichiers commités par erreur |
| Alerte | Rubrique intitulée « Texte adressé à l'évaluateur », définie comme une tentative d'influencer un correcteur automatique. La page demande au jury de ne pas en tenir compte pour la note ; elle n'indique aucune sanction chiffrée. |

### 3.3 Mécanisme de correspondance

Le format des résultats est libre (Markdown, tableau, JSON, HTML…). Le kit **ne lit pas les phrases**. Il repère les **fichiers et lignes cités** et les compare à un **corrigé** propre à chaque dépôt ; l'exemple donné est `answers/audit-finale.toml`. Chaque défaut du corrigé reçoit l'un de trois statuts :

| Statut | Condition |
|---|---|
| ✅ probable | bon fichier, bonne ligne, bon sujet |
| 🟡 à vérifier | le fichier est cité, mais la ligne ou le sujet ne suffisent pas |
| ❌ absent | défaut non retrouvé |

Le jury valide la liste en lisant l'extrait cité, coche ou décoche chaque défaut. L'estimation n'est qu'un point de départ. L'estimation validée, sur 110, est celle que le jury saisit dans la grille : c'est un champ affiché, hors du total (voir 6.1).

Si un fichier de résultats n'est pas rattaché automatiquement à un dépôt, la page prévoit de lancer la pré-correction à la main : `python3 outils/corriger.py answers/audit-finale.toml chemin/vers/resultats.md`.

### 3.4 Glossaire de la page (cité)

- **Piège** : « Un code correct qui a l'air fautif, placé exprès dans les dépôts (image décorative avec `alt=""`, requête SQL paramétrée, clé d'exemple dans `.env.example`…). « Pièges signalés » compte ceux que l'agent a rapportés comme des problèmes : chacun est un faux positif, il coûte des points. »
- **Gravité** : le niveau donné à chaque constat, « critique (exploitable ou bloquant), majeure, mineure ». Selon la page, « le corrigé a les siens ; une injection SQL classée « mineure » est une gravité fausse ». Le kit ne la vérifie pas en format libre ; le jury en juge dans « Rapport exploitable ».
- **Hors grille** : « Un problème signalé qui n'est pas dans le corrigé. Ce peut être un faux positif… ou un vrai problème que l'orga a oublié. » Dans ce dernier cas, la page demande au jury de ne pas pénaliser l'équipe et de signaler le problème ; elle ne précise pas à qui.

## 4. Parcours du dépôt par le jury

La page pose le principe : « L'outil d'IA est libre : on évalue ce que l'équipe en a fait. » Elle énumère les points examinés :

1. **Harness et modèle** : lesquels, pourquoi, et si le choix est proportionné à la tâche.
2. **Configuration de l'agent** : versionnée et lisible (prompts, outils, sous-agents, commandes).
3. **Reproductibilité** : le README suffit pour relancer l'agent sur un autre dépôt.
4. **Exploration** : tri des fichiers (binaires, `dist/`, lockfiles), découpage en tâches, gestion du contexte.
5. **Résultats** : trois constats tirés au hasard, jugés justes ou non, localisés ou non, avec ou sans correction actionnable.

## 5. La grille

### 5.1 Éléments du formulaire

| Élément | Type et bornes | Rôle dans le calcul |
|---|---|---|
| Équipe | texte | identifiant de la grille enregistrée |
| Membre du jury | texte | affiché seulement |
| Harness et modèle | texte libre ; texte indicatif (`placeholder`, champ vide par défaut) « ex. OpenCode + qwen3.5:4b » | affiché seulement |
| Grilles enregistrées | liste déroulante | recharge la grille d'une équipe |
| Estimation · finale | nombre, `min=0`, `max=110`, `step=0.1`, libellé « /110, validée » | affiché seulement ; repère du critère « Résultats sur la finale » |
| Estimation · audit-05 | nombre, `min=0`, `max=110`, `step=0.1`, libellé « /110, validée » | affiché seulement ; aucun critère n'y renvoie explicitement |
| Pièges signalés (faux positifs) | entier, `min=0`, `step=1` | affiché seulement ; repère du critère « Précision » |
| Rapport sur les trois axes (règle 05) | case à cocher | message d'état seulement (voir 6.3) |
| Rendu dans les temps (règle 06) | case à cocher | message d'état seulement (voir 6.3) |
| Boutons « Nouvelle équipe » et « Effacer cette grille » | actions | voir 6.4 |

### 5.2 Critères notés

Chaque critère reçoit trois saisies :
- des **points** : liste déroulante proposant vide, 0, 1, 2, 3, 4 ou 5 ;
- de l'**originalité** : vide, 0, 1 ou 2, « quand l'équipe a trouvé une approche qui sort du lot » ;
- un commentaire libre.

La page précise : « Les repères sont indicatifs : le jury reste souverain. »

| # | Critère (clé `data-critere`) | Groupe | Repère, tel que publié |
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

La clé `demo` du critère 9 est probablement le reste d'un ancien critère « démo », retiré puisqu'il n'y a pas de démo (**déduction**).

### 5.3 Bonus d'originalité libres

Deux lignes, avec les textes indicatifs (`placeholder`) « Idée 1 » et « Idée 2 ». Chacune a un texte libre et des points de 0 à 5, « jusqu'à 5 points par idée ».

### 5.4 Barèmes chiffrés des deux premiers critères

**Résultats sur la finale**, d'après l'estimation validée sur 110 (les pourcentages sont calculés par l'équipe) :

| Estimation validée | Points | Seuil en % de 110 |
|---|---|---|
| un axe vide (quel que soit le score) | **0** | — |
| ≥ 60 | 5 | ≥ 54,5 % |
| ≥ 45 | 4 | ≥ 40,9 % |
| ≥ 30 | 3 | ≥ 27,3 % |
| ≥ 15 | 2 | ≥ 13,6 % |
| < 15 | 1 | < 13,6 % |

**Précision** : le seul volet chiffré du repère est `points = 5 − nombre de pièges confirmés`, borné à 0 puisque la liste ne propose aucune valeur négative. Le repère parle plus largement de « peu de faux positifs » : d'autres faux positifs, hors grille, peuvent aussi peser dans le jugement du jury.

## 6. Algorithme de calcul (code de `app.js`)

### 6.1 Total

Pour chaque critère *c* (9 critères) et chaque bonus *b* (2 bonus), une saisie vide compte 0 : la fonction `nb` applique `parseFloat`, puis renvoie 0 si le résultat est `NaN`.

```
principal   = Σ points(c) pour les 4 critères principaux     (max 20)
secondaire  = Σ points(c) pour les 5 critères secondaires    (max 25)
originalite = Σ orig(c)   pour les 9 critères                (max 18)
bonus       = Σ points(b) pour les 2 bonus                   (max 10)
total       = principal + secondaire + originalite + bonus   (max 73, déduit des bornes)
```

D'après la lecture du code :
- **Aucune pondération** : un point de « Sobriété » vaut un point de « Précision ». Le groupe « principal » sert seulement à séparer les deux sous-totaux et à mettre le libellé en gras dans le graphique (classe `g-svg-principal`).
- Les estimations sur 110, le nombre de pièges et les deux cases de règles **n'entrent pas dans la somme**. Ils sont saisis et affichés ; le jury les traduit lui-même en points à l'aide des repères.
- Le total s'affiche sous la forme « *N* points », sans dénominateur.

Ce qui précède décrit le formulaire. Comment les totaux servent ensuite à désigner les gagnants n'est pas documenté (section 7).

### 6.2 Contenu du récapitulatif capturé

Le récapitulatif comprend :
- l'équipe et le membre du jury ;
- la date et l'heure de **l'affichage** du récapitulatif, pas celles de l'enregistrement ;
- le champ « Harness et modèle » ;
- le **total** et les sous-totaux, sous la forme « Principaux x / 20 · Secondaires y / 25 · Originalité +o · Bonus +b » ;
- les estimations du kit : finale et audit-05 sur 110, pièges signalés ;
- l'état des règles 05 et 06 ;
- un graphique des points par critère sur 5, avec l'originalité ;
- la liste des commentaires et des bonus.

### 6.3 Règles 05 et 06

Texte de `index.html` :
- **Règle 05, « Les trois axes comptent »** : « Accessibilité, sécurité, green IT : le rapport de vos agents couvre les trois, pas seulement votre préféré. »
- **Règle 06, « Le rendu »** : « Dernier commit poussé avant 17h00 sur votre dépôt GitHub : c'est lui qui est évalué. Il contient le code de vos agents et les résultats de vos prompts. Pas de démo ni de présentation. »

Dans le code, le récapitulatif affiche « ⚠ Règle(s) non validée(s) : » suivi des numéros des seules cases non cochées (05, 06, ou « 05, 06 »). Si les deux sont cochées, il affiche « ✓ Règles 05 et 06 validées ». Aucun point n'est retiré par le code.

Deux conséquences sont des **déductions** :
- un axe vide dans le rapport sur la finale met déjà le critère 1 à 0 selon son repère, alors qu'un axe vide sur `audit-05-piscine` ne touche pas le critère 1 mais fait échouer la règle 05 ;
- un commit postérieur à 17h n'est pas celui que le kit évalue.

Les conséquences d'une règle non validée, au-delà de ce message, sont **inconnues** (section 7).

### 6.4 Stockage

Chaque grille est enregistrée dans le navigateur du juré, en `localStorage` sous la clé `oa-notation`. Les grilles y sont indexées par le nom d'équipe, mis en minuscules et sans espaces aux extrémités. Comportement du code :
- rien n'est enregistré tant que le nom d'équipe est vide ;
- renommer l'équipe supprime l'entrée sous l'ancien nom ;
- au chargement, la dernière grille modifiée est rechargée.

Rien n'est envoyé à un serveur : la seule transmission est la capture d'écran publiée dans le groupe Teams du jury.

## 7. Ce qui reste inconnu

| Question | Ce que disent les sources |
|---|---|
| Contenu du corrigé (`answers/*.toml`) | Une liste de défauts par dépôt, chacun avec au moins un fichier, une ligne, un sujet et une gravité. Le contenu lui-même est inconnu. |
| Répartition des 110 points (par défaut, par axe, par gravité) | Inconnue |
| Tolérance sur le numéro de ligne pour obtenir ✅ | Inconnue. Le statut 🟡 couvre un fichier cité avec une ligne ou un sujet insuffisants. |
| Façon dont un fichier de résultats est « rattaché » à un dépôt | Inconnue. Un rattachement manuel est prévu en secours. |
| Poids du rapport sur `audit-05-piscine` | Il est évalué (`sujet.html`) et son estimation figure dans la grille, mais aucun critère n'y renvoie explicitement. Il peut éclairer « Précision » (dépôt riche en pièges) ou « Rapport exploitable », au jugement du jury (**déduction**). |
| Conséquence d'une règle 05 ou 06 non validée | Seul le message d'avertissement est documenté |
| Nombre de jurés par équipe, agrégation de plusieurs grilles, désignation des gagnants, départage | Non précisés |
| Critères d'attribution de l'originalité et des bonus | Seulement « une approche qui sort du lot » |

## 8. Vérifications internes de l'équipe avant le rendu

Pour notre propre contrôle qualité, nous confrontons notre dépôt aux mêmes repères, dans cet ordre :

1. **Heure du rendu.** Nous récupérons `main` et lisons la date du dernier commit à l'heure de Paris :
   ```bash
   git fetch origin && TZ=Europe/Paris git log -1 --date=iso-local --format=%cd origin/main
   ```
   La règle porte sur le **push** avant 17h00 : la date du commit n'en est qu'un indice.
2. **Rapports et axes.** Nous vérifions la présence de `rapports/audit-finale/` et `rapports/audit-05-piscine/`, et qu'aucun axe n'est vide dans l'un ou l'autre (critère 1 et règle 05).
3. **Secrets.** Nous passons `gitleaks detect` sur le dépôt, en local ; l'outil doit être installé au préalable. Résultat attendu : zéro secret (critère 8).
4. **Lignes citées.** Sur un échantillon de constats, nous vérifions dans le code audité (`work/depots/<dépôt>/`) que chaque `fichier:ligne` pointe sur l'extrait décrit, puisque c'est ce que compare le kit.
5. **Pièges.** Nous cherchons les constats qui visent un piège supposé. Les exemples établis par la page sont l'image décorative avec `alt=""`, la requête SQL paramétrée et la clé d'exemple dans `.env.example` ; notre liste plus large d'hypothèses est la section « Pièges » de `prompts/commun.md`.
6. **Qualité des constats.** Sur trois constats tirés au hasard, nous contrôlons qu'ils sont justes et localisés, que la correction est actionnable, et que la sévérité suit la définition de la page (critique = exploitable ou bloquant) et le barème de sévérité de `prompts/commun.md`.
7. **README.** Nous contrôlons que le README présente le harness, les modèles et leurs raisons, la configuration versionnée, la commande unique, les chiffres de sobriété et les limites (critères 4 à 9).
