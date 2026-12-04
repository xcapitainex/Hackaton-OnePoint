# Rapport d'audit : `audit-05-piscine`

Dépôt audité : https://github.com/RoxaneGall/audit-05-piscine · commit `27b258a` · généré le 04/12/2026 11:41 (heure de Paris) par le workflow agentique de ce dépôt, sans retouche manuelle.

## L'application en bref

Application Node.js/Express (CommonJS, Node ≥ 20) de la piscine des Tilleuls : une page statique d'horaires, d'affluence et de réservation de créneaux de nage, servie depuis public/, avec une API JSON sous /api/auth et /api/creneaux. La persistance repose sur SQLite via better-sqlite3 (data/piscine.db), l'authentification sur des JWT HS256 signés avec bcrypt pour les mots de passe, et le serveur écoute uniquement sur 127.0.0.1. Le README indique « projet pédagogique : ne pas déployer ». Il n'y a pas de CI dans le dépôt, et les tests (tests/creneaux.test.js) ne importent aucun code de l'application. Le code ne contient aucune insertion de créneaux ni aucune mise à jour de affluence.presents : l'affluence reste figée à 0 et la liste de créneaux est vide tant qu'on ne les seed pas à la main.

## Synthèse

| Axe | 🔴 Critique | 🟠 Majeure | 🟡 Mineure | Total |
|---|---|---|---|---|
| Accessibilité | 0 | 2 | 1 | **3** |
| Sécurité | 0 | 4 | 3 | **7** |
| Green IT | 0 | 1 | 3 | **4** |
| **Total** | 0 | 7 | 7 | **14** |

## Index des constats

| # | Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|---|
| 1 | Accessibilité | 🟠 majeure | `public/css/style.css:20` | Indicateur de focus de contraste insuffisant sur fond blanc |
| 2 | Accessibilité | 🟠 majeure | `public/index.html:68` | Plan d'accès sans attribut alt |
| 3 | Accessibilité | 🟡 mineure | `public/js/app.js:50` | Message de résultat de réservation écrasé par le rafraîchissement automatique de l'affluence |
| 4 | Sécurité | 🟠 majeure | `package.json:18` | Middleware compression vulnérable à un déni de service (fuite mémoire) |
| 5 | Sécurité | 🟠 majeure | `package.json:19` | Express résolu avec des dépendances transitives vulnérables et sans lockfile |
| 6 | Sécurité | 🟠 majeure | `scripts/initialiser.js:7` | Table reservations sans contrainte d'unicité ni clé étrangère |
| 7 | Sécurité | 🟠 majeure | `src/routes/creneaux.js:30` | Un même nageur peut réserver plusieurs fois le même créneau |
| 8 | Sécurité | 🟡 mineure | `src/routes/auth.js:18` | Énumération des comptes par temps de réponse à la connexion |
| 9 | Sécurité | 🟡 mineure | `src/routes/auth.js:20` | Jeton de session valable 30 jours sans possibilité de révocation |
| 10 | Sécurité | 🟡 mineure | `src/routes/creneaux.js:27` | Réservation possible sur un créneau déjà passé |
| 11 | Green IT | 🟠 majeure | `public/js/app.js:58` | Polling de l'affluence maintenu même onglet masqué |
| 12 | Green IT | 🟡 mineure | `src/routes/creneaux.js:12` | Liste des créneaux recompilée à chaque requête |
| 13 | Green IT | 🟡 mineure | `src/routes/creneaux.js:21` | Requête d'affluence recompilée à chaque appel de la route |
| 14 | Green IT | 🟡 mineure | `src/routes/creneaux.js:27` | Instructions de réservation recompilées à chaque réservation |

## Accessibilité

### 1. 🟠 [MAJEURE] Indicateur de focus de contraste insuffisant sur fond blanc

- **Emplacement** : `public/css/style.css:20`

- **Extrait** : `outline: 3px solid #f2a900;`
- **Problème** : La couleur d'indicateur #f2a900 contraste à environ 2,0:1 avec le fond blanc de body (variable --fond), donc sous le seuil de 3:1 exigé pour un indicateur de focus. Sur les boutons de créneaux, dessinés sur ce fond blanc, le focus clavier est peu visible.
- **Correction** : outline: 3px solid #9a6700; (contraste d'environ 4,9:1 sur blanc) et, pour l'en-tête bleu, ajouter : .entete :focus-visible { outline-color: #fff; } (contraste d'environ 8,7:1 sur --bleu)
- **Référence** : RGAA 10.7 / WCAG 2.2 1.4.11 Contraste non textuel, WCAG 2.4.7 Focus visible

### 2. 🟠 [MAJEURE] Plan d'accès sans attribut alt

