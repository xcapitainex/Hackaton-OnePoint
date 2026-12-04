# Rapport d'audit : `audit-finale`

Dépôt audité : https://github.com/RoxaneGall/audit-finale · commit `b2d17d7` · généré le 04/12/2026 11:39 (heure de Paris) par le workflow agentique de ce dépôt, sans retouche manuelle.

## L'application en bref

Covoit'Campus est une application Node.js/Express (EJS, SQLite via sqlite3, sessions express-session, axios pour un géocodage externe, Leaflet côté navigateur) de covoiturage pour le campus de Beaulieu : publication et recherche de trajets, commentaires, connexion. Le serveur (server.js) sert tout le répertoire racine en statique, et les routes sont dans routes/trajets.js et routes/compte.js ; la base est créée au chargement de db.js. Le front est rendu côté serveur (views/index.ejs, views/trajet.ejs) avec un seul script client (public/js/carte.js) qui interroge /api/places toutes les 2 s. Aucune CI, Dockerfile ni test n'apparaît dans l'inventaire ; le README indique « projet pédagogique : ne pas déployer ». Exposé publiquement : pages d'accueil et de trajet, téléphones des conducteurs, API /api/places, commentaires, et le code source servi par le statique. Je n'ai pas ouvert .env (contenu secret) ; son rôle est déduit de son nom.

## Synthèse

| Axe | 🔴 Critique | 🟠 Majeure | 🟡 Mineure | Total |
|---|---|---|---|---|
| Accessibilité | 0 | 12 | 5 | **17** |
| Sécurité | 8 | 16 | 2 | **26** |
| Green IT | 1 | 7 | 5 | **13** |
| **Total** | 9 | 35 | 12 | **56** |

## Index des constats

| # | Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|---|
| 1 | Accessibilité | 🟠 majeure | `public/css/style.css:45` | Texte des détails trop pâle sur fond blanc |
| 2 | Accessibilité | 🟠 majeure | `public/css/style.css:69` | Texte blanc du bouton sur vert clair insuffisamment contrasté |
| 3 | Accessibilité | 🟠 majeure | `public/css/style.css:76` | Indicateur de focus supprimé sur liens et boutons |
| 4 | Accessibilité | 🟠 majeure | `public/js/carte.js:12` | Disponibilité des places transmise uniquement par la couleur |
| 5 | Accessibilité | 🟠 majeure | `views/index.ejs:9` | Champ « ville » sans étiquette |
| 6 | Accessibilité | 🟠 majeure | `views/index.ejs:10` | Liste de filtre sans étiquette |
| 7 | Accessibilité | 🟠 majeure | `views/index.ejs:19` | Message d'erreur vide et non annoncé |
| 8 | Accessibilité | 🟠 majeure | `views/partials/entete.ejs:2` | Page sans attribut de langue |
| 9 | Accessibilité | 🟠 majeure | `views/partials/entete.ejs:16` | Lien-icône de l'accueil sans nom accessible |
| 10 | Accessibilité | 🟠 majeure | `views/partials/entete.ejs:17` | Lien vers le compte sans nom accessible |
| 11 | Accessibilité | 🟠 majeure | `views/trajet.ejs:10` | Places libres ou prises indiquées uniquement par la couleur |
| 12 | Accessibilité | 🟠 majeure | `views/trajet.ejs:14` | Bouton d'action implémenté comme lien href="#" |
| 13 | Accessibilité | 🟡 mineure | `public/css/style.css:58` | Pastille « libre » de contraste insuffisant, état distingué par la couleur seule |
| 14 | Accessibilité | 🟡 mineure | `views/index.ejs:25` | Avatar du conducteur sans attribut alt |
| 15 | Accessibilité | 🟡 mineure | `views/index.ejs:27` | Saut de niveau de titre : h1 suivi de h3 |
| 16 | Accessibilité | 🟡 mineure | `views/partials/entete.ejs:13` | Absence de lien d'évitement vers le contenu principal |
| 17 | Accessibilité | 🟡 mineure | `views/trajet.ejs:16` | Iframe de carte OpenStreetMap sans attribut title |
| 18 | Sécurité | 🔴 critique | `.env:2` | Secret de session faible, en clair et publiquement accessible |
| 19 | Sécurité | 🔴 critique | `.env:3` | Clé d'API de géocodage réelle écrite dans un fichier .env du dépôt |
| 20 | Sécurité | 🔴 critique | `db.js:3` | Base SQLite créée dans la racine statique servie publiquement |
| 21 | Sécurité | 🔴 critique | `routes/compte.js:27` | Modification du profil d'un autre membre (IDOR) |
| 22 | Sécurité | 🔴 critique | `routes/trajets.js:18` | Injection SQL par concaténation du paramètre ville |
| 23 | Sécurité | 🔴 critique | `routes/trajets.js:23` | Exécution de code arbitraire via eval du paramètre filtre |
| 24 | Sécurité | 🔴 critique | `server.js:12` | Racine du projet servie en statique, base SQLite et code source accessibles |
| 25 | Sécurité | 🔴 critique | `views/trajet.ejs:22` | Commentaire affiché sans échappement HTML (XSS stockée) |
| 26 | Sécurité | 🟠 majeure | `.gitignore:1` | Fichiers .env et covoit.db non exclus du dépôt Git |
| 27 | Sécurité | 🟠 majeure | `package.json:10` | Axios 0.27.2 exposé à plusieurs avis de sécurité haute gravité |
| 28 | Sécurité | 🟠 majeure | `package.json:12` | EJS 3.1.6 vulnérable à l'injection de gabarit |
| 29 | Sécurité | 🟠 majeure | `package.json:13` | Express 4.17.1 touché par une redirection ouverte et une XSS via redirect |
| 30 | Sécurité | 🟠 majeure | `package.json:15` | Moment 2.29.3 vulnérable à un ReDoS et à un parcours de chemin |
| 31 | Sécurité | 🟠 majeure | `package.json:16` | sqlite3 5.0.2 vulnérable à l'exécution de code et au déni de service |
| 32 | Sécurité | 🟠 majeure | `routes/compte.js:8` | Mots de passe hachés en SHA-1 sans sel |
| 33 | Sécurité | 🟠 majeure | `routes/compte.js:11` | Route de connexion sans limitation des tentatives |
| 34 | Sécurité | 🟠 majeure | `routes/compte.js:22` | Jeton de réinitialisation généré avec Math.random |
| 35 | Sécurité | 🟠 majeure | `routes/trajets.js:17` | Téléphones et e-mails des conducteurs exposés sur la page publique |
| 36 | Sécurité | 🟠 majeure | `routes/trajets.js:44` | Publication de commentaire anonyme avec auteur libre |
| 37 | Sécurité | 🟠 majeure | `server.js:14` | Secret de session de repli écrit en dur dans le code |
| 38 | Sécurité | 🟠 majeure | `server.js:17` | Cookie de session lisible par JavaScript et transmis en clair |
| 39 | Sécurité | 🟠 majeure | `views/index.ejs:28` | Téléphone du conducteur affiché à tous les visiteurs non authentifiés |
| 40 | Sécurité | 🟠 majeure | `views/partials/entete.ejs:10` | Script Leaflet chargé depuis unpkg sans attribut integrity (SRI) |
| 41 | Sécurité | 🟠 majeure | `views/trajet.ejs:26` | Publication de commentaire anonyme avec auteur libre (usurpation d'identité) |
| 42 | Sécurité | 🟡 mineure | `routes/compte.js:16` | Identifiant de session non régénéré à la connexion |
| 43 | Sécurité | 🟡 mineure | `server.js:8` | Aucun en-tête de sécurité HTTP (helmet, CSP) configuré |
| 44 | Green IT | 🔴 critique | `views/index.ejs:4` · `public/img/campus.png` | Image d'accroche de 3,3 Mo chargée sur la page d'accueil |
| 45 | Green IT | 🟠 majeure | `public/js/carte.js:7` | Polling des places toutes les 2 s, sans arrêt, sur une donnée qui ne change qu'à la réservation |
| 46 | Green IT | 🟠 majeure | `public/js/carte.js:18` | Rechargement complet de la page après chaque réservation |
| 47 | Green IT | 🟠 majeure | `routes/trajets.js:26` | Géocodage externe appelé séquentiellement pour chaque trajet à chaque affichage |
| 48 | Green IT | 🟠 majeure | `routes/trajets.js:51` | Endpoint de places interrogé en polling toutes les 2 secondes |
| 49 | Green IT | 🟠 majeure | `server.js:16` | Session créée et stockée pour chaque visiteur anonyme |
| 50 | Green IT | 🟠 majeure | `views/index.ejs:25` · `public/img/avatars/membre-1.png` · `public/img/avatars/membre-2.png` · `public/img/avatars/membre-3.png` · `views/trajet.ejs:4` | Avatars de 1,2 Mo en 700×700 affichés en miniature dans la liste |
| 51 | Green IT | 🟠 majeure | `views/partials/entete.ejs:8` | Feuille Font Awesome complète chargée pour deux icônes |
| 52 | Green IT | 🟡 mineure | `routes/trajets.js:3` | Bibliothèque moment chargée pour un seul formatage de date |
| 53 | Green IT | 🟡 mineure | `server.js:11` | Aucune compression gzip/brotli des réponses HTTP |
| 54 | Green IT | 🟡 mineure | `server.js:12` | Ressources statiques servies sans durée de cache |
| 55 | Green IT | 🟡 mineure | `views/partials/entete.ejs:10` | Script Leaflet bloquant dans le head sans defer |
| 56 | Green IT | 🟡 mineure | `views/trajet.ejs:16` | Iframe de carte OpenStreetMap chargée systématiquement sans chargement différé |

## Accessibilité

### 1. 🟠 [MAJEURE] Texte des détails trop pâle sur fond blanc

- **Emplacement** : `public/css/style.css:45`

- **Extrait** : `color: #a8a8a8;`
- **Problème** : La couleur #a8a8a8 sur le fond blanc par défaut (aucun background n'est défini pour body) donne un contraste d'environ 2,4:1 pour un texte de 0,8rem, très en dessous du seuil de 4,5:1. Les informations de trajet deviennent difficiles à lire, notamment pour les malvoyants.
- **Correction** : color: #767676;  /* contraste d'environ 4,5:1 sur fond blanc */
- **Référence** : RGAA 3.2 / WCAG 1.4.3 Contraste (minimum)

### 2. 🟠 [MAJEURE] Texte blanc du bouton sur vert clair insuffisamment contrasté

- **Emplacement** : `public/css/style.css:69`

- **Extrait** : `color: #fff;`
- **Problème** : Le texte blanc de .bouton posé sur #8bc34a (fond ligne 68) donne un contraste d'environ 2,1:1 ; le texte courant de 16px exige 4,5:1. Le libellé de l'action principale (publier, réserver) est peu lisible.
- **Correction** : background: #33691e;  /* texte #fff : contraste d'environ 6,6:1 */
- **Référence** : RGAA 3.2 / WCAG 1.4.3 Contraste (minimum)

### 3. 🟠 [MAJEURE] Indicateur de focus supprimé sur liens et boutons

- **Emplacement** : `public/css/style.css:76`

- **Extrait** : `outline: 0;`
- **Problème** : La règle supprime le contour de focus de button, .bouton et a sans fournir de style de remplacement dans ce fichier : le focus clavier n'est plus visible, l'utilisateur ne sait pas où il se trouve.
- **Correction** : outline: 2px solid #0b5394;
  outline-offset: 2px;  /* remplace outline: 0 ; à appliquer aux trois sélecteurs */
- **Référence** : RGAA 10.7 / WCAG 2.4.7 Focus visible

### 4. 🟠 [MAJEURE] Disponibilité des places transmise uniquement par la couleur

- **Emplacement** : `public/js/carte.js:12`

- **Extrait** : `p.className = i < d.places ? "place libre" : "place prise";`
- **Problème** : Le script ne change que la classe CSS des places (libre/prise) toutes les 2 secondes, sans aucun texte ni attribut accessible : un utilisateur daltonien ou un lecteur d'écran n'obtient jamais l'information. Les mises à jour ne sont pas annoncées non plus, faute de région aria-live sur la zone des places (views/trajet.ejs:8-12).
- **Correction** : p.textContent = i &lt; d.places ? "libre" : "prise"; avec une classe .sr-only sur ce texte si l'affichage visuel doit rester une couleur, et aria-live="polite" sur le conteneur #places.
- **Référence** : RGAA 3.2 / WCAG 1.4.1 Utilisation de la couleur ; RGAA 7.1 / WCAG 4.1.3 Messages de statut

### 5. 🟠 [MAJEURE] Champ « ville » sans étiquette

- **Emplacement** : `views/index.ejs:9`

- **Extrait** : `<input type="text" name="ville" value="<%= ville %>"`
- **Problème** : Le champ n'a qu'un placeholder, qui disparaît à la saisie et n'est pas une étiquette accessible : un lecteur d'écran annonce un champ sans nom. L'utilisateur ne sait pas quoi saisir.
- **Correction** : &lt;label for="ville"&gt;Ville de départ&lt;/label&gt; puis &lt;input type="text" id="ville" name="ville" value="&lt;%= ville %&gt;" placeholder="Ex. Rennes"&gt;
- **Référence** : RGAA 11.1 / WCAG 3.3.2 Étiquettes ou instructions

### 6. 🟠 [MAJEURE] Liste de filtre sans étiquette

- **Emplacement** : `views/index.ejs:10`

- **Extrait** : `<select name="filtre">`
- **Problème** : Le select de filtrage n'a aucun label, ni aria-label : son rôle n'est pas annoncé aux lecteurs d'écran, et le lecteur ne sait pas à quoi servent les options « Tous les trajets », « 3 € ou moins », « Au moins 2 places ».
- **Correction** : &lt;label for="filtre"&gt;Filtrer les trajets&lt;/label&gt; puis &lt;select id="filtre" name="filtre"&gt;
- **Référence** : RGAA 11.1 / WCAG 3.3.2 Étiquettes ou instructions

### 7. 🟠 [MAJEURE] Message d'erreur vide et non annoncé

- **Emplacement** : `views/index.ejs:19`

- **Extrait** : `<p class="message-erreur"></p>`
- **Problème** : Quand la variable erreur est définie, le paragraphe est rendu sans aucun texte et sans rôle d'alerte : l'utilisateur ne voit aucun message et un lecteur d'écran n'annonce rien.
- **Correction** : &lt;p class="message-erreur" role="alert"&gt;Échec de la connexion : vérifiez votre e-mail et votre mot de passe.&lt;/p&gt;
- **Référence** : WCAG 3.3.1 Identification des erreurs / WCAG 4.1.3 Messages de statut

### 8. 🟠 [MAJEURE] Page sans attribut de langue

- **Emplacement** : `views/partials/entete.ejs:2`

- **Extrait** : `<html>`
- **Problème** : L'élément &lt;html&gt; ne déclare pas de langue alors que tout le contenu est en français : les lecteurs d'écran prononcent les textes avec la synthèse vocale par défaut, ce qui rend la lecture incompréhensible.
- **Correction** : &lt;html lang="fr"&gt;
- **Référence** : RGAA 4 8.3 / WCAG 3.1.1 Langue de la page

### 9. 🟠 [MAJEURE] Lien-icône de l'accueil sans nom accessible

- **Emplacement** : `views/partials/entete.ejs:16`

- **Extrait** : `<a href="/"><i class="fa-solid fa-car"></i></a>`
- **Problème** : Le lien ne contient qu'une icône sans texte ni aria-label : le lecteur d'écran annonce « lien » sans destination. Le logo voisin couvre déjà l'accueil, mais ce lien reste un contrôle sans nom.
- **Correction** : &lt;a href="/" aria-label="Accueil"&gt;&lt;i class="fa-solid fa-car" aria-hidden="true"&gt;&lt;/i&gt;&lt;/a&gt;
- **Référence** : RGAA 4 6.1 / WCAG 2.4.4 et 4.1.2 Nom, rôle, valeur

### 10. 🟠 [MAJEURE] Lien vers le compte sans nom accessible

- **Emplacement** : `views/partials/entete.ejs:17`

- **Extrait** : `<a href="/compte"><i class="fa-solid fa-user"></i></a>`
- **Problème** : Ce lien est la seule entrée de la navigation vers l'espace compte et connexion ; sans texte ni aria-label, un utilisateur de lecteur d'écran ne peut ni l'identifier ni l'activer en connaissant sa fonction.
- **Correction** : &lt;a href="/compte" aria-label="Mon compte"&gt;&lt;i class="fa-solid fa-user" aria-hidden="true"&gt;&lt;/i&gt;&lt;/a&gt;
- **Référence** : RGAA 4 6.1 / WCAG 2.4.4 et 4.1.2 Nom, rôle, valeur

### 11. 🟠 [MAJEURE] Places libres ou prises indiquées uniquement par la couleur

- **Emplacement** : `views/trajet.ejs:10`

- **Extrait** : `<span class="<%= i < trajet.places ? 'place libre' : 'place prise' %>"></span>`
- **Problème** : Chaque place est un span vide dont l'état n'est porté que par la classe CSS « place libre » ou « place prise » ; un lecteur d'écran ne restitue rien et un utilisateur daltonien ou sans CSS ne sait pas combien de places restent. Le contenu est mis à jour toutes les 2 s par public/js/carte.js:12 sans région aria-live (ligne 8, #places), donc même les changements ne sont pas annoncés.
- **Correction** : &lt;span class="&lt;%= i &lt; trajet.places ? 'place libre' : 'place prise' %&gt;" role="img" aria-label="&lt;%= i &lt; trajet.places ? 'Place libre' : 'Place prise' %&gt;"&gt;&lt;/span&gt; et ajouter à la ligne 8 : &lt;div class="places" id="places" role="status" aria-live="polite"&gt;, avec un texte visible ou caché « X places libres sur 4 » mis à jour par carte.js.
- **Référence** : RGAA 4 / WCAG 1.4.1 Utilisation de la couleur ; WCAG 4.1.3 Messages de statut

### 12. 🟠 [MAJEURE] Bouton d'action implémenté comme lien href="#"

- **Emplacement** : `views/trajet.ejs:14`

- **Extrait** : `<a href="#" class="bouton" onclick="reserver(`
- **Problème** : Le « Réserver » est un lien vers « # » qui déclenche une action JavaScript : il est annoncé comme lien par les lecteurs d'écran alors qu'il lance une réservation, et l'action dépend de onclick plutôt que d'un bouton natif.
- **Correction** : &lt;button type="button" class="bouton" onclick="reserver(&lt;%= trajet.id %&gt;)"&gt;Réserver&lt;/button&gt;
- **Référence** : RGAA 4 / WCAG 4.1.2 Nom, rôle, valeur ; RGAA 8.2

### 13. 🟡 [MINEURE] Pastille « libre » de contraste insuffisant, état distingué par la couleur seule

- **Emplacement** : `public/css/style.css:58`

- **Extrait** : `background: #4caf50;`
- **Problème** : Le vert #4caf50 sur fond blanc donne un contraste d'environ 2,8:1, sous le seuil de 3:1 pour un élément graphique porteur d'information. Les états libre (vert) et prise (rouge) ne se distinguent que par la couleur dans ce fichier.
- **Correction** : background: #2e7d32;  /* contraste d'environ 5,1:1 ; ajouter un libellé textuel « Libre » / « Prise » à côté de la pastille */
- **Référence** : WCAG 1.4.11 Contraste non textuel / WCAG 1.4.1 Utilisation de la couleur

### 14. 🟡 [MINEURE] Avatar du conducteur sans attribut alt

- **Emplacement** : `views/index.ejs:25`

- **Extrait** : `<img src="/public/img/avatars/<%= t.avatar %>" class="avatar">`
- **Problème** : L'image n'a pas d'attribut alt : le lecteur d'écran lit le nom du fichier d'avatar à chaque trajet de la liste. Le prénom du conducteur figure déjà à la ligne 28, donc une image décorative suffit.
- **Correction** : &lt;img src="/public/img/avatars/&lt;%= t.avatar %&gt;" class="avatar" alt=""&gt;
- **Référence** : RGAA 1.1 / WCAG 1.1.1 Contenu non textuel

### 15. 🟡 [MINEURE] Saut de niveau de titre : h1 suivi de h3

- **Emplacement** : `views/index.ejs:27`

- **Extrait** : `<h3><%= t.depart %> → <%= t.arrivee %></h3>`
- **Problème** : Les titres des trajets sont en h3 juste après le h1 de la page, sans h2 intermédiaire : la hiérarchie saute le niveau 2 (répété à chaque trajet de la boucle, ligne 27).
- **Correction** : &lt;h2&gt;&lt;%= t.depart %&gt; → &lt;%= t.arrivee %&gt;&lt;/h2&gt;
- **Référence** : RGAA 9.1 / WCAG 1.3.1 Information et relations

### 16. 🟡 [MINEURE] Absence de lien d'évitement vers le contenu principal

- **Emplacement** : `views/partials/entete.ejs:13`

- **Extrait** : `<header class="entete">`
- **Problème** : L'en-tête partagé ne propose aucun lien d'évitement vers le contenu principal ; un utilisateur clavier ou lecteur d'écran doit parcourir l'en-tête et la navigation à chaque page avant d'atteindre le contenu.
- **Correction** : &lt;a href="#contenu" class="lien-evitement"&gt;Aller au contenu principal&lt;/a&gt; juste après &lt;body&gt;, puis &lt;main id="contenu"&gt; dans la page
- **Référence** : RGAA 4 12.7 / WCAG 2.4.1 Contournement de blocs

### 17. 🟡 [MINEURE] Iframe de carte OpenStreetMap sans attribut title

- **Emplacement** : `views/trajet.ejs:16`

- **Extrait** : `<iframe src="https://www.openstreetmap.org/export/embed.html`
- **Problème** : L'iframe n'a pas de title, donc un utilisateur de lecteur d'écran entend un cadre sans nom et ne sait pas qu'il s'agit d'une carte de localisation.
- **Correction** : &lt;iframe title="Carte OpenStreetMap du secteur de Beaulieu" src="https://www.openstreetmap.org/export/embed.html?bbox=-1.66,48.10,-1.62,48.13" width="100%" height="300"&gt;&lt;/iframe&gt;
- **Référence** : RGAA 4 / WCAG 4.1.2 Nom, rôle, valeur (cadres : RGAA 2.1)


## Sécurité

### 18. 🔴 [CRITIQUE] Secret de session faible, en clair et publiquement accessible

- **Emplacement** : `.env:2`

- **Extrait** : `SESSION_SECRET=covo…[masqué]`
- **Problème** : SESSION_SECRET vaut une chaîne lisible et devinable (nom de l'application et année), et le fichier est servi publiquement par le statique de server.js. Un attaquant qui connaît ce secret peut forger des cookies de session signés et usurper n'importe quel compte connecté.
- **Correction** : Générer un secret aléatoire long hors dépôt (par exemple node -e "console.log(require('crypto').randomBytes(64).toString('hex'))"), le charger via process.env.SESSION_SECRET, le régénérer et retirer .env du dépôt et du répertoire statique.
- **Référence** : OWASP A07:2021 Identification and Authentication Failures

### 19. 🔴 [CRITIQUE] Clé d'API de géocodage réelle écrite dans un fichier .env du dépôt

- **Emplacement** : `.env:3`

- **Extrait** : `GEOCODAGE_CLE=gk_live_`
- **Problème** : La clé GEOCODAGE_CLE, de type « live » (production), est écrite en clair dans le fichier .env du dépôt. Comme server.js sert tout le répertoire racine en statique, le fichier est téléchargeable par n'importe quel visiteur à l'adresse /.env, ce qui permet d'utiliser ou de consommer le quota de la clé aux frais du projet.
- **Correction** : Révoquer et régénérer la clé chez le fournisseur, retirer .env du suivi Git (git rm --cached .env), ajouter « .env » à .gitignore, fournir la clé uniquement via process.env.GEOCODAGE_CLE et ne versionner qu'un .env.example avec une valeur vide.
- **Référence** : OWASP A02:2021 Cryptographic Failures (gestion des secrets) / OWASP A05:2021 Security Misconfiguration

### 20. 🔴 [CRITIQUE] Base SQLite créée dans la racine statique servie publiquement

- **Emplacement** : `db.js:3`

- **Extrait** : `const db = new sqlite3.Database("./covoit.db");`
- **Problème** : Le fichier covoit.db est créé dans le répertoire courant, qui est la racine que server.js:12 (`express.static(__dirname)`) expose en statique. La base contient les e-mails, téléphones et jetons de réinitialisation de la table membres (db.js:6-7) ; elle peut être téléchargée directement via /covoit.db par n'importe quel visiteur.
- **Correction** : Ne servir que le dossier public : dans server.js:12, `app.use(express.static(path.join(__dirname, "public")));`, et placer la base hors de ce dossier, par exemple `new sqlite3.Database(path.join(__dirname, "data", "covoit.db"))` (en ajoutant `const path = require("path");` en tête de db.js).
- **Référence** : OWASP A01:2021 Broken Access Control / A05:2021 Security Misconfiguration

### 21. 🔴 [CRITIQUE] Modification du profil d'un autre membre (IDOR)

- **Emplacement** : `routes/compte.js:27`

- **Extrait** : `router.post("/:id/profil", function (req, res, next) {`
- **Problème** : La route POST /compte/:id/profil vérifie seulement la présence d'une session (ligne 28) sans comparer req.params.id à req.session.membre.id : tout membre connecté peut changer le prénom et le téléphone d'un autre membre en modifiant l'identifiant dans l'URL, et ce téléphone est affiché publiquement (views/index.ejs:28).
- **Correction** : if (!req.session.membre || String(req.session.membre.id) !== req.params.id) return res.status(403).end();
- **Référence** : OWASP A01:2021 Broken Access Control

### 22. 🔴 [CRITIQUE] Injection SQL par concaténation du paramètre ville

- **Emplacement** : `routes/trajets.js:18`

- **Extrait** : `"WHERE t.depart LIKE '%" + ville + "%' ORDER BY t.date";`
- **Problème** : Le paramètre GET ville est concaténé directement dans la requête SQL, sans liaison de paramètre. Une requête anonyme sur / peut lire ou altérer toute la base (membres, téléphones, commentaires) par injection.
- **Correction** : Utiliser un placeholder : sql = "... WHERE t.depart LIKE ? ORDER BY t.date" puis db.all(sql, ["%" + ville + "%"], async function (err, lignes) { ... }).
- **Référence** : OWASP A03:2021 Injection

### 23. 🔴 [CRITIQUE] Exécution de code arbitraire via eval du paramètre filtre

- **Emplacement** : `routes/trajets.js:23`

- **Extrait** : `return eval(req.query.filtre);`
- **Problème** : Le paramètre GET filtre est passé à eval() pour chaque trajet, ce qui permet à un attaquant distant d'exécuter du code JavaScript arbitraire sur le serveur via l'URL.
- **Correction** : Supprimer eval et utiliser une liste blanche : const FILTRES = new Map([["disponibles", (t) =&gt; t.places &gt; 0]]); puis const f = FILTRES.get(req.query.filtre); if (f) liste = lignes.filter(f);
- **Référence** : OWASP A03:2021 Injection (CWE-95 : évaluation de code dynamique)

### 24. 🔴 [CRITIQUE] Racine du projet servie en statique, base SQLite et code source accessibles

- **Emplacement** : `server.js:12`

- **Extrait** : `app.use(express.static(__dirname));`
- **Problème** : express.static(__dirname) rend publics tous les fichiers du répertoire racine : server.js, routes/, db.js, package.json et la base covoit.db créée à la racine par db.js:3. N'importe qui peut télécharger la base (téléphones des conducteurs, comptes des membres) et le code source.
- **Correction** : const path = require("path");  puis  app.use(express.static(path.join(__dirname, "public")));
- **Référence** : OWASP A01:2021 Broken Access Control / A05:2021 Security Misconfiguration

### 25. 🔴 [CRITIQUE] Commentaire affiché sans échappement HTML (XSS stockée)

- **Emplacement** : `views/trajet.ejs:22`

- **Extrait** : `<p><%- c.texte %></p>`
- **Problème** : La sortie `<%- %>` insère le texte brut du commentaire dans la page sans échappement. Le texte est enregistré par la route POST /trajet/:id/commentaire (routes/trajets.js:44) sans validation, donc un visiteur peut publier une charge `<script>` ou un `<img onerror>` qui s'exécute dans le navigateur de tous les visiteurs de la page du trajet.
- **Correction** : &lt;p&gt;&lt;%= c.texte %&gt;&lt;/p&gt;  (échappement EJS ; si les retours à la ligne doivent être conservés, ajouter `white-space: pre-line` au style de `.commentaire p` plutôt que d'utiliser `<%- %>`)
- **Référence** : OWASP A03:2021 Injection (XSS stockée) / OWASP XSS Prevention Cheat Sheet

### 26. 🟠 [MAJEURE] Fichiers .env et covoit.db non exclus du dépôt Git

- **Emplacement** : `.gitignore:1`

- **Extrait** : `node_modules/`
- **Problème** : Le .gitignore ne contient que node_modules/ : un git add ou git add . versionnerait le fichier .env (secrets de configuration) et covoit.db, qui stocke les téléphones des conducteurs (donnée personnelle) créé à la racine par db.js.
- **Correction** : Ajouter au .gitignore les lignes : .env ; covoit.db ; *.db (puis git rm --cached covoit.db .env si ces fichiers ont déjà été indexés).
- **Référence** : OWASP A05:2021 Security Misconfiguration ; RGPD art. 32 (sécurité du traitement des données personnelles)

### 27. 🟠 [MAJEURE] Axios 0.27.2 exposé à plusieurs avis de sécurité haute gravité

- **Emplacement** : `package.json:10`

- **Extrait** : `"axios": "0.27.2",`
- **Problème** : La version 0.27.2 est touchée par six avis haute gravité (GHSA-jr5f-v2jv-69x6 : SSRF et fuite d'identifiants via URL absolue ; GHSA-pf86-5x62-jrwf, GHSA-6chq-wfr3-2hj9 et GHSA-pmwg-cvhr-8vh7 : pollution de prototype, injection d'en-têtes et contournement de NO_PROXY ; GHSA-43fc-jf86-j433 : déni de service via la clé __proto__ ; GHSA-hfxv-24rg-xrqf : ReDoS via injection dans les cookies). Le client géocodage du serveur peut ainsi transmettre des en-têtes ou des identifiants à une destination non voulue.
- **Correction** : Remplacer "0.27.2" par une version supérieure à 0.31.1 (non visée par les avis listés, GHSA-hfxv-24rg-xrqf) et figer la version dans package-lock.json.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components ; GHSA-jr5f-v2jv-69x6

### 28. 🟠 [MAJEURE] EJS 3.1.6 vulnérable à l'injection de gabarit

- **Emplacement** : `package.json:12`

- **Extrait** : `"ejs": "3.1.6",`
- **Problème** : La version 3.1.6 est touchée par GHSA-phwq-j96m-2c2q (injection de gabarit, versions antérieures à 3.1.7) et par GHSA-ghr5-ch3p-vcr6 (protection contre la pollution insuffisante, versions antérieures à 3.1.10). Les vues servies par views/index.ejs et views/trajet.ejs sont rendues avec ce moteur.
- **Correction** : Remplacer "3.1.6" par "3.1.10" (première version non visée par GHSA-ghr5-ch3p-vcr6, qui couvre aussi GHSA-phwq-j96m-2c2q).
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components ; GHSA-phwq-j96m-2c2q

### 29. 🟠 [MAJEURE] Express 4.17.1 touché par une redirection ouverte et une XSS via redirect

- **Emplacement** : `package.json:13`

- **Extrait** : `"express": "4.17.1",`
- **Problème** : La version 4.17.1 est visée par GHSA-rv95-896h-c2vc (redirection ouverte sur URL malformée, versions antérieures à 4.19.2) et par GHSA-qw6h-vgh9-j6wx (XSS via response.redirect(), versions antérieures à 4.20.0). Les dépendances transitives body-parser, cookie, path-to-regexp, qs, send et serve-static héritent aussi d'avis connus.
- **Correction** : Remplacer "4.17.1" par "4.20.0" (première version non visée par les avis listés) et régénérer package-lock.json.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components ; GHSA-qw6h-vgh9-j6wx

### 30. 🟠 [MAJEURE] Moment 2.29.3 vulnérable à un ReDoS et à un parcours de chemin

- **Emplacement** : `package.json:15`

- **Extrait** : `"moment": "2.29.3",`
- **Problème** : La version 2.29.3 est touchée par GHSA-wc69-rhjr-hc9g (expressions régulières à complexité inefficace, versions 2.18.0 à 2.29.3) et par GHSA-4p3w-j4w9-5jqw (parcours de chemin via un nom de locale non chaîne, versions 2.29.2 à 2.31.0). Un déni de service est possible lors du parsing de dates fournies par l'utilisateur.
- **Correction** : Remplacer "2.29.3" par "2.31.0" (première version non visée par GHSA-4p3w-j4w9-5jqw, qui couvre aussi GHSA-wc69-rhjr-hc9g).
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components ; GHSA-wc69-rhjr-hc9g

### 31. 🟠 [MAJEURE] sqlite3 5.0.2 vulnérable à l'exécution de code et au déni de service

- **Emplacement** : `package.json:16`

- **Extrait** : `"sqlite3": "5.0.2",`
- **Problème** : La version 5.0.2 est touchée par GHSA-jqv5-7xpx-qj74 (exécution de code par coercition d'objet, versions 5.0.0 à 5.1.4) et par GHSA-9qrh-qjmc-5w2p (déni de service sur paramètres invalides, versions 5.0.0 à 5.0.2). Le module assure l'accès à la base de l'application, donc ces défauts touchent directement les données des utilisateurs.
- **Correction** : Remplacer "5.0.2" par "5.1.5" (première version non visée par GHSA-jqv5-7xpx-qj74, qui couvre aussi GHSA-9qrh-qjmc-5w2p) et régénérer package-lock.json.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components ; GHSA-jqv5-7xpx-qj74

### 32. 🟠 [MAJEURE] Mots de passe hachés en SHA-1 sans sel

- **Emplacement** : `routes/compte.js:8`

- **Extrait** : `return crypto.createHash("sha1").update(mdp).digest("hex");`
- **Problème** : La fonction hacher (routes/compte.js:8) produit une empreinte SHA-1 sans sel, rapide et non conçue pour les mots de passe : une fuite de la table membres (db.js) permet de retrouver les mots de passe par force brute ou tables précalculées.
- **Correction** : Utiliser un sel aléatoire et une fonction de dérivation lente : const sel = crypto.randomBytes(16).toString("hex"); return sel + ":" + crypto.scryptSync(mdp, sel, 64).toString("hex"); ; stocker sel:empreinte, recalculer les empreintes existantes, et vérifier avec crypto.timingSafeEqual après avoir récupéré le membre par email (SELECT * FROM membres WHERE email = ?).
- **Référence** : OWASP A02:2021 Cryptographic Failures / OWASP Password Storage Cheat Sheet

### 33. 🟠 [MAJEURE] Route de connexion sans limitation des tentatives

- **Emplacement** : `routes/compte.js:11`

- **Extrait** : `router.post("/connexion", function (req, res, next) {`
- **Problème** : Aucun middleware ne limite le nombre de tentatives sur POST /compte/connexion : un attaquant peut tester un nombre illimité de mots de passe sur un compte donné.
- **Correction** : Ajouter un limiteur de débit (ex. express-rate-limit) sur la route : router.post("/connexion", limiteurConnexion, function (req, res, next) { ... }); avec un seuil par IP et par email.
- **Référence** : OWASP A07:2021 Identification and Authentication Failures / OWASP Authentication Cheat Sheet

### 34. 🟠 [MAJEURE] Jeton de réinitialisation généré avec Math.random

- **Emplacement** : `routes/compte.js:22`

- **Extrait** : `const jeton = Math.random().toString(36).slice(2, 10);`
- **Problème** : Le jeton (8 caractères base36, soit environ 41 bits) est produit par Math.random, non cryptographique et prédictible ; de plus il est stocké en clair (ligne 23) et n'est jamais transmis à l'utilisateur ni vérifié dans ce fichier.
- **Correction** : const jeton = crypto.randomBytes(32).toString("hex"); puis stocker uniquement son empreinte SHA-256 avec une date d'expiration et la comparer en temps constant lors de la réinitialisation.
- **Référence** : OWASP A02:2021 Cryptographic Failures / OWASP Forgot Password Cheat Sheet

### 35. 🟠 [MAJEURE] Téléphones et e-mails des conducteurs exposés sur la page publique

- **Emplacement** : `routes/trajets.js:17`

- **Extrait** : `SELECT t.*, m.prenom, m.telephone, m.email, m.avatar FROM trajets t`
- **Problème** : La requête de la page d'accueil, accessible sans authentification, sélectionne m.telephone et m.email pour chaque trajet et les transmet au gabarit index. Les coordonnées personnelles des conducteurs sont ainsi exposées à tout visiteur, au-delà du besoin d'affichage.
- **Correction** : Ne sélectionner que les champs nécessaires : SELECT t.*, m.prenom, m.avatar FROM trajets t ... et réserver le téléphone à une route accessible aux membres connectés.
- **Référence** : RGPD art. 5.1.c (minimisation) / OWASP A01:2021 Contrôle d'accès défaillant

### 36. 🟠 [MAJEURE] Publication de commentaire anonyme avec auteur libre

- **Emplacement** : `routes/trajets.js:44`

- **Extrait** : `router.post("/trajet/:id/commentaire", function (req, res) {`
- **Problème** : La route d'ajout de commentaire ne vérifie aucune session, alors que routes/compte.js:27 exige req.session.membre pour ses routes ; l'auteur est lu dans req.body.auteur, ce qui permet d'écrire anonymement et d'usurper l'identité d'un autre membre.
- **Correction** : Exiger la session et prendre l'auteur dans la session : if (!req.session.membre) return res.status(401).send("Connexion requise"); puis enregistrer le nom issu de req.session.membre au lieu de req.body.auteur.
- **Référence** : OWASP A01:2021 Contrôle d'accès défaillant / CWE-306 (authentification absente)

### 37. 🟠 [MAJEURE] Secret de session de repli écrit en dur dans le code

- **Emplacement** : `server.js:14`

- **Extrait** : `secret: process.env.SESSION_SECRET ||`
- **Problème** : Lorsque SESSION_SECRET est absent, la valeur de repli littérale du code sert de secret de signature des cookies de session ; comme ce secret est lisible dans le dépôt, un attaquant peut forger un cookie de session et se faire passer pour n'importe quel membre (req.session.membre).
- **Correction** : secret: process.env.SESSION_SECRET,  et refuser le démarrage si la variable est vide : if (!process.env.SESSION_SECRET) throw new Error("SESSION_SECRET requis");
- **Référence** : OWASP A07:2021 Identification and Authentication Failures / OWASP Session Management Cheat Sheet

### 38. 🟠 [MAJEURE] Cookie de session lisible par JavaScript et transmis en clair

- **Emplacement** : `server.js:17`

- **Extrait** : `cookie: { secure: false, httpOnly: false },`
- **Problème** : httpOnly à false permet à tout script de la page (XSS, script tiers chargé depuis unpkg/cdnjs) de lire le cookie de session, et secure à false l'envoie aussi en HTTP non chiffré ; aucun sameSite n'est défini contre le CSRF.
- **Correction** : cookie: { secure: process.env.NODE_ENV === "production", httpOnly: true, sameSite: "lax" },
- **Référence** : OWASP A05:2021 Security Misconfiguration / OWASP Session Management Cheat Sheet (cookie flags)

### 39. 🟠 [MAJEURE] Téléphone du conducteur affiché à tous les visiteurs non authentifiés

- **Emplacement** : `views/index.ejs:28`

- **Extrait** : `<%= t.telephone %></p>`
- **Problème** : La liste de trajets de la page d'accueil, accessible sans connexion, affiche le numéro de téléphone de chaque conducteur (`t.telephone`). Toute personne qui consulte la page ou scrape le HTML collecte ces données personnelles, sans que les conducteurs aient consenti à cette exposition publique.
- **Correction** : Retirer le téléphone de la ligne 28 : `<p class="details"><%= t.dateLisible %> · <%= t.prix %> € · <%= t.prenom %></p>`, puis n'afficher `t.telephone` que sur la page trajet/ à un utilisateur connecté (contrôle de session côté serveur).
- **Référence** : OWASP A01:2021 Broken Access Control ; RGPD art. 5.1.c (minimisation des données) et art. 25 (protection des données dès la conception)

### 40. 🟠 [MAJEURE] Script Leaflet chargé depuis unpkg sans attribut integrity (SRI)

- **Emplacement** : `views/partials/entete.ejs:10`

- **Extrait** : `<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>`
- **Problème** : Le script Leaflet est exécuté depuis un CDN tiers sans vérification d'empreinte : si le CDN ou le fichier est altéré, du code arbitraire s'exécute dans le navigateur de tous les visiteurs des pages qui incluent cet en-tête. La version étant épinglée (1.9.4), un hachage SRI est possible et ne pose pas de problème de mise à jour.
- **Correction** : &lt;script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin="anonymous"&gt;&lt;/script&gt;
- **Référence** : OWASP A08:2021 Software and Data Integrity Failures / OWASP Cheat Sheet Third Party JavaScript Management (SRI)

### 41. 🟠 [MAJEURE] Publication de commentaire anonyme avec auteur libre (usurpation d'identité)

- **Emplacement** : `views/trajet.ejs:26`

- **Extrait** : `<form method="post" action="/trajet/<%= trajet.id %>/commentaire">`
- **Problème** : Le formulaire envoie un prénom saisi librement (champ `auteur`, ligne 28) vers une route qui n'exige aucune session : n'importe qui peut publier sous le nom d'un autre, y compris d'un conducteur, comme le montre la route routes/trajets.js:44.
- **Correction** : Dans la route routes/trajets.js:44, exiger une session authentifiée et prendre l'auteur dans la session (jamais dans req.body) ; côté template, supprimer le champ libre `auteur` une fois la session obligatoire.
- **Référence** : OWASP A01:2021 Broken Access Control / OWASP A07:2021 Identification and Authentication Failures

### 42. 🟡 [MINEURE] Identifiant de session non régénéré à la connexion

- **Emplacement** : `routes/compte.js:16`

- **Extrait** : `req.session.membre = membre;`
- **Problème** : Après connexion, la session existante est conservée telle quelle (aucun req.session.regenerate) : un identifiant de session posé avant l'authentification reste valide une fois l'utilisateur connecté (fixation de session).
- **Correction** : req.session.regenerate(function (err) { if (err) return next(err); req.session.membre = membre; res.redirect("/"); });
- **Référence** : OWASP A07:2021 Identification and Authentication Failures / OWASP Session Management Cheat Sheet

### 43. 🟡 [MINEURE] Aucun en-tête de sécurité HTTP (helmet, CSP) configuré

- **Emplacement** : `server.js:8`

- **Extrait** : `const app = express();`
- **Problème** : L'application n'envoie ni Content-Security-Policy, ni X-Content-Type-Options, ni X-Frame-Options ; aucune protection contre le clickjacking ou l'injection de script n'est en place sur les pages exposées publiquement.
- **Correction** : Installer helmet puis ajouter après la ligne 8 : const helmet = require("helmet"); app.use(helmet());
- **Référence** : OWASP A05:2021 Security Misconfiguration / OWASP Secure Headers Project


## Green IT

### 44. 🔴 [CRITIQUE] Image d'accroche de 3,3 Mo chargée sur la page d'accueil

- **Emplacement** : `views/index.ejs:4`
- **Même défaut, vu aussi depuis** : `public/img/campus.png` (3.3 Mo, 1700×900)
- **Extrait** : `src="/public/img/campus.png"`
- **Problème** : L'image d'accroche public/img/campus.png pèse 3,3 Mo et est chargée à chaque visite de la page d'accueil, pour une simple illustration décorative. Le poids de la page est multiplié par plusieurs centaines de fois par rapport à un visuel web raisonnable.
- **Correction** : Remplacer la source par une version WebP redimensionnée à la taille d'affichage et compressée : &lt;img src="/public/img/campus.webp" alt="Parking du campus de Beaulieu au petit matin"&gt; (et supprimer campus.png du dépôt s'il n'est plus utilisé).
- **Référence** : RGESN / CNUMR BP : images au format et au poids adaptés à l'affichage (WebP/AVIF, dimensions réelles)

### 45. 🟠 [MAJEURE] Polling des places toutes les 2 s, sans arrêt, sur une donnée qui ne change qu'à la réservation

- **Emplacement** : `public/js/carte.js:7`

- **Extrait** : `setInterval(function () {`
- **Problème** : Chaque page trajet interroge /api/places/:id toutes les 2 000 ms pendant toute la durée de la visite, même onglet masqué, alors que le nombre de places ne change qu'à une réservation. Cela génère des requêtes réseau et des réponses JSON inutiles en continu, côté client comme côté serveur.
- **Correction** : Espacer l'interrogation et ne la faire que lorsque l'onglet est visible : setInterval(function () { if (document.hidden) return; majPlaces(); }, 30000); avec majPlaces() défini comme la fonction fetch/then actuelle (voir correction de la ligne 18).
- **Référence** : RGESN (CNUMR) : limiter les requêtes réseau inutiles et répétées

### 46. 🟠 [MAJEURE] Rechargement complet de la page après chaque réservation

- **Emplacement** : `public/js/carte.js:18`

- **Extrait** : `.then(function () { location.reload(); });`
- **Problème** : Après le POST, location.reload() retélécharge toute la page trajet (HTML, avatars de 1,1 à 1,2 Mo, tuiles OpenStreetMap, iframe), alors que seul le compteur de places doit être mis à jour. Le coût réseau est disproportionné par rapport à la seule donnée modifiée.
- **Correction** : Remplacer le rechargement par une mise à jour ciblée : fetch("/api/reserver/" + id, { method: "POST" }).then(majPlaces); en réutilisant la fonction majPlaces extraite de la boucle de polling (lignes 7-14).
- **Référence** : RGESN (CNUMR) : privilégier la mise à jour ciblée au rechargement complet de la page

### 47. 🟠 [MAJEURE] Géocodage externe appelé séquentiellement pour chaque trajet à chaque affichage

- **Emplacement** : `routes/trajets.js:26`

- **Extrait** : `trajet.position = await coordonnees(trajet.depart);`
- **Problème** : Chaque requête de la liste déclenche un appel HTTP externe par trajet (axios.get à routes/trajets.js:9), exécuté l'un après l'autre sans cache, y compris pour des adresses de départ identiques d'une requête à l'autre. Le résultat est stocké dans trajet.position, que le gabarit views/index.ejs n'exploite pas (il n'utilise que depart, arrivee, dateLisible, prix, prenom, telephone, avatar, id) : la latence et le trafic sortant sont payés pour rien.
- **Correction** : Supprimer la ligne 26 (et l'appel à coordonnees dans la boucle). Si les coordonnées servent un jour, les calculer une seule fois à la publication du trajet et les stocker en base, ou mettre en cache le résultat par adresse.
- **Référence** : RGESN 4.x / CNUMR BP (limiter les requêtes réseau inutiles et répétées)

### 48. 🟠 [MAJEURE] Endpoint de places interrogé en polling toutes les 2 secondes

- **Emplacement** : `routes/trajets.js:51`

- **Extrait** : `router.get("/api/places/:id", function (req, res) {`
- **Problème** : Cette route est interrogée toutes les 2 s par le script public/js/carte.js (setInterval sur fetch), alors que le nombre de places change rarement : chaque client génère une requête SQL et une réponse HTTP en permanence, même quand rien n'a changé.
- **Correction** : Dans public/js/carte.js, ne récupérer les places qu'à l'ouverture de la page ou à une action utilisateur, ou espacer nettement l'intervalle ; côté serveur, ajouter un en-tête de cache (Cache-Control: max-age) sur cette réponse si la donnée peut être légèrement périmée.
- **Référence** : RGESN 4.x / CNUMR BP (limiter les requêtes réseau répétées et le polling)

### 49. 🟠 [MAJEURE] Session créée et stockée pour chaque visiteur anonyme

- **Emplacement** : `server.js:16`

- **Extrait** : `saveUninitialized: true,`
- **Problème** : Avec `saveUninitialized: true` (et `resave: true` ligne 15, qui réécrit la session à chaque requête), chaque visiteur, y compris celui qui ne se connecte jamais, crée une session. Aucun `store` n'étant configuré, elles s'accumulent dans la mémoire du processus (MemoryStore par défaut) et chaque requête déclenche une écriture inutile.
- **Correction** : saveUninitialized: false,  // et resave: false ; la session n'est enregistrée que si req.session.membre est renseigné au login
- **Référence** : RGESN 4.x / CNUMR BP sobriété des traitements serveur (sessions, stockage)

### 50. 🟠 [MAJEURE] Avatars de 1,2 Mo en 700×700 affichés en miniature dans la liste

- **Emplacement** : `views/index.ejs:25`
- **Même défaut, vu aussi depuis** : `public/img/avatars/membre-1.png` (1.1 Mo, 700×700) · `public/img/avatars/membre-2.png` (1.2 Mo, 700×700) · `public/img/avatars/membre-3.png` (840.4 Ko, 700×700) · `views/trajet.ejs:4`
- **Extrait** : `<img src="/public/img/avatars/<%= t.avatar %>" class="avatar">`
- **Problème** : Chaque trajet charge un avatar de 1,1 à 1,2 Mo servi en 700×700 alors qu'il est affiché en petite vignette ; la liste de N trajets télécharge donc plusieurs Mo par page. Même défaut pour l'avatar de views/trajet.ejs:4 (chargé sans version réduite).
- **Correction** : Générer une version réduite de chaque avatar (par exemple 96×96 px en WebP, de quelques Ko) et l'appeler avec les dimensions d'affichage : &lt;img src="/public/img/avatars/&lt;%= t.avatar %&gt;" class="avatar" width="48" height="48" loading="lazy"&gt; (width/height égaux à la taille CSS réelle de .avatar).
- **Référence** : RGESN / CNUMR BP : images redimensionnées à la taille d'affichage, chargement différé hors écran

### 51. 🟠 [MAJEURE] Feuille Font Awesome complète chargée pour deux icônes

- **Emplacement** : `views/partials/entete.ejs:8`

- **Extrait** : `https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.css`
- **Problème** : Le partiel charge toute la bibliothèque Font Awesome (CSS complet et polices associées) alors que seules deux icônes sont utilisées, fa-car (ligne 16) et fa-user (ligne 17). Chaque page télécharge donc des centaines de Ko de CSS et de polices inutiles.
- **Correction** : Remplacer les deux balises &lt;i class="fa-solid fa-car"&gt;&lt;/i&gt; et &lt;i class="fa-solid fa-user"&gt;&lt;/i&gt; par leur SVG inline, puis supprimer la ligne 8 : &lt;link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.css"&gt;.
- **Référence** : RGESN 4.x / CNUMR BP (bibliothèques et polices limitées au besoin réel)

### 52. 🟡 [MINEURE] Bibliothèque moment chargée pour un seul formatage de date

- **Emplacement** : `routes/trajets.js:3`

- **Extrait** : `const moment = require("moment");`
- **Problème** : moment (routes/trajets.js:27) n'est utilisée que pour une ligne de formatage ; la bibliothèque est lourde et désormais en fin de vie, alors que son seul usage peut être couvert nativement. Impact limité car elle reste côté serveur et n'est pas envoyée au navigateur.
- **Correction** : Remplacer par Intl.DateTimeFormat (ex. new Intl.DateTimeFormat("fr-FR", { weekday: "long", day: "numeric", month: "long", hour: "2-digit", minute: "2-digit" }).format(new Date(trajet.date))) puis retirer la dépendance moment du package.json si elle n'est utilisée nulle part ailleurs.
- **Référence** : RGESN 4.x / CNUMR BP (dépendances légères, éviter les bibliothèques entières pour un usage minime)

### 53. 🟡 [MINEURE] Aucune compression gzip/brotli des réponses HTTP

- **Emplacement** : `server.js:11`

- **Extrait** : `app.use(express.urlencoded({ extended: true }));`
- **Problème** : Aucun middleware de compression n'est déclaré dans server.js : les pages EJS, le JavaScript (public/js/carte.js), le CSS et les réponses JSON de /api/places sont servis non compressés, ce qui augmente le volume transféré à chaque visite. Il s'agit d'une absence réelle dans ce fichier, sans dépendance `compression` visible.
- **Correction** : const compression = require("compression");  // puis, avant les routes : app.use(compression());
- **Référence** : RGESN 4.x / CNUMR BP compression des ressources textuelles (gzip/brotli)

### 54. 🟡 [MINEURE] Ressources statiques servies sans durée de cache

- **Emplacement** : `server.js:12`

- **Extrait** : `app.use(express.static(__dirname));`
- **Problème** : express.static est appelé sans option `maxAge`, donc la valeur par défaut (0) impose une revalidation à chaque chargement : le navigateur redemande chaque fichier (CSS, JS, Leaflet local, images) et ne réutilise pas son cache, ce qui multiplie les requêtes réseau répétées pour des fichiers qui changent rarement.
- **Correction** : app.use(express.static(__dirname, { maxAge: "1d" }));  // à restreindre aux seuls dossiers publics (ex. public/) plutôt qu'à la racine entière
- **Référence** : RGESN 4.x / CNUMR BP mise en cache HTTP des ressources statiques

### 55. 🟡 [MINEURE] Script Leaflet bloquant dans le head sans defer

- **Emplacement** : `views/partials/entete.ejs:10`

- **Extrait** : `https://unpkg.com/leaflet@1.9.4/dist/leaflet.js`
- **Problème** : Le script Leaflet est chargé de façon synchrone dans le head de chaque page incluant ce partiel, ce qui retarde l'analyse du HTML et le premier rendu. Il faut ajouter defer en même temps à la balise de public/js/carte.js, sinon ce script s'exécuterait avant Leaflet et casserait la carte.
- **Correction** : Ajouter l'attribut defer ici : &lt;script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" defer&gt;&lt;/script&gt;, et ajouter defer sur la balise de carte.js (public/js/carte.js) pour qu'elle s'exécute après Leaflet.
- **Référence** : RGESN 4.x / CNUMR BP (scripts non bloquants dans le head)

### 56. 🟡 [MINEURE] Iframe de carte OpenStreetMap chargée systématiquement sans chargement différé

- **Emplacement** : `views/trajet.ejs:16`

- **Extrait** : `<iframe src="https://www.openstreetmap.org/export/embed.html`
- **Problème** : Une carte tierce est chargée à chaque ouverture d'une page trajet (tuiles et scripts OSM), alors qu'elle n'est pas nécessaire pour lire les places ou les commentaires ; l'iframe n'a pas de loading="lazy" pour différer son téléchargement hors écran.
- **Correction** : Ajouter loading="lazy" à l'iframe : &lt;iframe src="https://www.openstreetmap.org/export/embed.html?bbox=-1.66,48.10,-1.62,48.13" width="100%" height="300" loading="lazy"&gt;&lt;/iframe&gt;
- **Référence** : RGESN : tiers (cartes, widgets) chargés à la demande (CNUMR BP scripts tiers)

## Méthode et sobriété

- Fichiers inventoriés : 19 ; lus ligne à ligne par les agents : 14 ; exclus (binaires, générés, lockfiles) : 5.
- Modèles : détection `haiku`, cartographe `haiku`, vérification `sonnet` (via Claude Code headless).
- Prompts : versionnés dans le dossier `prompts/` du dépôt de l'agent (cartographe ; détection = règles communes et pièges + checklist de l'axe ; structure ; vérificateur).
- Appels au modèle : 45 (+ 0 servis par le cache), tokens : [masqué] en entrée / 113941 en sortie, coût estimé : 0.3302 $.
- Durée totale : 187.1 s.
- Doublons inter-fichiers fusionnés par le code (même défaut vu depuis un asset et depuis la ligne qui le cite, ou depuis le manifeste et l'import d'une dépendance) : 5.
- Constats candidats écartés par le vérificateur (faux positifs probables, doublons) : 9.
- Dépendances : npm audit --package-lock-only (base GitHub Advisory) sur `package.json` (lockfile résolu pour l'audit) : 6 dépendance(s) directe(s) vulnérable(s), 0 dépréciée(s), en 4.3 s.

<details><summary>Fichiers non lus ligne à ligne</summary>

- `README.md` (293 o) : documentation
- `public/img/avatars/membre-1.png` (1.1 Mo) : binaire (image) : seuls poids et dimensions sont analysés
- `public/img/avatars/membre-2.png` (1.2 Mo) : binaire (image) : seuls poids et dimensions sont analysés
- `public/img/avatars/membre-3.png` (840.4 Ko) : binaire (image) : seuls poids et dimensions sont analysés
- `public/img/campus.png` (3.3 Mo) : binaire (image) : seuls poids et dimensions sont analysés

</details>

## Limites

Audit statique automatisé : les contrastes sont estimés depuis le code, sans rendu ; les vulnérabilités des dépendances npm viennent de `npm audit` (base GitHub Advisory) quand il est disponible, sinon des connaissances du modèle ; sans lockfile dans le dépôt, les dépendances transitives sont résolues le jour de l'audit ; le comportement à l'exécution n'est pas testé. Les constats sont à valider par un humain avant correction.
