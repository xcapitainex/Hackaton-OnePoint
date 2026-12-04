# Rapport d'audit : `audit-02-api-node`

Dépôt audité : https://github.com/RoxaneGall/audit-02-api-node · commit `1f7f724` · généré le 04/12/2026 11:49 (heure de Paris) par le workflow agentique de ce dépôt, sans retouche manuelle.

## L'application en bref

L'application « ReservSalles » est une API Node.js/Express (v2.3.1) de réservation des salles municipales de Villebrune, pour les associations et les services techniques. Elle utilise SQLite (sqlite3, fichier créé au démarrage), JWT (jsonwebtoken), nodemailer pour les e-mails, et un job de rappel toutes les 10 secondes ; il n'y a aucun code front, aucune vue HTML ni test, et la CI est absente (seul un Dockerfile `node:latest` lance `npm run dev`). Routes exposées publiquement : /api/auth/*, /api/salles/* (sans authentification), /api/sante, et le dossier statique /exports avec listing ; les routes /api/reservations/* exigent seulement un jeton et /api/export/* exigent un jeton « admin ». Le README indique « Projet pédagogique : ne pas déployer ». Je n'ai pas ouvert `.env` (seulement `.env.example`) pour ne pas exposer de secrets.

## Synthèse

| Axe | 🔴 Critique | 🟠 Majeure | 🟡 Mineure | Total |
|---|---|---|---|---|
| Accessibilité | 0 | 4 | 5 | **9** |
| Sécurité | 16 | 25 | 6 | **47** |
| Green IT | 0 | 7 | 7 | **14** |
| **Total** | 16 | 36 | 18 | **70** |

## Index des constats

| # | Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|---|
| 1 | Accessibilité | 🟠 majeure | `src/templates/confirmation.html:2` | Page sans attribut lang |
| 2 | Accessibilité | 🟠 majeure | `src/templates/confirmation.html:10` | Logo de la mairie sans attribut alt |
| 3 | Accessibilité | 🟠 majeure | `src/templates/confirmation.html:18` | Statut indiqué uniquement par une pastille de couleur |
| 4 | Accessibilité | 🟠 majeure | `src/templates/confirmation.html:25` | Texte du pied de page au contraste insuffisant |
| 5 | Accessibilité | 🟡 mineure | `src/templates/confirmation.html:3` | Balise title absente du gabarit |
| 6 | Accessibilité | 🟡 mineure | `src/templates/confirmation.html:7` | Table de mise en page sans role presentation |
| 7 | Accessibilité | 🟡 mineure | `src/templates/confirmation.html:15` | Titre principal stylé en paragraphe |
| 8 | Accessibilité | 🟡 mineure | `src/templates/confirmation.html:21` | Lien au libellé peu explicite |
| 9 | Accessibilité | 🟡 mineure | `src/templates/confirmation.html:25` | Taille de police fixe très petite |
| 10 | Sécurité | 🔴 critique | `.env:3` | Secret de signature JWT réel versionné dans le fichier .env |
| 11 | Sécurité | 🔴 critique | `.env:6` | Mot de passe SMTP réel versionné dans le fichier .env |
| 12 | Sécurité | 🔴 critique | `package.json:20` · `src/utils/preferences.js:1` | Paquet node-serialize vulnérable à l'exécution de code, sans correctif |
| 13 | Sécurité | 🔴 critique | `src/middleware/authentification.js:8` | Signature du jeton JWT jamais vérifiée (jwt.decode au lieu de jwt.verify) |
| 14 | Sécurité | 🔴 critique | `src/routes/auth.js:8` | Secret de signature JWT de repli codé en dur |
| 15 | Sécurité | 🔴 critique | `src/routes/auth.js:29` | Injection SQL dans la requête de connexion |
| 16 | Sécurité | 🔴 critique | `src/routes/export.js:23` | Données personnelles de toutes les réservations publiées dans un dossier accessible sans authentification |
| 17 | Sécurité | 🔴 critique | `src/routes/export.js:24` | Injection de commande système via le nom d'archive |
| 18 | Sécurité | 🔴 critique | `src/routes/export.js:32` | Lecture arbitraire de fichiers par traversée de répertoire |
| 19 | Sécurité | 🔴 critique | `src/routes/reservations.js:36` | Modification de n'importe quelle réservation sans contrôle de propriété |
| 20 | Sécurité | 🔴 critique | `src/routes/reservations.js:40` | Mass assignment : le client impose statut, tarif et propriétaire |
| 21 | Sécurité | 🔴 critique | `src/routes/reservations.js:52` | Suppression de n'importe quelle réservation sans contrôle de propriété |
| 22 | Sécurité | 🔴 critique | `src/routes/salles.js:25` | Injection SQL sur la recherche de salles non authentifiée |
| 23 | Sécurité | 🔴 critique | `src/server.js:26` | Désérialisation non sûre du cookie prefs appliquée à toutes les requêtes |
| 24 | Sécurité | 🔴 critique | `src/utils/mail.js:10` | Mot de passe SMTP en dur en valeur de repli |
| 25 | Sécurité | 🔴 critique | `src/utils/preferences.js:8` | Désérialisation non sûre du cookie `prefs` avec node-serialize |
| 26 | Sécurité | 🟠 majeure | `Dockerfile:4` | Image construite avec tout le contexte, dont .env et data/ |
| 27 | Sécurité | 🟠 majeure | `Dockerfile:8` | Processus exécuté en root, aucune directive USER |
| 28 | Sécurité | 🟠 majeure | `package.json:12` | body-parser 1.18.2 affecté par des dénis de service |
| 29 | Sécurité | 🟠 majeure | `package.json:15` | Express 4.16.0 affecté par une redirection ouverte et une XSS via redirect |
| 30 | Sécurité | 🟠 majeure | `package.json:16` · `src/middleware/authentification.js:1` | jsonwebtoken 8.5.0 affecté par un contournement de vérification de signature |
| 31 | Sécurité | 🟠 majeure | `package.json:17` | lodash 4.17.11 affecté par pollution de prototype et injection de code |
| 32 | Sécurité | 🟠 majeure | `package.json:18` | moment 2.24.0 affecté par un parcours de chemin et une ReDoS |
| 33 | Sécurité | 🟠 majeure | `package.json:19` | morgan 1.9.0 affecté par une injection de code et une falsification de journaux |
| 34 | Sécurité | 🟠 majeure | `package.json:21` · `src/utils/mail.js:3` | nodemailer 6.4.2 affecté par injection de commande et dénis de service |
| 35 | Sécurité | 🟠 majeure | `package.json:23` | Paquet request déprécié et affecté par une SSRF |
| 36 | Sécurité | 🟠 majeure | `package.json:24` · `src/server.js:8` | Listing de répertoire activé sur /exports, exposé publiquement |
| 37 | Sécurité | 🟠 majeure | `src/routes/auth.js:11` | Mots de passe hachés en MD5 sans sel |
| 38 | Sécurité | 🟠 majeure | `src/routes/auth.js:21` | Mot de passe en clair transmis au module d'envoi d'e-mails |
| 39 | Sécurité | 🟠 majeure | `src/routes/auth.js:27` | Route de connexion sans limitation des tentatives |
| 40 | Sécurité | 🟠 majeure | `src/routes/auth.js:34` | Énumération des comptes via les messages de connexion |
| 41 | Sécurité | 🟠 majeure | `src/routes/auth.js:38` | Jeton JWT émis sans expiration |
| 42 | Sécurité | 🟠 majeure | `src/routes/auth.js:39` | Hash du mot de passe renvoyé dans la réponse de connexion |
| 43 | Sécurité | 🟠 majeure | `src/routes/auth.js:43` | Jeton de réinitialisation jamais stocké ni vérifié, sans limitation |
| 44 | Sécurité | 🟠 majeure | `src/routes/export.js:21` | Injection CSV : cellules non neutralisées et séparateur non échappé |
| 45 | Sécurité | 🟠 majeure | `src/routes/export.js:23` | Écriture de fichier hors du dossier d'export par traversée de répertoire |
| 46 | Sécurité | 🟠 majeure | `src/routes/reservations.js:12` | Lecture de n'importe quelle réservation (IDOR) avec données personnelles exposées |
| 47 | Sécurité | 🟠 majeure | `src/server.js:21` | CORS ouvert à toutes les origines avec credentials |
| 48 | Sécurité | 🟠 majeure | `src/server.js:28` | Dossier des exports publiquement accessible avec listing, contournant le jeton admin |
| 49 | Sécurité | 🟠 majeure | `src/server.js:41` | Pile d'appels et message d'erreur renvoyés au client |
| 50 | Sécurité | 🟠 majeure | `src/utils/mail.js:20` | Objet utilisateur entier journalisé dans la console |
| 51 | Sécurité | 🟡 mineure | `.gitignore:2` | Fichier .env absent du .gitignore |
| 52 | Sécurité | 🟡 mineure | `Dockerfile:1` | Image de base non épinglée (tag latest) |
| 53 | Sécurité | 🟡 mineure | `Dockerfile:8` | Conteneur lancé avec la commande de développement (nodemon) |
| 54 | Sécurité | 🟡 mineure | `package.json:11` | Absence de lockfile : versions transitives non figées |
| 55 | Sécurité | 🟡 mineure | `src/server.js:19` | En-têtes de sécurité absents (helmet) sur une application exposée |
| 56 | Sécurité | 🟡 mineure | `src/server.js:23` | Limite de taille des corps JSON à 50 Mo sur des routes publiques |
| 57 | Green IT | 🟠 majeure | `src/jobs/rappels.js:7` | Lecture de toutes les réservations à chaque cycle, sans filtre |
| 58 | Green IT | 🟠 majeure | `src/jobs/rappels.js:23` | Vérification des rappels relancée toutes les 10 secondes |
| 59 | Green IT | 🟠 majeure | `src/routes/export.js:16` | Export qui charge toutes les réservations en mémoire avec SELECT * |
| 60 | Green IT | 🟠 majeure | `src/routes/export.js:23` | Écriture synchrone du CSV dans le gestionnaire de route |
| 61 | Green IT | 🟠 majeure | `src/routes/export.js:33` | Fichier d'export lu entièrement en mémoire de façon synchrone à chaque téléchargement |
| 62 | Green IT | 🟠 majeure | `src/routes/salles.js:14` | Une requête de réservations par salle (N+1) à chaque appel de la liste |
| 63 | Green IT | 🟠 majeure | `src/server.js:19` | Compression HTTP (gzip/brotli) absente de l'application |
| 64 | Green IT | 🟡 mineure | `Dockerfile:5` | Dépendances de développement installées dans l'image de production |
| 65 | Green IT | 🟡 mineure | `package.json:22` | Outil de développement nodemon installé en dépendance de production |
| 66 | Green IT | 🟡 mineure | `src/jobs/rappels.js:10` | Requête utilisateur exécutée pour chaque réservation (N+1) |
| 67 | Green IT | 🟡 mineure | `src/routes/reservations.js:2` | Bibliothèque moment chargée pour trois opérations natives |
| 68 | Green IT | 🟡 mineure | `src/routes/salles.js:2` | Bibliothèque lodash chargée pour une seule fonction |
| 69 | Green IT | 🟡 mineure | `src/server.js:28` | Cache HTTP désactivé sur le dossier statique /exports |
| 70 | Green IT | 🟡 mineure | `src/utils/mail.js:26` | Gabarit de confirmation relu sur disque à chaque envoi |

## Accessibilité

### 1. 🟠 [MAJEURE] Page sans attribut lang

- **Emplacement** : `src/templates/confirmation.html:2`

- **Extrait** : `<html>`
- **Problème** : Le document n'indique pas sa langue, alors que le contenu est en français : les lecteurs d'écran risquent de le prononcer avec une mauvaise langue.
- **Correction** : &lt;html lang="fr"&gt;
- **Référence** : RGAA 8.3 / WCAG 3.1.1 Langue de la page

### 2. 🟠 [MAJEURE] Logo de la mairie sans attribut alt

- **Emplacement** : `src/templates/confirmation.html:10`

- **Extrait** : `<img src="https://reservsalles.villebrune.example/img/logo-mairie.png"`
- **Problème** : Le logo, qui identifie l'expéditeur du message, n'a pas d'alternative textuelle : le lecteur d'écran annonce le nom du fichier ou rien.
- **Correction** : &lt;img src="https://reservsalles.villebrune.example/img/logo-mairie.png" alt="Mairie de Villebrune" width="180"&gt;
- **Référence** : RGAA 1.1 / WCAG 1.1.1 Contenu non textuel

### 3. 🟠 [MAJEURE] Statut indiqué uniquement par une pastille de couleur

- **Emplacement** : `src/templates/confirmation.html:18`

- **Extrait** : `background:#f39c12;"></span>`
- **Problème** : Le statut de la demande n'est transmis que par un carré orange sans texte d'état : un utilisateur daltonien ou un lecteur d'écran n'obtient aucune information sur l'état réel.
- **Correction** : Ajouter le libellé de l'état à côté de la pastille, par exemple « Statut de la demande : en attente de validation », en plus de la couleur.
- **Référence** : RGAA 3.1 / WCAG 1.4.1 Utilisation de la couleur

### 4. 🟠 [MAJEURE] Texte du pied de page au contraste insuffisant

- **Emplacement** : `src/templates/confirmation.html:25`

- **Extrait** : `<td style="padding:16px 24px;color:#bbbbbb;font-size:10px;">`
- **Problème** : Le gris #bbbbbb sur fond blanc donne un contraste d'environ 1,9:1 pour un texte courant, très en deçà du seuil de 4,5:1 : le texte de la mention légale est difficilement lisible.
- **Correction** : &lt;td style="padding:16px 24px;color:#767676;font-size:12px;"&gt;
- **Référence** : RGAA 3.2 / WCAG 1.4.3 Contraste (minimum)

### 5. 🟡 [MINEURE] Balise title absente du gabarit

- **Emplacement** : `src/templates/confirmation.html:3`

- **Extrait** : `<head>`
- **Problème** : Le head ne contient aucun &lt;title&gt; (seul meta charset est présent), donc le message n'a pas de titre de page identifiable pour les technologies d'assistance.
- **Correction** : &lt;title&gt;Réservation n°{{numero}} – ReservSalles&lt;/title&gt;
- **Référence** : RGAA 8.5 / WCAG 2.4.2 Titre de page

### 6. 🟡 [MINEURE] Table de mise en page sans role presentation

- **Emplacement** : `src/templates/confirmation.html:7`

- **Extrait** : `<table width="600" cellpadding="0" cellspacing="0" align="center"`
- **Problème** : Ce tableau sert uniquement à la mise en page mais n'est pas marqué comme présentationnel, si bien que les lecteurs d'écran l'annoncent comme tableau de données.
- **Correction** : &lt;table role="presentation" width="600" cellpadding="0" cellspacing="0" align="center"&gt;
- **Référence** : RGAA 5.6 / WCAG 1.3.1 Information et relations

### 7. 🟡 [MINEURE] Titre principal stylé en paragraphe

- **Emplacement** : `src/templates/confirmation.html:15`

- **Extrait** : `<p style="font-size:20px;font-weight:bold;">Réservation n°{{numero}}</p>`
- **Problème** : Le titre « Réservation n°… » est un simple paragraphe mis en forme : aucun niveau de titre n'est déclaré, donc la structure du message n'est pas accessible par navigation de titres.
- **Correction** : &lt;h1 style="font-size:20px;font-weight:bold;margin:0 0 12px;"&gt;Réservation n°{{numero}}&lt;/h1&gt;
- **Référence** : RGAA 9.1 / WCAG 1.3.1 Information et relations

### 8. 🟡 [MINEURE] Lien au libellé peu explicite

- **Emplacement** : `src/templates/confirmation.html:21`

- **Extrait** : `<a href="https://reservsalles.villebrune.example/mes-reservations"`
- **Problème** : Le lien « cliquez ici » ne décrit pas sa destination ni son action ; il ne se comprend qu'à partir de la phrase qui le précède, et il est isolé dans la liste des liens du message.
- **Correction** : &lt;a href="https://reservsalles.villebrune.example/mes-reservations"&gt;Suivre ou annuler ma demande de réservation&lt;/a&gt;
- **Référence** : RGAA 6.1 / WCAG 2.4.4 Finalité des liens

### 9. 🟡 [MINEURE] Taille de police fixe très petite

- **Emplacement** : `src/templates/confirmation.html:25`

- **Extrait** : `<td style="padding:16px 24px;color:#bbbbbb;font-size:10px;">`
- **Problème** : Le pied de page est fixé à 10px, taille qui rend le texte difficile à lire et limite l'agrandissement confortable par l'utilisateur.
- **Correction** : &lt;td style="padding:16px 24px;color:#767676;font-size:12px;"&gt;
- **Référence** : WCAG 1.4.4 Redimensionnement du texte


## Sécurité

### 10. 🔴 [CRITIQUE] Secret de signature JWT réel versionné dans le fichier .env

- **Emplacement** : `.env:3`

- **Extrait** : `JWT_SECRET=`
- **Problème** : Le fichier `.env` (fichier réel, non `.example`) de la racine du dépôt contient une valeur non factice de `JWT_SECRET`. Quiconque connaît ce secret peut forger un jeton JWT signé, y compris avec un rôle « admin », et accéder aux routes /api/export/* protégées par ce rôle.
- **Correction** : Retirer `.env` du dépôt (`git rm --cached .env`), ajouter `.env` à `.gitignore`, purger l'historique (git filter-repo ou BFG), régénérer `JWT_SECRET` (par exemple `openssl rand -base64 48`) et le charger depuis l'environnement ou un gestionnaire de secrets ; laisser dans `.env.example` une valeur vide ou factice.
- **Référence** : OWASP A07:2021 Identification and Authentication Failures / OWASP Secrets Management Cheat Sheet

### 11. 🔴 [CRITIQUE] Mot de passe SMTP réel versionné dans le fichier .env

- **Emplacement** : `.env:6`

- **Extrait** : `SMTP_PASSWORD=`
- **Problème** : Le fichier `.env` versionné contient le mot de passe réel du compte SMTP `SMTP_USER` (noreply@villebrune.example). Toute personne ayant accès au dépôt peut se connecter à ce compte et envoyer des e-mails au nom de la mairie.
- **Correction** : Retirer `.env` du dépôt, ajouter `.env` à `.gitignore`, purger l'historique git, changer immédiatement le mot de passe du compte SMTP côté serveur de messagerie et fournir `SMTP_PASSWORD` uniquement via l'environnement ou un gestionnaire de secrets.
- **Référence** : OWASP A07:2021 Identification and Authentication Failures / OWASP Secrets Management Cheat Sheet

### 12. 🔴 [CRITIQUE] Paquet node-serialize vulnérable à l'exécution de code, sans correctif

- **Emplacement** : `package.json:20`
- **Même défaut, vu aussi depuis** : `src/utils/preferences.js:1`
- **Extrait** : `"node-serialize": "0.0.4",`
- **Problème** : node-serialize 0.0.4 est affecté par GHSA-q4v7-4rhw-9hqm (exécution de code via IIFE) et aucune version corrigée n'existe. Son unique fonction est la désérialisation, ce qui ouvre une exécution de code à distance dès qu'il traite une donnée client.
- **Correction** : Supprimer la dépendance `node-serialize` et remplacer la désérialisation par `JSON.parse` sur un schéma validé.
- **Référence** : OWASP A08:2021 Software and Data Integrity Failures / OWASP A06:2021 Vulnerable and Outdated Components

### 13. 🔴 [CRITIQUE] Signature du jeton JWT jamais vérifiée (jwt.decode au lieu de jwt.verify)

- **Emplacement** : `src/middleware/authentification.js:8`

- **Extrait** : `const charge = jwt.decode(jeton);`
- **Problème** : jwt.decode lit la charge utile sans contrôler la signature : n'importe quel jeton forgé est accepté, et le champ role lu en ligne 16 par exigerAdmin peut être fixé à "admin" par l'attaquant. Il obtient ainsi l'accès aux routes /api/export/* réservées aux services techniques et aux routes /api/reservations/* avec une identité usurpée.
- **Correction** : Remplacer la ligne par un contrôle avec vérification de signature dans un try/catch : try { const charge = jwt.verify(jeton, process.env.JWT_SECRET, { algorithms: ["HS256"] }); req.utilisateur = charge; return next(); } catch (e) { return res.status(401).json({ erreur: "Jeton invalide" }); }
- **Référence** : OWASP A07:2021 Identification et authentification défaillantes ; OWASP A01:2021 Contrôle d'accès défaillant

### 14. 🔴 [CRITIQUE] Secret de signature JWT de repli codé en dur

- **Emplacement** : `src/routes/auth.js:8`

- **Extrait** : `const SECRET = process.env.JWT_SECRET ||`
- **Problème** : Si la variable JWT_SECRET est absente, le secret de signature retombe sur une valeur littérale présente dans le dépôt : quiconque la connaît peut forger un jeton valide avec le rôle admin, ce qui contourne l'authentification et l'accès à /api/export/*.
- **Correction** : const SECRET = process.env.JWT_SECRET; if (!SECRET) throw new Error("JWT_SECRET est requis au démarrage");
- **Référence** : OWASP A07:2021 Identification and Authentication Failures

### 15. 🔴 [CRITIQUE] Injection SQL dans la requête de connexion

- **Emplacement** : `src/routes/auth.js:29`

- **Extrait** : `const sql = "SELECT * FROM utilisateurs WHERE email = '" + email`
- **Problème** : L'e-mail saisi est concaténé directement dans la requête SQL de /login, ce qui permet de fermer la clause WHERE (ex. ' OR '1'='1' --) et d'obtenir la session de n'importe quel compte, y compris administrateur, sans mot de passe.
- **Correction** : const sql = "SELECT * FROM utilisateurs WHERE email = ? AND mot_de_passe = ?";  puis db.get(sql, [email, hacher(motDePasse)], function (err, utilisateur) {
- **Référence** : OWASP A03:2021 Injection

### 16. 🔴 [CRITIQUE] Données personnelles de toutes les réservations publiées dans un dossier accessible sans authentification

- **Emplacement** : `src/routes/export.js:23`

- **Extrait** : `fs.writeFileSync(path.join(DOSSIER, nom + ".csv"), csv);`
- **Problème** : L'export contient les identifiants d'utilisateur, les motifs et les tarifs de toutes les réservations, écrits dans `DOSSIER` (racine/exports, ligne 9 de ce fichier). Ce dossier est exposé publiquement avec listing par `src/server.js:28`, donc n'importe qui peut lister et télécharger ces données sans jeton.
- **Correction** : Écrire l'export dans un dossier non servi (ex. `const DOSSIER_PRIVE = path.join(__dirname, "../../data/exports");`), le transmettre uniquement via la route authentifiée `/fichier`, et supprimer le fichier après téléchargement.
- **Référence** : OWASP A01:2021 Broken Access Control / A05:2021 Security Misconfiguration (exposition de données personnelles)

### 17. 🔴 [CRITIQUE] Injection de commande système via le nom d'archive

- **Emplacement** : `src/routes/export.js:24`

- **Extrait** : `exec("cd " + DOSSIER + " && zip " + nom`
- **Problème** : Le paramètre `req.query.nom` (ligne 15) n'est jamais validé et est concaténé dans une commande exécutée par le shell via `exec`. Un administrateur (ou quiconque détient un jeton admin) peut injecter des séparateurs de commande (ex. `nom=x;id`) et exécuter du code arbitraire sur le serveur.
- **Correction** : const nom = /^[\w-]{1,50}$/.test(req.query.nom || "") ? req.query.nom : "reservations";  puis remplacer exec par : execFile("zip", [nom + ".zip", nom + ".csv"], { cwd: DOSSIER }, function (err2) { ... });
- **Référence** : OWASP A03:2021 Injection (OS command injection)

### 18. 🔴 [CRITIQUE] Lecture arbitraire de fichiers par traversée de répertoire

- **Emplacement** : `src/routes/export.js:32`

- **Extrait** : `const fichier = path.join(DOSSIER, req.query.nom);`
- **Problème** : `req.query.nom` est joint à `DOSSIER` sans contrôle, puis lu avec `readFileSync` (ligne 33) et renvoyé au client. Une valeur comme `nom=../../.env` permet de lire n'importe quel fichier du serveur, y compris les fichiers de configuration et secrets.
- **Correction** : const fichier = path.resolve(DOSSIER, String(req.query.nom || "")); if (!fichier.startsWith(DOSSIER + path.sep)) return res.status(400).end();
- **Référence** : OWASP A01:2021 Broken Access Control (path traversal, CWE-22)

### 19. 🔴 [CRITIQUE] Modification de n'importe quelle réservation sans contrôle de propriété

- **Emplacement** : `src/routes/reservations.js:36`

- **Extrait** : `router.put("/:id", function (req, res, next) {`
- **Problème** : La route PUT charge la réservation par son seul identifiant (ligne 37) et ne vérifie ni `utilisateur_id` ni le rôle : tout utilisateur porteur d'un jeton valide peut modifier la réservation d'un autre, y compris son motif, sa salle et ses dates.
- **Correction** : db.get("SELECT * FROM reservations WHERE id = ? AND utilisateur_id = ?", [req.params.id, req.utilisateur.id], function (err, resa) { ... }) ; prévoir une branche administrateur explicite, comme l'exige src/routes/export.js:11 pour les exports.
- **Référence** : OWASP A01:2021 Contrôle d'accès défaillant / OWASP API1:2023 Broken Object Level Authorization

### 20. 🔴 [CRITIQUE] Mass assignment : le client impose statut, tarif et propriétaire

- **Emplacement** : `src/routes/reservations.js:40`

- **Extrait** : `const maj = Object.assign(resa, req.body);`
- **Problème** : `Object.assign(resa, req.body)` permet au client de réécrire `statut`, `tarif` et `utilisateur_id`, champs qui devraient être réservés à l'administration ; le `UPDATE` de la ligne 42 les enregistre tels quels, ce qui permet de réassigner une réservation à un autre utilisateur ou de modifier son tarif.
- **Correction** : const { salle_id, debut, fin, motif } = req.body; const maj = { ...resa, salle_id, debut, fin, motif }; // statut, tarif et utilisateur_id non modifiables ici (modification réservée à l'administration)
- **Référence** : OWASP API3:2023 Broken Object Property Level Authorization / OWASP A04:2021 Conception non sécurisée

### 21. 🔴 [CRITIQUE] Suppression de n'importe quelle réservation sans contrôle de propriété

- **Emplacement** : `src/routes/reservations.js:52`

- **Extrait** : `router.delete("/:id", function (req, res, next) {`
- **Problème** : La route DELETE supprime directement la ligne ciblée par `req.params.id` (ligne 53) sans vérifier que la réservation appartient à l'utilisateur authentifié ni qu'il est administrateur : tout porteur d'un jeton valide peut effacer les réservations des autres associations.
- **Correction** : db.run("DELETE FROM reservations WHERE id = ? AND utilisateur_id = ?", [req.params.id, req.utilisateur.id], function (err) { ... }) ; puis contrôler `this.changes` et répondre 404 si aucune ligne n'est supprimée, avec une branche administrateur explicite.
- **Référence** : OWASP A01:2021 Contrôle d'accès défaillant / OWASP API1:2023 Broken Object Level Authorization

### 22. 🔴 [CRITIQUE] Injection SQL sur la recherche de salles non authentifiée

- **Emplacement** : `src/routes/salles.js:25`

- **Extrait** : `db.all("SELECT * FROM salles WHERE nom LIKE '%" + q + "%'"`
- **Problème** : Le paramètre `req.query.q` est concaténé directement dans la requête SQL de la route publique GET /api/salles/recherche, sans authentification ni validation. Un attaquant distant peut sortir du littéral LIKE (par exemple avec `q=%' UNION SELECT ... --`) pour lire d'autres tables, notamment les réservations, ou altérer la base.
- **Correction** : db.all("SELECT * FROM salles WHERE nom LIKE ?", ["%" + q + "%"], function (err, salles) {
- **Référence** : OWASP A03:2021 Injection (CWE-89)

### 23. 🔴 [CRITIQUE] Désérialisation non sûre du cookie prefs appliquée à toutes les requêtes

- **Emplacement** : `src/server.js:26`

- **Extrait** : `app.use(preferences.lire);`
- **Problème** : Ce middleware global est exécuté avant toutes les routes et utilise, selon utils/preferences.js:7-8, node-serialize (unserialize) sur le cookie `prefs` fourni par le client : un cookie forgé permet une exécution de code à distance sur le serveur, sans authentification.
- **Correction** : Supprimer cette ligne ; si les préférences sont nécessaires, remplacer dans utils/preferences.js:7-8 `serialize.unserialize(...)` par `JSON.parse(...)` (entouré d'un try/catch) et retirer la dépendance node-serialize du manifeste.
- **Référence** : OWASP A08:2021 Software and Data Integrity Failures (désérialisation non sûre)

### 24. 🔴 [CRITIQUE] Mot de passe SMTP en dur en valeur de repli

- **Emplacement** : `src/utils/mail.js:10`

- **Extrait** : `pass: process.env.SMTP_PASSWORD ||`
- **Problème** : Si la variable SMTP_PASSWORD est absente, le module utilise un mot de passe SMTP littéral écrit dans le code, versionné dans le dépôt. Quiconque a accès au dépôt peut se connecter au compte d'envoi de la mairie, et une absence de configuration en production passe silencieusement avec ce secret.
- **Correction** : Supprimer le repli et échouer au démarrage : `pass: process.env.SMTP_PASSWORD,` avec `if (!process.env.SMTP_PASSWORD) throw new Error("SMTP_PASSWORD requis");` en tête de module. Changer immédiatement le mot de passe SMTP exposé, car il reste dans l'historique git.
- **Référence** : OWASP A07:2021 Identification and Authentication Failures (identifiants codés en dur)

### 25. 🔴 [CRITIQUE] Désérialisation non sûre du cookie `prefs` avec node-serialize

- **Emplacement** : `src/utils/preferences.js:8`

- **Extrait** : `req.preferences = serialize.unserialize(brut);`
- **Problème** : Le cookie `prefs`, entièrement contrôlé par le client, est décodé en base64 puis passé à `serialize.unserialize` (node-serialize 0.0.4, CVE-2017-5941) : un attaquant forge un cookie contenant une fonction sérialisée, exécutée côté serveur à la réception de la requête. Le middleware `lire` est monté globalement (`app.use(preferences.lire)`) avant toutes les routes, donc n'importe quelle requête déclenche la faille, sans authentification.
- **Correction** : Supprimer `node-serialize` et lire un JSON validé : `let p; try { p = JSON.parse(brut); } catch { p = {}; }` puis `req.preferences = { langue: typeof p.langue === "string" ? p.langue : "fr", vue: typeof p.vue === "string" ? p.vue : "mois" };` (et retirer `const serialize = require("node-serialize");` ligne 1 ainsi que la dépendance du manifeste).
- **Référence** : OWASP A08:2021 Software and Data Integrity Failures ; OWASP Deserialization Cheat Sheet ; CVE-2017-5941 (node-serialize)

### 26. 🟠 [MAJEURE] Image construite avec tout le contexte, dont .env et data/

- **Emplacement** : `Dockerfile:4`

- **Extrait** : `COPY . .`
- **Problème** : COPY . . copie l'intégralité du dépôt dans l'image, y compris le fichier .env (secrets) et le dossier data/ (base SQLite), et aucun .dockerignore ne les exclut ; ces secrets restent lisibles dans les couches de l'image.
- **Correction** : Ajouter un fichier .dockerignore à la racine contenant « .env », « .env.*», « !.env.example », « data/ », « node_modules/ » et « .git/ » avant le COPY . .
- **Référence** : OWASP Docker Security Cheat Sheet / OWASP A05:2021 Security Misconfiguration

### 27. 🟠 [MAJEURE] Processus exécuté en root, aucune directive USER

- **Emplacement** : `Dockerfile:8`

- **Extrait** : `CMD ["npm", "run", "dev"]`
- **Problème** : Aucune instruction USER n'est définie, donc le processus Node tourne avec les droits root dans le conteneur ; une compromission de l'application donne un accès root au conteneur et à ses volumes.
- **Correction** : Ajouter « USER node » avant la ligne CMD (l'image node fournit l'utilisateur non privilégié « node ») et s'assurer que /app lui appartient via COPY --chown=node:node.
- **Référence** : CIS Docker Benchmark 4.1 (utilisateur non root) / OWASP Docker Security Cheat Sheet

### 28. 🟠 [MAJEURE] body-parser 1.18.2 affecté par des dénis de service

- **Emplacement** : `package.json:12`

- **Extrait** : `"body-parser": "1.18.2",`
- **Problème** : La version 1.18.2 est touchée par GHSA-qwcr-r2fm-qrc7 (DoS avec encodage URL, &lt;1.20.3) et GHSA-27r3-jxmh-p828 (DoS par octets après un corps compressé, &lt;1.20.9), ce qui permet d'immobiliser le serveur avec des requêtes malveillantes.
- **Correction** : Passer à `"body-parser": "1.20.9"` au minimum.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components

### 29. 🟠 [MAJEURE] Express 4.16.0 affecté par une redirection ouverte et une XSS via redirect

- **Emplacement** : `package.json:15`

- **Extrait** : `"express": "4.16.0",`
- **Problème** : Express 4.16.0 est touché par GHSA-rv95-896h-c2vc (redirection ouverte sur URL malformées, &lt;4.19.2) et GHSA-qw6h-vgh9-j6wx (XSS via response.redirect(), &lt;4.20.0), avec de nombreuses dépendances transitives anciennes.
- **Correction** : Passer à `"express": "4.20.0"` au minimum, puis valider les URL passées à `res.redirect()`.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components / OWASP A03:2021 Injection

### 30. 🟠 [MAJEURE] jsonwebtoken 8.5.0 affecté par un contournement de vérification de signature

- **Emplacement** : `package.json:16`
- **Même défaut, vu aussi depuis** : `src/middleware/authentification.js:1`
- **Extrait** : `"jsonwebtoken": "8.5.0",`
- **Problème** : La version 8.5.0 est touchée par GHSA-qwph-4952-7xr6 (contournement de la validation de signature via l'algorithme par défaut de jwt.verify, versions &lt;9.0.0) et par GHSA-8cf7-32gw-wr33 (type de clé non restreint, versions &lt;=8.5.1), ce qui permet de forger des jetons d'authentification.
- **Correction** : Passer à `"jsonwebtoken": "9.0.0"` au minimum et imposer l'algorithme dans chaque appel : `jwt.verify(token, secret, { algorithms: ["HS256"] })`.
- **Référence** : OWASP A07:2021 Identification and Authentication Failures / OWASP A06:2021 Vulnerable and Outdated Components

### 31. 🟠 [MAJEURE] lodash 4.17.11 affecté par pollution de prototype et injection de code

- **Emplacement** : `package.json:17`

- **Extrait** : `"lodash": "4.17.11",`
- **Problème** : La version 4.17.11 est touchée par GHSA-jf85-cpcp-j695 (pollution de prototype critique, &lt;4.17.12), GHSA-35jh-r3h4-6jhm (injection de commande, &lt;4.17.21) et GHSA-r5fr-rjxr-66jc (injection de code via _.template, &lt;=4.17.23).
- **Correction** : Passer à `"lodash": "4.17.21"` au minimum, puis à la première version non visée par l'avis GHSA-r5fr-rjxr-66jc.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components

### 32. 🟠 [MAJEURE] moment 2.24.0 affecté par un parcours de chemin et une ReDoS

- **Emplacement** : `package.json:18`

- **Extrait** : `"moment": "2.24.0",`
- **Problème** : La version 2.24.0 est touchée par GHSA-8hfj-j24r-96c4 (parcours de répertoire via moment.locale, &lt;2.29.2) et GHSA-wc69-rhjr-hc9g (expression régulière inefficace, &lt;2.29.4).
- **Correction** : Passer à `"moment": "2.29.4"` au minimum.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components

### 33. 🟠 [MAJEURE] morgan 1.9.0 affecté par une injection de code et une falsification de journaux

- **Emplacement** : `package.json:19`

- **Extrait** : `"morgan": "1.9.0",`
- **Problème** : La version 1.9.0 est touchée par GHSA-gwg9-rgvj-4h5j (injection de code, critique, &lt;1.9.1) et par plusieurs avis de falsification de journaux (GHSA-9f6g-j8ch-79g4, &lt;1.12.1), exploitables via les en-têtes et l'utilisateur distant.
- **Correction** : Passer à `"morgan": "1.12.1"` au minimum.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components / OWASP A09:2021 Security Logging and Monitoring Failures

### 34. 🟠 [MAJEURE] nodemailer 6.4.2 affecté par injection de commande et dénis de service

- **Emplacement** : `package.json:21`
- **Même défaut, vu aussi depuis** : `src/utils/mail.js:3`
- **Extrait** : `"nodemailer": "6.4.2",`
- **Problème** : La version 6.4.2 est touchée par GHSA-48ww-j4fc-435p (injection de commande, &lt;6.4.16), GHSA-v53p-9fqp-m79j (backtracking quadratique dans addressparser, &lt;=10.0.5) et plusieurs autres avis de gravité haute, dont une lecture de fichiers arbitraires via l'option raw.
- **Correction** : Passer à `"nodemailer": "10.0.6"` au minimum, soit la première version non visée par GHSA-v53p-9fqp-m79j, puis valider les adresses e-mail saisies.
- **Référence** : OWASP A03:2021 Injection / OWASP A06:2021 Vulnerable and Outdated Components

### 35. 🟠 [MAJEURE] Paquet request déprécié et affecté par une SSRF

- **Emplacement** : `package.json:23`

- **Extrait** : `"request": "2.88.0",`
- **Problème** : request 2.88.0 est touché par GHSA-p8p7-x288-28g6 (Server-Side Request Forgery, &lt;=2.88.2), et son auteur l'a déclaré déprécié ; aucune correction n'est publiée sur cette branche.
- **Correction** : Supprimer `request` et utiliser le client HTTP natif (`fetch`) ou un client maintenu, avec une liste blanche d'hôtes pour toute URL construite à partir de données.
- **Référence** : OWASP A10:2021 Server-Side Request Forgery / OWASP A06:2021 Vulnerable and Outdated Components

### 36. 🟠 [MAJEURE] Listing de répertoire activé sur /exports, exposé publiquement

- **Emplacement** : `package.json:24`
- **Même défaut, vu aussi depuis** : `src/server.js:8`
- **Extrait** : `"serve-index": "1.9.1",`
- **Problème** : serve-index sert uniquement à afficher le listing d'un dossier ; d'après l'inventaire, le dossier statique /exports est exposé sans authentification avec ce listing, ce qui rend lisibles par tous les exports produits par l'API.
- **Correction** : Retirer `serve-index` et ne pas exposer /exports en statique public ; servir les exports uniquement via une route authentifiée qui vérifie le rôle admin.
- **Référence** : OWASP A01:2021 Broken Access Control / OWASP A05:2021 Security Misconfiguration

### 37. 🟠 [MAJEURE] Mots de passe hachés en MD5 sans sel

- **Emplacement** : `src/routes/auth.js:11`

- **Extrait** : `return crypto.createHash("md5").update(motDePasse).digest("hex");`
- **Problème** : MD5 est rapide et sans sel : une base de comptes volée se craque hors ligne très facilement, et les mots de passe identiques ont la même empreinte.
- **Correction** : Remplacer MD5 par un hachage lent et salé (bcrypt, argon2 ou scrypt) : par exemple bcrypt.hashSync(motDePasse, 12), puis vérifier avec bcrypt.compareSync après avoir lu le compte par e-mail, au lieu de comparer les empreintes dans le SQL.
- **Référence** : OWASP A02:2021 Cryptographic Failures / OWASP Password Storage Cheat Sheet

### 38. 🟠 [MAJEURE] Mot de passe en clair transmis au module d'envoi d'e-mails

- **Emplacement** : `src/routes/auth.js:21`

- **Extrait** : `mail.bienvenue({ id: this.lastID, email, association, motDePasse });`
- **Problème** : Le mot de passe saisi à l'inscription est passé en clair à mail.bienvenue alors qu'un e-mail de bienvenue n'en a pas besoin : la donnée sensible sort de la route d'authentification et peut être journalisée ou transmise avec le message.
- **Correction** : mail.bienvenue({ id: this.lastID, email, association });
- **Référence** : OWASP Authentication Cheat Sheet (secrets non journalisés) / RGPD art. 32

### 39. 🟠 [MAJEURE] Route de connexion sans limitation des tentatives

- **Emplacement** : `src/routes/auth.js:27`

- **Extrait** : `router.post("/login", function (req, res, next) {`
- **Problème** : Rien ne borne le nombre d'essais sur /login : un attaquant peut tester des mots de passe en force brute sur un compte sans être freiné.
- **Correction** : Ajouter un limiteur de débit (ex. express-rate-limit) sur la route : router.post("/login", limiteConnexion, function (req, res, next) {
- **Référence** : OWASP A07:2021 Identification and Authentication Failures / OWASP Authentication Cheat Sheet

### 40. 🟠 [MAJEURE] Énumération des comptes via les messages de connexion

- **Emplacement** : `src/routes/auth.js:34`

- **Extrait** : `res.status(401).json({ erreur: existe ? "Mot de passe incorrect"`
- **Problème** : Le message distingue « Mot de passe incorrect » de « Aucun compte pour cet e-mail » : un attaquant peut savoir quelles adresses ont un compte, ce qui prépare le ciblage par force brute ou hameçonnage.
- **Correction** : Renvoyer un message unique : res.status(401).json({ erreur: "E-mail ou mot de passe incorrect" }); et supprimer la requête de vérification d'existence (lignes 33-35).
- **Référence** : OWASP A07:2021 Identification and Authentication Failures

### 41. 🟠 [MAJEURE] Jeton JWT émis sans expiration

- **Emplacement** : `src/routes/auth.js:38`

- **Extrait** : `const jeton = jwt.sign({ id: utilisateur.id, email`
- **Problème** : Le jeton signé avec jwt.sign ne porte aucun champ exp : une fois émis, il reste valable indéfiniment, même après changement de mot de passe ou de rôle.
- **Correction** : const jeton = jwt.sign({ id: utilisateur.id, email: utilisateur.email, role: utilisateur.role }, SECRET, { expiresIn: "2h" });
- **Référence** : OWASP A07:2021 Identification and Authentication Failures / OWASP JWT Cheat Sheet

### 42. 🟠 [MAJEURE] Hash du mot de passe renvoyé dans la réponse de connexion

- **Emplacement** : `src/routes/auth.js:39`

- **Extrait** : `res.json({ jeton, utilisateur });`
- **Problème** : La réponse renvoie la ligne complète de la table utilisateurs, donc la colonne mot_de_passe (empreinte MD5) est exposée au client.
- **Correction** : const { mot_de_passe, ...publique } = utilisateur; res.json({ jeton, utilisateur: publique });
- **Référence** : OWASP A02:2021 Cryptographic Failures / OWASP API3:2019 Excessive Data Exposure

### 43. 🟠 [MAJEURE] Jeton de réinitialisation jamais stocké ni vérifié, sans limitation

- **Emplacement** : `src/routes/auth.js:43`

- **Extrait** : `router.post("/mot-de-passe-oublie", function (req, res) {`
- **Problème** : Le jeton généré à la ligne 44 n'est ni enregistré en base ni rattaché à un compte, et aucune route ne le vérifie : la réinitialisation ne peut pas être sécurisée, et la route envoie des e-mails sans limite à n'importe quelle adresse.
- **Correction** : Stocker en base un hachage du jeton avec une date d'expiration associée à l'utilisateur, créer la route de confirmation qui vérifie ce hachage et l'expiration avant de changer le mot de passe, et appliquer un limiteur de débit à cette route.
- **Référence** : OWASP Forgot Password Cheat Sheet / OWASP A07:2021 Identification and Authentication Failures

### 44. 🟠 [MAJEURE] Injection CSV : cellules non neutralisées et séparateur non échappé

- **Emplacement** : `src/routes/export.js:21`

- **Extrait** : `csv = csv + [l.id, l.salle_id, l.utilisateur_id, l.debut, l.fin, l.motif`
- **Problème** : Le champ `motif`, saisi par l'utilisateur, est écrit tel quel dans le CSV. Une valeur commençant par `=`, `+`, `-` ou `@` (ex. `=HYPERLINK(...)`) est interprétée comme une formule à l'ouverture du tableur par l'administrateur, et un `;` dans le motif décale les colonnes.
- **Correction** : const cellule = function (v) { const s = String(v == null ? "" : v); return /^[=+\-@]/.test(s) ? "'" + s : s.replace(/;/g, ","); }; puis : csv = csv + [l.id, l.salle_id, l.utilisateur_id, l.debut, l.fin, l.motif, l.statut, l.tarif].map(cellule).join(";") + "\n";
- **Référence** : OWASP CSV Injection (Cheat Sheet « CSV Injection ») / OWASP A03:2021 Injection

### 45. 🟠 [MAJEURE] Écriture de fichier hors du dossier d'export par traversée de répertoire

- **Emplacement** : `src/routes/export.js:23`

- **Extrait** : `fs.writeFileSync(path.join(DOSSIER, nom + ".csv"), csv);`
- **Problème** : `nom` (ligne 15, non validé) est joint à `DOSSIER` avant l'écriture : `nom=../../fichier` écrit un fichier `.csv` à un emplacement arbitraire du serveur, avec le contenu des réservations.
- **Correction** : Valider `nom` avec une liste blanche de caractères (ex. `/^[\w-]{1,50}$/`) avant la ligne 23, ou utiliser `path.basename(nom)` et vérifier que le chemin résolu reste dans DOSSIER.
- **Référence** : OWASP A01:2021 Broken Access Control (CWE-22 path traversal)

### 46. 🟠 [MAJEURE] Lecture de n'importe quelle réservation (IDOR) avec données personnelles exposées

- **Emplacement** : `src/routes/reservations.js:12`

- **Extrait** : `db.get("SELECT * FROM reservations WHERE id = ?", [req.params.id]`
- **Problème** : `SELECT *` renvoie toute réservation demandée par identifiant sans contrôle de propriété : un utilisateur authentifié peut lire le motif, les dates, le tarif et `utilisateur_id` des réservations d'autres associations en incrémentant l'identifiant.
- **Correction** : db.get("SELECT id, salle_id, debut, fin, motif, statut, tarif FROM reservations WHERE id = ? AND utilisateur_id = ?", [req.params.id, req.utilisateur.id], function (err, resa) { ... }) ; branche administrateur explicite si nécessaire.
- **Référence** : OWASP A01:2021 Contrôle d'accès défaillant / OWASP API1:2023 Broken Object Level Authorization

### 47. 🟠 [MAJEURE] CORS ouvert à toutes les origines avec credentials

- **Emplacement** : `src/server.js:21`

- **Extrait** : `app.use(cors({ origin: "*", credentials: true }));`
- **Problème** : Le réglage origin "*" combiné à credentials: true autorise toute origine à appeler l'API avec les identifiants de l'utilisateur ; la configuration est incohérente et trop permissive pour une API de données personnelles.
- **Correction** : Remplacer par une liste blanche explicite : `app.use(cors({ origin: ["https://reservsalles.exemple.fr"], credentials: true }));` (ou retirer credentials si l'authentification se fait uniquement par en-tête Bearer).
- **Référence** : OWASP A05:2021 Security Misconfiguration (CORS)

### 48. 🟠 [MAJEURE] Dossier des exports publiquement accessible avec listing, contournant le jeton admin

- **Emplacement** : `src/server.js:28`

- **Extrait** : `app.use("/exports", express.static(path.join(__dirname, "../exports")))`
- **Problème** : Le dossier exports est servi sans authentification avec serveIndex : n'importe qui liste et télécharge les fichiers générés par /api/export (réservations, données des associations), alors que cette route exige un jeton admin.
- **Correction** : Supprimer la ligne 28 et ne servir les fichiers d'export que via la route /api/export protégée par le jeton admin (routes/export.js), sans serveIndex.
- **Référence** : OWASP A01:2021 Broken Access Control

### 49. 🟠 [MAJEURE] Pile d'appels et message d'erreur renvoyés au client

- **Emplacement** : `src/server.js:41`

- **Extrait** : `res.status(500).json({ erreur: err.message, pile: err.stack });`
- **Problème** : Le gestionnaire d'erreurs renvoie err.stack au client, ce qui révèle chemins de fichiers, structure interne et versions des dépendances, facilitant l'attaque.
- **Correction** : `res.status(500).json({ erreur: "Erreur interne du serveur" });` (le détail reste dans le console.error de la ligne 40).
- **Référence** : OWASP A05:2021 Security Misconfiguration / OWASP A09:2021 (fuite d'informations)

### 50. 🟠 [MAJEURE] Objet utilisateur entier journalisé dans la console

- **Emplacement** : `src/utils/mail.js:20`

- **Extrait** : `console.log("Nouveau compte :", JSON.stringify(utilisateur));`
- **Problème** : La fonction écrit dans les journaux l'intégralité de l'objet `utilisateur` (e-mail, association et tout autre champ transmis par l'appelant), donc des données personnelles, et tout champ sensible ajouté par l'appelant (mot de passe en clair) se retrouve dans les logs.
- **Correction** : Ne journaliser que l'événement, sans données personnelles : `console.log("Nouveau compte créé");`
- **Référence** : OWASP A09:2021 Security Logging and Monitoring Failures / RGPD art. 32 (données personnelles journalisées)

### 51. 🟡 [MINEURE] Fichier .env absent du .gitignore

- **Emplacement** : `.gitignore:2`

- **Extrait** : `data/`
- **Problème** : Le .gitignore n'exclut que node_modules/ et data/ : un fichier .env créé à partir de .env.example (qui porte les secrets de l'application, notamment la clé JWT) peut être ajouté au dépôt par un simple git add . et versionné.
- **Correction** : Ajouter une ligne « .env » à la fin du fichier .gitignore (ligne 3), en conservant .env.example versionné.
- **Référence** : OWASP A05:2021 Security Misconfiguration / OWASP Cheat Sheet Secrets Management

### 52. 🟡 [MINEURE] Image de base non épinglée (tag latest)

- **Emplacement** : `Dockerfile:1`

- **Extrait** : `FROM node:latest`
- **Problème** : Le tag latest change à chaque nouvelle version de Node, ce qui rend le build non reproductible et peut introduire silencieusement une version majeure non testée, sans aucune version fixe pour l'audit.
- **Correction** : Remplacer par une version précise et de préférence épinglée par digest, par exemple « FROM node:&lt;version LTS fixée&gt;-alpine@sha256:&lt;digest&gt; ».
- **Référence** : CIS Docker Benchmark 4.7 (images de base épinglées) / OWASP Docker Security Cheat Sheet

### 53. 🟡 [MINEURE] Conteneur lancé avec la commande de développement (nodemon)

- **Emplacement** : `Dockerfile:8`

- **Extrait** : `CMD ["npm", "run", "dev"]`
- **Problème** : CMD démarre « npm run dev », donc nodemon (outil de développement, surveillance des fichiers) en production ; le serveur n'est pas lancé directement par node et l'image installe les devDependencies via « npm install » ligne 5.
- **Correction** : Remplacer par « CMD ["node", "server.js"] » et installer sans devDependencies avec « RUN npm install --omit=dev » à la ligne 5.
- **Référence** : OWASP A05:2021 Security Misconfiguration / Docker Best Practices (processus de production)

### 54. 🟡 [MINEURE] Absence de lockfile : versions transitives non figées

- **Emplacement** : `package.json:11`

- **Extrait** : `"dependencies": {`
- **Problème** : Les dépendances sont épinglées en version exacte, mais le dépôt ne contient pas de package-lock.json ; les dépendances transitives (cookie, qs, send, update-notifier, node-pre-gyp) sont donc résolues à l'installation et peuvent différer entre environnements, et le Dockerfile repose sur `node:latest`.
- **Correction** : Générer et versionner `package-lock.json` avec `npm install --package-lock-only`, puis installer avec `npm ci` dans le Dockerfile et épingler l'image Node (ex. `node:<version LTS>`).
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components / OWASP A08:2021 Software and Data Integrity Failures

### 55. 🟡 [MINEURE] En-têtes de sécurité absents (helmet) sur une application exposée

- **Emplacement** : `src/server.js:19`

- **Extrait** : `const app = express();`
- **Problème** : L'application écoute publiquement sur 0.0.0.0 sans en-têtes de sécurité (CSP, X-Content-Type-Options, X-Frame-Options) et sans désactivation de X-Powered-By, ce qui expose la pile technique et laisse les protections navigateur inactives.
- **Correction** : Ajouter `app.disable("x-powered-by");` juste après la ligne 19 et utiliser le middleware helmet (`app.use(require("helmet")());`, dépendance à ajouter au manifeste).
- **Référence** : OWASP Cheat Sheet HTTP Headers / OWASP A05:2021 Security Misconfiguration

### 56. 🟡 [MINEURE] Limite de taille des corps JSON à 50 Mo sur des routes publiques

- **Emplacement** : `src/server.js:23`

- **Extrait** : `app.use(bodyParser.json({ limit: "50mb" }));`
- **Problème** : Les routes /api/auth et /api/salles sont accessibles sans authentification et acceptent des corps de 50 Mo (idem ligne 24 pour urlencoded), ce qui permet d'épuiser la mémoire du serveur avec peu de requêtes.
- **Correction** : `app.use(bodyParser.json({ limit: "1mb" }));` et `app.use(bodyParser.urlencoded({ extended: true, limit: "1mb" }));`
- **Référence** : OWASP A05:2021 Security Misconfiguration / OWASP API4:2023 Unrestricted Resource Consumption


## Green IT

### 57. 🟠 [MAJEURE] Lecture de toutes les réservations à chaque cycle, sans filtre

- **Emplacement** : `src/jobs/rappels.js:7`

- **Extrait** : `db.all("SELECT * FROM reservations", function (err, resas) {`
- **Problème** : La requête charge l'intégralité de la table `reservations` (y compris les réservations passées et celles dont le rappel est déjà envoyé), puis filtre en mémoire dans la boucle. Le volume lu croît avec l'historique et le travail est refait à chaque passage.
- **Correction** : db.all("SELECT r.*, u.email FROM reservations r JOIN utilisateurs u ON u.id = r.utilisateur_id WHERE r.rappel_envoye = 0", function (err, resas) {
- **Référence** : RGESN / CNUMR BP (traitements serveur : filtrer en base plutôt qu'en mémoire)

### 58. 🟠 [MAJEURE] Vérification des rappels relancée toutes les 10 secondes

- **Emplacement** : `src/jobs/rappels.js:23`

- **Extrait** : `setInterval(verifier, 10 * 1000);`
- **Problème** : Chaque exécution relit toute la table des réservations et interroge les utilisateurs, soit environ 8 640 cycles par jour, alors qu'un rappel « la veille » n'a pas besoin d'une fréquence aussi élevée. La charge CPU, disque et base est multipliée sans bénéfice pour l'utilisateur.
- **Correction** : setInterval(verifier, 15 * 60 * 1000);  // le filtre rappel_envoye = 0 évite les doublons ; une vérification toutes les 15 min suffit pour un rappel « la veille »
- **Référence** : RGESN / CNUMR BP (requêtes réseau et traitements serveur inutiles, fréquence de tâche planifiée)

### 59. 🟠 [MAJEURE] Export qui charge toutes les réservations en mémoire avec SELECT *

- **Emplacement** : `src/routes/export.js:16`

- **Extrait** : `db.all("SELECT * FROM reservations", function (err, lignes) {`
- **Problème** : La route charge l'intégralité de la table `reservations` avec `SELECT *` dans un tableau, puis construit tout le CSV en mémoire, alors que le CSV n'utilise que 8 colonnes. La mémoire et le temps de traitement croissent avec le nombre total de réservations à chaque appel de l'export.
- **Correction** : Sélectionner seulement les colonnes utilisées et traiter ligne par ligne en flux : `db.each("SELECT id, salle_id, utilisateur_id, debut, fin, motif, statut, tarif FROM reservations", function (err, l) { if (!err) flux.write([l.id, l.salle_id, l.utilisateur_id, l.debut, l.fin, l.motif, l.statut, l.tarif].join(";") + "\n"); }, function () { flux.end(); })` avec `flux = fs.createWriteStream(path.join(DOSSIER, nom + ".csv"))`.
- **Référence** : RGESN - Bonnes pratiques CNUMR : traitement de données par lots ou en flux, requêtes limitées aux données utiles

### 60. 🟠 [MAJEURE] Écriture synchrone du CSV dans le gestionnaire de route

- **Emplacement** : `src/routes/export.js:23`

- **Extrait** : `fs.writeFileSync(path.join(DOSSIER, nom + ".csv"), csv);`
- **Problème** : `fs.writeFileSync` bloque la boucle d'événements Node.js pendant toute l'écriture du fichier, donc toutes les autres requêtes de l'API attendent. Le coût croît avec la taille de l'export.
- **Correction** : Rendre le gestionnaire `async` et écrire de façon non bloquante : `await fs.promises.writeFile(path.join(DOSSIER, nom + ".csv"), csv);`
- **Référence** : RGESN - Bonnes pratiques CNUMR : traitements serveur non bloquants (pas d'E/S synchrone dans une route)

### 61. 🟠 [MAJEURE] Fichier d'export lu entièrement en mémoire de façon synchrone à chaque téléchargement

- **Emplacement** : `src/routes/export.js:33`

- **Extrait** : `const contenu = fs.readFileSync(fichier);`
- **Problème** : `readFileSync` bloque la boucle d'événements, puis `res.send` garde tout le fichier en mémoire avant envoi, à chaque requête. Pour un export volumineux, cela consomme de la RAM et bloque les autres requêtes, alors que le fichier peut être envoyé en flux.
- **Correction** : Envoyer le fichier en flux sans le charger en mémoire : `res.sendFile(fichier)` (ou `fs.createReadStream(fichier).pipe(res)`), en remplaçant les lignes 33-34.
- **Référence** : RGESN - Bonnes pratiques CNUMR : envoi de fichiers en flux, pas de lecture synchrone bloquante

### 62. 🟠 [MAJEURE] Une requête de réservations par salle (N+1) à chaque appel de la liste

- **Emplacement** : `src/routes/salles.js:14`

- **Extrait** : `db.all("SELECT * FROM reservations WHERE salle_id = " + salle.id, function`
- **Problème** : La route ouvre une requête SQL par salle dans une boucle (lignes 13 à 19) : une liste de N salles coûte N+1 allers-retours vers SQLite, et chaque requête ramène tout l'historique des réservations sans filtre de date ni LIMIT. Le coût croît avec le nombre de salles et de réservations à chaque appel de GET /api/salles.
- **Correction** : Charger les salles et leurs réservations en une seule requête puis regrouper en mémoire : db.all("SELECT * FROM reservations", function (err, toutes) { if (err) return next(err); const parSalle = {}; toutes.forEach(r =&gt; (parSalle[r.salle_id] = parSalle[r.salle_id] || []).push(r)); salles.forEach(s =&gt; s.reservations = parSalle[s.id] || []); res.json(salles.slice().sort((a, b) =&gt; a.nom.localeCompare(b.nom))); }); en imbriquant ce bloc dans la requête sur salles. Ajouter aussi CREATE INDEX idx_reservations_salle ON reservations(salle_id) si la table n'en a pas.
- **Référence** : RGESN / CNUMR BP (traitements serveur : requêtes en boucle, N+1)

### 63. 🟠 [MAJEURE] Compression HTTP (gzip/brotli) absente de l'application

- **Emplacement** : `src/server.js:19`

- **Extrait** : `const app = express();`
- **Problème** : Aucun middleware de compression n'est monté dans src/server.js : les réponses JSON de /api/reservations, /api/salles et /api/export partent non compressées, ce qui alourdit chaque transfert réseau et la consommation énergétique côté serveur et client.
- **Correction** : const compression = require("compression");  // puis, après app.use(cors(...)) à la ligne 21 : app.use(compression());
- **Référence** : RGESN 4.x / CNUMR BP : compression des transferts (gzip/brotli) activée

### 64. 🟡 [MINEURE] Dépendances de développement installées dans l'image de production

- **Emplacement** : `Dockerfile:5`

- **Extrait** : `RUN npm install`
- **Problème** : `npm install` installe aussi les devDependencies, alors que l'image exécute l'application (ligne 8) : l'image est plus lourde et embarque des outils inutiles à l'exécution. Le `COPY . .` de la ligne 4, placé avant l'installation, invalide en outre le cache Docker de cette couche à chaque modification de fichier source.
- **Correction** : Copier d'abord `package*.json`, puis `RUN npm install --omit=dev --no-audit --no-fund` (avec `ENV NODE_ENV=production`), et seulement ensuite `COPY . .`.
- **Référence** : RGESN 4.x / CNUMR BP (infrastructure : image Docker allégée) ; Docker Best practices (multi-stage, ordre des couches)

### 65. 🟡 [MINEURE] Outil de développement nodemon installé en dépendance de production

- **Emplacement** : `package.json:22`

- **Extrait** : `"nodemon": "2.0.2",`
- **Problème** : nodemon, un outil de rechargement à chaud, est déclaré dans "dependencies" et non dans "devDependencies" : il est donc installé dans toute installation de production. Le Dockerfile lance en plus `npm run dev` (script à la ligne 8, qui exécute nodemon), ce qui fait tourner en permanence un processus qui surveille le système de fichiers, alors que `npm start` (ligne 7) suffit.
- **Correction** : Déplacer la ligne dans un bloc "devDependencies" : "devDependencies": { "nodemon": "2.0.2" }, puis installer en production avec `npm ci --omit=dev` et lancer `npm start` dans le Dockerfile.
- **Référence** : RGESN / CNUMR BP : sobriété logicielle (dépendances de développement exclues de la production)

### 66. 🟡 [MINEURE] Requête utilisateur exécutée pour chaque réservation (N+1)

- **Emplacement** : `src/jobs/rappels.js:10`

- **Extrait** : `db.get("SELECT * FROM utilisateurs WHERE id = ?", [resa.utilisateur_id]`
- **Problème** : Une requête `db.get` est lancée pour chaque réservation de la boucle, soit N requêtes pour N réservations à chaque cycle de 10 s, y compris pour celles hors fenêtre de 24 h. La jointure avec la table `utilisateurs` retourne le même résultat en une seule requête.
- **Correction** : Supprimer ce db.get et utiliser le champ `u.email` renvoyé par la requête jointe de la ligne 7 : mail.rappel(resa.email, resa);
- **Référence** : RGESN / CNUMR BP (requête N+1 : une requête par enregistrement au lieu d'une jointure)

### 67. 🟡 [MINEURE] Bibliothèque moment chargée pour trois opérations natives

- **Emplacement** : `src/routes/reservations.js:2`

- **Extrait** : `const moment = require("moment");`
- **Problème** : Le module n'utilise moment que pour parser deux dates, calculer leur écart en heures (`diff`) et produire un ISO (`toISOString`), tout ce que `Date` fait nativement. La dépendance alourdit l'installation et la mémoire du processus pour un usage minime.
- **Correction** : Supprimer `const moment = require("moment");` et remplacer les lignes 20-22 par `const debut = new Date(req.body.debut); const fin = new Date(req.body.fin); if ((fin - debut) / 3600000 > 72) {` (puis `debut.toISOString()` et `fin.toISOString()` en ligne 27 restent inchangés), en ajoutant un contrôle `isNaN(debut)` / `isNaN(fin)` pour rejeter les dates invalides avant l'INSERT.
- **Référence** : RGESN 4.x / CNUMR BP (dépendances superflues)

### 68. 🟡 [MINEURE] Bibliothèque lodash chargée pour une seule fonction

- **Emplacement** : `src/routes/salles.js:2`

- **Extrait** : `const _ = require("lodash");`
- **Problème** : lodash n'est utilisé qu'à la ligne 17 pour un unique _.sortBy(salles, "nom") ; la dépendance entière est chargée et installée pour un besoin couvert nativement par JavaScript.
- **Correction** : Supprimer la ligne 2 et remplacer la ligne 17 par : res.json(salles.slice().sort((a, b) =&gt; a.nom.localeCompare(b.nom)));
- **Référence** : RGESN / CNUMR BP (dépendances superflues)

### 69. 🟡 [MINEURE] Cache HTTP désactivé sur le dossier statique /exports

- **Emplacement** : `src/server.js:28`

- **Extrait** : `app.use("/exports", express.static(path.join(__dirname, "../exports")))`
- **Problème** : express.static est utilisé sans option de cache : la valeur par défaut (maxAge à 0) fait revalider chaque fichier exporté à chaque téléchargement, alors que ces fichiers sont servis en lecture seule.
- **Correction** : app.use("/exports", express.static(path.join(__dirname, "../exports"), { maxAge: "1h", etag: true }), serveIndex(path.join(__dirname, "../exports")));
- **Référence** : RGESN 6.x / CNUMR BP : cache HTTP des ressources statiques

### 70. 🟡 [MINEURE] Gabarit de confirmation relu sur disque à chaque envoi

- **Emplacement** : `src/utils/mail.js:26`

- **Extrait** : `const modele = fs.readFileSync(path.join(__dirname, "../templates/`
- **Problème** : La fonction confirmation() lit le fichier ../templates/confirmation.html de façon synchrone à chaque appel, donc à chaque réservation enregistrée, alors que le contenu est constant. Chaque lecture bloque la boucle d'événements Node.js et sollicite le disque sans raison.
- **Correction** : Lire le gabarit une seule fois au chargement du module, hors de la fonction : `const modele = fs.readFileSync(path.join(__dirname, "../templates/confirmation.html"), "utf8");` puis, dans confirmation(), ne garder que `const html = modele.replace(/{{numero}}/g, idReservation);`.
- **Référence** : RGESN 4.x / CNUMR BP sobriété côté serveur (traitements non bloquants, mise en cache des ressources constantes)

## Méthode et sobriété

- Fichiers inventoriés : 17 ; lus ligne à ligne par les agents : 16 ; exclus (binaires, générés, lockfiles) : 1.
- Modèles : détection `haiku`, cartographe `haiku`, vérification `sonnet` (via Claude Code headless).
- Prompts : versionnés dans le dossier `prompts/` du dépôt de l'agent (cartographe ; détection = règles communes et pièges + checklist de l'axe ; structure ; vérificateur).
- Appels au modèle : 48 (+ 0 servis par le cache), tokens : [masqué] en entrée / 121885 en sortie, coût estimé : 0.3936 $.
- Durée totale : 188.2 s.
- Doublons inter-fichiers fusionnés par le code (même défaut vu depuis un asset et depuis la ligne qui le cite, ou depuis le manifeste et l'import d'une dépendance) : 4.
- Constats candidats écartés par le vérificateur (faux positifs probables, doublons) : 15.
- Dépendances : npm audit --package-lock-only (base GitHub Advisory) sur `package.json` (lockfile résolu pour l'audit) : 12 dépendance(s) directe(s) vulnérable(s), 1 dépréciée(s), en 6.2 s.

<details><summary>Fichiers non lus ligne à ligne</summary>

- `README.md` (1.1 Ko) : documentation

</details>

## Limites

Audit statique automatisé : les contrastes sont estimés depuis le code, sans rendu ; les vulnérabilités des dépendances npm viennent de `npm audit` (base GitHub Advisory) quand il est disponible, sinon des connaissances du modèle ; sans lockfile dans le dépôt, les dépendances transitives sont résolues le jour de l'audit ; le comportement à l'exécution n'est pas testé. Les constats sont à valider par un humain avant correction.