- **Emplacement** : `public/index.html:68`

- **Extrait** : `<img src="img/plan.svg" width="480" height="300">`
- **Problème** : Le plan est une image porteuse d'information (localisation de la piscine) mais n'a aucun attribut alt : les lecteurs d'écran annoncent un nom de fichier ou rien, et l'utilisateur n'a pas d'équivalent textuel du plan hors de la phrase de la ligne 67, qui ne décrit ni le cheminement ni le repère visuel.
- **Correction** : &lt;img src="img/plan.svg" alt="Plan d'accès : piscine au 12 avenue des Tilleuls, arrêt de bus « Piscine » des lignes 21 et 64" width="480" height="300"&gt;
- **Référence** : RGAA 4 1.1 / WCAG 2.2 1.1.1 Contenu non textuel

### 3. 🟡 [MINEURE] Message de résultat de réservation écrasé par le rafraîchissement automatique de l'affluence

- **Emplacement** : `public/js/app.js:50`

- **Extrait** : `document.getElementById("texte-affluence").textContent =`
- **Problème** : Le message « Créneau réservé. » est écrit dans #texte-affluence, zone que chargerAffluence réécrit à chaque appel (public/js/app.js:11, et toutes les 60 secondes via public/js/app.js:58). Le résultat peut donc disparaître aussitôt, et un lecteur d'écran ne l'annonce pas de façon fiable.
- **Correction** : Écrire le résultat dans un élément de statut dédié, distinct de l'affluence, par exemple un `<p role="status">` placé au-dessus de la liste, que chargerAffluence ne réécrit jamais : `statutReservation.textContent = reponse.ok ? "Créneau réservé." : "Ce créneau n'est plus disponible.";`
- **Référence** : RGAA 7.5 / WCAG 4.1.3 Messages d'état


## Sécurité

### 4. 🟠 [MAJEURE] Middleware compression vulnérable à un déni de service (fuite mémoire)

- **Emplacement** : `package.json:18`

- **Extrait** : `"compression": "1.7.5",`
- **Problème** : La version 1.7.5 de compression est touchée par GHSA-vc2v-76pw-4v95 (versions antérieures à 1.8.2) : une fermeture prématurée de la réponse provoque une fuite mémoire exploitable en déni de service. Le paquet est aussi tiré par on-headers, dont la version résolue est vulnérable.
- **Correction** : "compression": "1.8.2", puis npm install pour mettre à jour package-lock.json et relancer npm audit
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components / GHSA-vc2v-76pw-4v95

### 5. 🟠 [MAJEURE] Express résolu avec des dépendances transitives vulnérables et sans lockfile

- **Emplacement** : `package.json:19`

- **Extrait** : `"express": "`
- **Problème** : express@4.21.2 installe, via body-parser, qs et path-to-regexp, des versions présentant des avis de sécurité connus (déni de service et ReDoS sur le traitement des requêtes). Comme le dépôt n'a pas de lockfile, chaque installation peut résoudre ces transitives différemment, et express est utilisé dans src/server.js:1, src/routes/auth.js:1 et src/routes/creneaux.js:1.
- **Correction** : Mettre à jour express vers la dernière version 4.x (npm install express@^4.21.2 --save puis npm audit fix) et committer le fichier package-lock.json pour figer les versions transitives.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components

### 6. 🟠 [MAJEURE] Table reservations sans contrainte d'unicité ni clé étrangère

- **Emplacement** : `scripts/initialiser.js:7`

- **Extrait** : `CREATE TABLE IF NOT EXISTS reservations (id INTEGER PRIMARY KEY`
- **Problème** : Rien en base n'empêche un même nageur de réserver deux fois le même créneau, ni de référencer un créneau ou un nageur inexistant, car creneau_id et nageur_id sont de simples INTEGER sans UNIQUE ni REFERENCES. Les contrôles éventuels dans la couche applicative ne suffisent pas à garantir l'intégrité des réservations.
- **Correction** : CREATE TABLE IF NOT EXISTS reservations (id INTEGER PRIMARY KEY, creneau_id INTEGER NOT NULL REFERENCES creneaux(id), nageur_id INTEGER NOT NULL REFERENCES nageurs(id), UNIQUE (creneau_id, nageur_id)); puis, pour une base existante : CREATE UNIQUE INDEX IF NOT EXISTS idx_reservations_unique ON reservations(creneau_id, nageur_id);
- **Référence** : OWASP A04:2021 Insecure Design (logique métier et intégrité des données)

### 7. 🟠 [MAJEURE] Un même nageur peut réserver plusieurs fois le même créneau

- **Emplacement** : `src/routes/creneaux.js:30`

- **Extrait** : `db.prepare("INSERT INTO reservations (creneau_id, nageur_id) VALUES (?, ?)")`
- **Problème** : La transaction `reserver` décrémente places_restantes puis insère une réservation sans vérifier qu'une réservation existe déjà pour ce couple créneau/nageur. Un utilisateur authentifié peut donc répéter la requête POST /:id/reservation et consommer toutes les places d'un créneau à lui seul.
- **Correction** : Dans la transaction, avant l'UPDATE (ligne 27) : `if (db.prepare("SELECT 1 FROM reservations WHERE creneau_id = ? AND nageur_id = ?").get(creneauId, nageurId)) return false;` et, côté schéma, une contrainte `UNIQUE(creneau_id, nageur_id)` sur la table reservations.
- **Référence** : OWASP A04:2021 Insecure Design / Logique métier et intégrité des données

### 8. 🟡 [MINEURE] Énumération des comptes par temps de réponse à la connexion

- **Emplacement** : `src/routes/auth.js:18`

- **Extrait** : `nageur && (await bcrypt.compare(motDePasse, nageur.mot_de_passe))`
- **Problème** : Lorsque l'e-mail n'existe pas, `nageur &&` court-circuite `bcrypt.compare`, donc la réponse 401 arrive sans le coût du hachage. Le message est identique, mais un attaquant peut déduire l'existence d'un compte en mesurant le délai, limité seulement par le limiteur de 10 requêtes par 15 minutes (ligne 8).
- **Correction** : Comparer systématiquement avec un hachage factice quand le compte est absent : définir `const hachageFictif = bcrypt.hashSync("factice", 10);` en tête de module, puis remplacer la ligne 18 par `const valide = (await bcrypt.compare(motDePasse, nageur ? nageur.mot_de_passe : hach…[masqué])) && Boolean(nageur);`
- **Référence** : OWASP A07:2021 Identification and Authentication Failures / OWASP Authentication Cheat Sheet (messages et délais uniformes)

### 9. 🟡 [MINEURE] Jeton de session valable 30 jours sans possibilité de révocation

- **Emplacement** : `src/routes/auth.js:20`

- **Extrait** : `jwt.sign({ id: nageur.id }, process.env.JWT_SECRET`
- **Problème** : Le JWT émis à la ligne 20 reste valide 30 jours et ce fichier ne prévoit ni déconnexion ni liste de révocation : un jeton volé (il est conservé côté client en sessionStorage selon app.js) reste utilisable pendant un mois, même après un changement de mot de passe.
- **Correction** : Réduire la durée de vie à la ligne 20 (`expiresIn: "1h"`) et prévoir un renouvellement, ou stocker côté serveur un état révocable lié à `nageur.id` vérifié à chaque requête authentifiée.
- **Référence** : OWASP A07:2021 Identification and Authentication Failures / OWASP JSON Web Token for Java Cheat Sheet (expiration et révocation)

### 10. 🟡 [MINEURE] Réservation possible sur un créneau déjà passé

- **Emplacement** : `src/routes/creneaux.js:27`

- **Extrait** : `UPDATE creneaux SET places_restantes = places_restantes - 1 WHERE id = ?`
- **Problème** : L'UPDATE de la réservation ne contrôle pas que le créneau est à venir, alors que la liste GET (ligne 13, `debut >= datetime('now')`) ne l'affiche que pour les créneaux futurs. Un client qui connaît l'id d'un créneau passé peut y enregistrer une réservation et décrémenter ses places.
- **Correction** : Ajouter la condition dans la clause WHERE : `UPDATE creneaux SET places_restantes = places_restantes - 1 WHERE id = ? AND places_restantes > 0 AND debut >= datetime('now')`.
- **Référence** : OWASP A04:2021 Insecure Design / Logique métier : action sur une ressource passée


## Green IT

### 11. 🟠 [MAJEURE] Polling de l'affluence maintenu même onglet masqué

- **Emplacement** : `public/js/app.js:58`

- **Extrait** : `setInterval(chargerAffluence, 60 * 1000);`
- **Problème** : La minuterie relance une requête GET /api/creneaux/affluence toutes les 60 s sans test de visibilité, donc aussi lorsque l'onglet est masqué. Dans l'état du dépôt, aucun code ne met à jour affluence.presents : chaque requête renvoie la même valeur, ce qui ajoute du trafic réseau et des réveils de processeur inutiles.
- **Correction** : let minuterie = setInterval(chargerAffluence, 60 * 1000); document.addEventListener("visibilitychange", function () { if (document.hidden) { clearInterval(minuterie); } else { chargerAffluence(); minuterie = setInterval(chargerAffluence, 60 * 1000); } });
- **Référence** : RGESN / CNUMR : limiter les requêtes réseau inutiles (polling)

### 12. 🟡 [MINEURE] Liste des créneaux recompilée à chaque requête

- **Emplacement** : `src/routes/creneaux.js:12`

- **Extrait** : `const creneaux = db`
- **Problème** : La route de liste appelle db.prepare à chaque requête GET / ; la requête ne varie que par la colonne de tri (trois valeurs possibles dans TRI), donc elle pourrait être compilée une seule fois par colonne.
- **Correction** : Au niveau du module, construire une fois les instructions par colonne : const REQUETES_LISTE = Object.fromEntries(Object.values(TRI).map(c =&gt; [c, db.prepare(`SELECT id, bassin, debut, fin, places_restantes FROM creneaux WHERE debut >= datetime('now') ORDER BY ${c} LIMIT ? OFFSET ?`)])); puis dans la route : const creneaux = REQUETES_LISTE[colonne].all(PAR_PAGE, page * PAR_PAGE);
- **Référence** : RGESN / CNUMR BP (traitements côté serveur : requêtes préparées une fois)

### 13. 🟡 [MINEURE] Requête d'affluence recompilée à chaque appel de la route

- **Emplacement** : `src/routes/creneaux.js:21`

- **Extrait** : `const { presents, capacite } = db.prepare("SELECT presents, capacite FROM affluence WHERE id = 1").get();`
- **Problème** : Le gestionnaire de /affluence appelle db.prepare sur une requête constante à chaque requête HTTP, donc SQLite recompile l'instruction à chaque appel au lieu de la préparer une fois au chargement du module.
- **Correction** : Au niveau du module, avant la route : const stmtAffluence = db.prepare("SELECT presents, capacite FROM affluence WHERE id = 1"); puis dans la route : const { presents, capacite } = stmtAffluence.get();
- **Référence** : RGESN / CNUMR BP (traitements côté serveur : requêtes préparées une fois)

### 14. 🟡 [MINEURE] Instructions de réservation recompilées à chaque réservation

- **Emplacement** : `src/routes/creneaux.js:27`

- **Extrait** : `const maj = db.prepare("UPDATE creneaux SET places_restantes`
- **Problème** : La fonction transactionnelle reserver prépare à chaque exécution les deux requêtes UPDATE (ligne 27) et INSERT (ligne 30), alors que leur texte est constant ; chaque réservation paie donc deux compilations SQL inutiles.
- **Correction** : Hors de la transaction, au niveau du module : const majPlaces = db.prepare("UPDATE creneaux SET places_restantes = places_restantes - 1 WHERE id = ? AND places_restantes &gt; 0"); const ajoutResa = db.prepare("INSERT INTO reservations (creneau_id, nageur_id) VALUES (?, ?)"); puis dans reserver : const maj = majPlaces.run(creneauId); et ajoutResa.run(creneauId, nageurId);
- **Référence** : RGESN / CNUMR BP (traitements côté serveur : requêtes préparées une fois)

## Méthode et sobriété

- Fichiers inventoriés : 18 ; lus ligne à ligne par les agents : 17 ; exclus (binaires, générés, lockfiles) : 1.
- Modèles : détection `haiku`, cartographe `haiku`, vérification `sonnet` (via Claude Code headless).
- Prompts : versionnés dans le dossier `prompts/` du dépôt de l'agent (cartographe ; détection = règles communes et pièges + checklist de l'axe ; structure ; vérificateur).
- Appels au modèle : 38 (+ 0 servis par le cache), tokens : [masqué] en entrée / 53907 en sortie, coût estimé : 0.1647 $.
- Durée totale : 115.2 s.
- Doublons inter-fichiers fusionnés par le code (même défaut vu depuis un asset et depuis la ligne qui le cite, ou depuis le manifeste et l'import d'une dépendance) : 0.
- Constats candidats écartés par le vérificateur (faux positifs probables, doublons) : 3.
- Dépendances : npm audit --package-lock-only (base GitHub Advisory) sur `package.json` (lockfile résolu pour l'audit) : 4 dépendance(s) directe(s) vulnérable(s), 1 dépréciée(s), en 3.7 s.

<details><summary>Fichiers non lus ligne à ligne</summary>

- `README.md` (374 o) : documentation

</details>

## Limites

Audit statique automatisé : les contrastes sont estimés depuis le code, sans rendu ; les vulnérabilités des dépendances npm viennent de `npm audit` (base GitHub Advisory) quand il est disponible, sinon des connaissances du modèle ; sans lockfile dans le dépôt, les dépendances transitives sont résolues le jour de l'audit ; le comportement à l'exécution n'est pas testé. Les constats sont à valider par un humain avant correction.
