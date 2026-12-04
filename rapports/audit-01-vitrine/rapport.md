# Rapport d'audit : `audit-01-vitrine`

Dépôt audité : https://github.com/RoxaneGall/audit-01-vitrine · commit `a56095f` · généré le 04/12/2026 11:46 (heure de Paris) par le workflow agentique de ce dépôt, sans retouche manuelle.

## L'application en bref

Site vitrine statique du Club Omnisport des Tilleuls (Montreuil) : cinq pages HTML (accueil, inscriptions, galerie, contact, espace bénévoles) sans étape de build, en HTML/CSS et JavaScript jQuery 3.4.1 et Bootstrap 3.3.7 chargés depuis cdnjs ; package.json ne sert qu'à lancer http-server en local. Le dépôt ne contient ni backend ni base de données : actualités, scores, inscriptions, formulaire de contact et exports CSV/ZIP passent par une API externe (api.club-tilleuls.example) dont aucune route n'est déclarée ici, et nginx.conf sert le dossier en HTTP seul sur le port 80 sans CI visible. Ce qui est exposé publiquement : tout le JavaScript, dont js/config.js avec des clés et le mot de passe bénévoles en clair, et des liens vers les fichiers d'adhérents et certificats médicaux. Le README dit « projet pédagogique : ne pas déployer », alors que nginx.conf est prêt pour la production.

## Synthèse

| Axe | 🔴 Critique | 🟠 Majeure | 🟡 Mineure | Total |
|---|---|---|---|---|
| Accessibilité | 1 | 30 | 6 | **37** |
| Sécurité | 10 | 20 | 5 | **35** |
| Green IT | 5 | 8 | 10 | **23** |
| **Total** | 16 | 58 | 21 | **95** |

## Index des constats

| # | Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|---|
| 1 | Accessibilité | 🔴 critique | `index.html:19` | Bouton d'ouverture du menu non accessible au clavier |
| 2 | Accessibilité | 🟠 majeure | `contact.html:32` | Iframe de la carte sans attribut title |
| 3 | Accessibilité | 🟠 majeure | `css/style.css:15` | Indicateur de focus supprimé sur tous les éléments |
| 4 | Accessibilité | 🟠 majeure | `css/style.css:93` | Texte blanc posé sur la vidéo sans fond de repli |
| 5 | Accessibilité | 🟠 majeure | `css/style.css:101` | Texte blanc sur fond orange : contraste d'environ 2,1:1 |
| 6 | Accessibilité | 🟠 majeure | `css/style.css:143` | Scores affichés en gris clair sur fond blanc |
| 7 | Accessibilité | 🟠 majeure | `css/style.css:181` | Placeholders des champs en gris très clair |
| 8 | Accessibilité | 🟠 majeure | `css/style.css:189` | Erreur de champ signalée uniquement par une bordure rouge |
| 9 | Accessibilité | 🟠 majeure | `css/style.css:239` | Mentions légales en gris foncé sur pied de page sombre |
| 10 | Accessibilité | 🟠 majeure | `css/style.css:243` | Liens des mentions légales peu contrastés sur pied de page sombre |
| 11 | Accessibilité | 🟠 majeure | `galerie.html:28` | Photo de la galerie sans attribut alt |
| 12 | Accessibilité | 🟠 majeure | `galerie.html:29` | Deuxième photo de la galerie sans attribut alt |
| 13 | Accessibilité | 🟠 majeure | `galerie.html:30` | Troisième photo de la galerie sans attribut alt |
| 14 | Accessibilité | 🟠 majeure | `galerie.html:31` | Quatrième photo de la galerie sans attribut alt |
| 15 | Accessibilité | 🟠 majeure | `index.html:2` | Page sans déclaration de langue |
| 16 | Accessibilité | 🟠 majeure | `index.html:5` | Zoom de la page bloqué |
| 17 | Accessibilité | 🟠 majeure | `index.html:18` | Logo sans alt dans un lien vers l'accueil |
| 18 | Accessibilité | 🟠 majeure | `index.html:31` | Vidéo en lecture automatique et en boucle sans contrôle de pause |
| 19 | Accessibilité | 🟠 majeure | `index.html:50` | Flèche précédente du carrousel inaccessible au clavier |
| 20 | Accessibilité | 🟠 majeure | `index.html:52` | Flèche suivante du carrousel inaccessible au clavier |
| 21 | Accessibilité | 🟠 majeure | `index.html:60` | En-têtes de tableau simulés en cellules gras |
| 22 | Accessibilité | 🟠 majeure | `inscription.html:2` | Langue de la page déclarée en anglais sur un contenu français |
| 23 | Accessibilité | 🟠 majeure | `inscription.html:28` | Champs obligatoires signalés par la seule couleur |
| 24 | Accessibilité | 🟠 majeure | `inscription.html:33` | Champ Nom sans étiquette |
| 25 | Accessibilité | 🟠 majeure | `inscription.html:34` | Champ Prénom sans étiquette |
| 26 | Accessibilité | 🟠 majeure | `inscription.html:35` | Champ Date de naissance sans étiquette |
| 27 | Accessibilité | 🟠 majeure | `inscription.html:47` | Champ E-mail sans étiquette |
| 28 | Accessibilité | 🟠 majeure | `inscription.html:48` | Champ Téléphone sans étiquette |
| 29 | Accessibilité | 🟠 majeure | `inscription.html:49` | Champ Adresse postale sans étiquette |
| 30 | Accessibilité | 🟠 majeure | `js/inscription.js:19` | Erreur de champ obligatoire signalée uniquement par la couleur de bordure |
| 31 | Accessibilité | 🟠 majeure | `js/main.js:9` | Ouverture du menu sans mise à jour de aria-expanded |
| 32 | Accessibilité | 🟡 mineure | `galerie.html:11` | Absence de lien d'évitement vers le contenu principal |
| 33 | Accessibilité | 🟡 mineure | `index.html:40` | Deuxième titre de niveau 1 sur la page |
| 34 | Accessibilité | 🟡 mineure | `index.html:57` | Titre de niveau 3 directement sous le h1 |
| 35 | Accessibilité | 🟡 mineure | `index.html:74` | Titres des cartes de section : saut de niveau h3 vers h5 |
| 36 | Accessibilité | 🟡 mineure | `inscription.html:62` | Message de résultat du formulaire non annoncé |
| 37 | Accessibilité | 🟡 mineure | `js/main.js:53` | Titres des actualités en h4 directement sous le h1 de la page |
| 38 | Sécurité | 🔴 critique | `admin.html:19` | Contenu réservé aux bénévoles masqué seulement par l'attribut hidden |
| 39 | Sécurité | 🔴 critique | `admin.html:26` | Mot de passe bénévoles en clair livré au navigateur via config.js |
| 40 | Sécurité | 🔴 critique | `index.html:96` | Secrets et mot de passe bénévoles livrés à tous les visiteurs |
| 41 | Sécurité | 🔴 critique | `js/admin.js:6` | Authentification des bénévoles décidée dans le navigateur |
| 42 | Sécurité | 🔴 critique | `js/admin.js:14` | Accès au tableau de bord contrôlé par un drapeau localStorage |
| 43 | Sécurité | 🔴 critique | `js/config.js:5` | Clé d'API Brevo (secret) écrite en dur dans un script public |
| 44 | Sécurité | 🔴 critique | `js/config.js:9` | Mot de passe de l'espace bénévoles en clair dans le JavaScript public |
| 45 | Sécurité | 🔴 critique | `js/main.js:28` | XSS réfléchie via le paramètre ?q= inséré en innerHTML |
| 46 | Sécurité | 🔴 critique | `js/main.js:68` | XSS stockée : URL d'image des actualités concaténée dans du HTML |
| 47 | Sécurité | 🔴 critique | `js/main.js:69` | XSS stockée : titre d'actualité inséré brut dans le carrousel |
| 48 | Sécurité | 🟠 majeure | `contact.html:33` | Clé d'API Google Maps écrite en dur dans l'iframe |
| 49 | Sécurité | 🟠 majeure | `contact.html:37` | Formulaire de contact envoyé en HTTP non chiffré |
| 50 | Sécurité | 🟠 majeure | `index.html:11` | jQuery 3.4.1 affecté par des XSS connues |
| 51 | Sécurité | 🟠 majeure | `index.html:11` | Script jQuery chargé depuis le CDN sans SRI |
| 52 | Sécurité | 🟠 majeure | `index.html:12` | Script Bootstrap chargé depuis le CDN sans SRI |
| 53 | Sécurité | 🟠 majeure | `index.html:13` | Lodash 4.17.15 affecté par des CVE connues |
| 54 | Sécurité | 🟠 majeure | `index.html:13` | Script Lodash chargé depuis le CDN sans SRI |
| 55 | Sécurité | 🟠 majeure | `index.html:14` | Script Moment.js chargé depuis le CDN sans SRI |
| 56 | Sécurité | 🟠 majeure | `inscription.html:10` | jQuery 3.4.1 chargé sans SRI et dans une version vulnérable |
| 57 | Sécurité | 🟠 majeure | `js/config.js:3` | Adresse de l'API en HTTP non chiffré |
| 58 | Sécurité | 🟠 majeure | `js/config.js:4` | Clé d'API Google Maps écrite en dur et publique |
| 59 | Sécurité | 🟠 majeure | `js/inscription.js:23` | Données de santé et d'identité journalisées dans la console |
| 60 | Sécurité | 🟠 majeure | `js/inscription.js:25` | Certificat médical et données de santé envoyés en clair via HTTP |
| 61 | Sécurité | 🟠 majeure | `nginx.conf:2` | Site servi uniquement en HTTP, sans TLS ni HSTS |
| 62 | Sécurité | 🟠 majeure | `nginx.conf:9` | Listing des répertoires activé par nginx |
| 63 | Sécurité | 🟠 majeure | `nginx.conf:11` | Aucun en-tête de sécurité HTTP défini sur le site |
| 64 | Sécurité | 🟠 majeure | `package.json:9` | Bootstrap 3.3.7 déprécié et exposé à plusieurs XSS connues |
| 65 | Sécurité | 🟠 majeure | `package.json:10` | jQuery 3.4.1 déprécié et touché par des XSS connues |
| 66 | Sécurité | 🟠 majeure | `package.json:11` | lodash 4.17.15 touché par des avis haute gravité (injection de commande, pollution de prototype) |
| 67 | Sécurité | 🟠 majeure | `package.json:12` | moment 2.29.1 touché par une traversée de chemin et une ReDoS de gravité haute |
| 68 | Sécurité | 🟡 mineure | `index.html:9` | Feuille Bootstrap chargée depuis le CDN sans SRI |
| 69 | Sécurité | 🟡 mineure | `inscription.html:11` | moment.js chargé depuis un CDN sans attribut integrity |
| 70 | Sécurité | 🟡 mineure | `inscription.html:55` | Champ de certificat médical sans restriction de type de fichier |
| 71 | Sécurité | 🟡 mineure | `nginx.conf:8` | Version de nginx révélée dans les en-têtes |
| 72 | Sécurité | 🟡 mineure | `nginx.conf:12` | CORS ouvert à toutes les origines sur tout le site |
| 73 | Green IT | 🔴 critique | `galerie.html:28` · `img/galerie-1.png` | Vignette de galerie en PNG de 2 à 3 Mo |
| 74 | Green IT | 🔴 critique | `galerie.html:29` · `img/galerie-2.png` | Vignette de galerie en PNG de 2 à 3 Mo |
| 75 | Green IT | 🔴 critique | `galerie.html:30` · `img/galerie-3.png` | Vignette de galerie en PNG de 2 à 3 Mo |
| 76 | Green IT | 🔴 critique | `galerie.html:31` · `img/galerie-4.png` | Vignette de galerie en PNG de 2 à 3 Mo |
| 77 | Green IT | 🔴 critique | `index.html:31` | Vidéo 4K en lecture automatique chargée à chaque visite de l'accueil |
| 78 | Green IT | 🟠 majeure | `galerie.html:12` · `img/logo.png` · `index.html:18` | Logo de 858 Ko affiché à 56 px |
| 79 | Green IT | 🟠 majeure | `index.html:11` | Quatre scripts CDN bloquants chargés dans le head sans defer |
| 80 | Green IT | 🟠 majeure | `inscription.html:10` | jQuery non minifié chargé en bloquant dans le head |
| 81 | Green IT | 🟠 majeure | `inscription.html:11` | Moment.js avec toutes les locales chargé en bloquant dans le head |
| 82 | Green IT | 🟠 majeure | `js/config.js:7` | Scores interrogés toutes les 2 secondes, onglet masqué compris |
| 83 | Green IT | 🟠 majeure | `js/main.js:34` | Même liste d'actualités téléchargée une fois par catégorie |
| 84 | Green IT | 🟠 majeure | `js/main.js:105` | Interrogation des scores toutes les 2 secondes, même onglet masqué |
| 85 | Green IT | 🟠 majeure | `nginx.conf:20` | Compression gzip désactivée pour HTML, CSS et JavaScript |
| 86 | Green IT | 🟡 mineure | `contact.html:7` | Quatre familles de polices web chargées pour une page de contact |
| 87 | Green IT | 🟡 mineure | `contact.html:32` | Carte Google Maps chargée à chaque visite sans chargement différé |
| 88 | Green IT | 🟡 mineure | `galerie.html:7` | Quatre familles de polices web chargées pour une page de texte simple |
| 89 | Green IT | 🟡 mineure | `index.html:8` | Quatre familles de polices Google avec plage de graisses complète |
| 90 | Green IT | 🟡 mineure | `inscription.html:7` | Quatre familles de polices web chargées en une seule feuille |
| 91 | Green IT | 🟡 mineure | `inscription.html:8` | Feuille Bootstrap servie dans sa version non minifiée |
| 92 | Green IT | 🟡 mineure | `js/ancien-carrousel.js:3` | Script de carrousel mort chargé à chaque visite de l'accueil |
| 93 | Green IT | 🟡 mineure | `js/inscription.js:31` | Bibliothèque moment.js chargée pour une seule date à formater |
| 94 | Green IT | 🟡 mineure | `js/main.js:96` | Recalcul de la position de toutes les cartes à chaque événement de défilement |
| 95 | Green IT | 🟡 mineure | `package.json:11` | Dépendances runtime lodash et moment installées sans usage depuis node_modules |

## Accessibilité

### 1. 🔴 [CRITIQUE] Bouton d'ouverture du menu non accessible au clavier

- **Emplacement** : `index.html:19`

- **Extrait** : `<div class="burger" onclick="basculerMenu()">☰</div>`
- **Problème** : Le bouton qui ouvre la navigation est un div à onclick : il n'est pas focusable, n'a ni rôle ni nom accessible et n'annonce pas l'état ouvert/fermé (aria-expanded absent), donc le menu est inaccessible au clavier et aux lecteurs d'écran.
- **Correction** : &lt;button type="button" class="burger" aria-label="Menu" aria-controls="menu" aria-expanded="false" onclick="basculerMenu()"&gt;☰&lt;/button&gt; (et basculerMenu() dans js/main.js doit mettre à jour aria-expanded)
- **Référence** : RGAA 7.1 / WCAG 2.1.1

### 2. 🟠 [MAJEURE] Iframe de la carte sans attribut title

- **Emplacement** : `contact.html:32`

- **Extrait** : `<iframe class="carte"`
- **Problème** : L'iframe Google Maps n'a ni attribut title ni autre nom accessible : un lecteur d'écran annonce un cadre anonyme, et l'utilisateur ne sait pas ce qu'il contient avant d'y entrer.
- **Correction** : &lt;iframe class="carte" title="Plan d'accès au gymnase du Club Omnisport des Tilleuls, Montreuil"
- **Référence** : RGAA 4 2.1 / WCAG 4.1.2

### 3. 🟠 [MAJEURE] Indicateur de focus supprimé sur tous les éléments

- **Emplacement** : `css/style.css:15`

- **Extrait** : `outline: none;`
- **Problème** : La règle `*:focus { outline: none; }` retire le contour de focus natif sur toutes les pages sans le remplacer : un utilisateur au clavier ne voit plus quel lien, bouton ou champ est actif.
- **Correction** : *:focus-visible { outline: 3px solid #1f6f43; outline-offset: 2px; }  /* #1f6f43 sur fond blanc : 6,2:1 */
- **Référence** : RGAA 10.7 / WCAG 2.4.7 Focus visible

### 4. 🟠 [MAJEURE] Texte blanc posé sur la vidéo sans fond de repli

- **Emplacement** : `css/style.css:93`

- **Extrait** : `color: #fff;`
- **Problème** : Le texte `.hero-texte` est blanc et n'a aucune couleur de fond : son contraste dépend de l'image de la vidéo derrière, il peut devenir illisible sur les zones claires.
- **Correction** : Ajouter un fond de repli : `background: rgba(0, 0, 0, 0.6); padding: 0.5rem 1rem;` dans la règle `.hero-texte`.
- **Référence** : RGAA 3.2 / WCAG 1.4.3 Contraste minimum

### 5. 🟠 [MAJEURE] Texte blanc sur fond orange : contraste d'environ 2,1:1

- **Emplacement** : `css/style.css:101`

- **Extrait** : `color: #fff;`
- **Problème** : Le libellé de `.btn-secondaire` est blanc (#fff) sur `--orange` (#f5a623) : le rapport de contraste est d'environ 2,1:1, bien en dessous des 4,5:1 requis pour le texte courant.
- **Correction** : color: var(--texte);  /* #222 sur #f5a623 : environ 7,6:1 */
- **Référence** : RGAA 3.2 / WCAG 1.4.3 Contraste minimum

### 6. 🟠 [MAJEURE] Scores affichés en gris clair sur fond blanc

- **Emplacement** : `css/style.css:143`

- **Extrait** : `color: #aaa;`
- **Problème** : La couleur #aaa sur fond blanc donne un contraste d'environ 2,3:1 pour les scores, information essentielle de la page résultats, en dessous du seuil de 4,5:1.
- **Correction** : color: #6b6b6b;  /* environ 5,3:1 sur fond blanc */
- **Référence** : RGAA 3.2 / WCAG 1.4.3 Contraste minimum

### 7. 🟠 [MAJEURE] Placeholders des champs en gris très clair

- **Emplacement** : `css/style.css:181`

- **Extrait** : `color: #ccc;`
- **Problème** : Le placeholder #ccc sur fond blanc a un contraste d'environ 1,6:1 ; dans les formulaires d'inscription, il est le seul libellé visible de plusieurs champs (nom, prénom, e-mail, etc.), donc souvent illisible.
- **Correction** : input::placeholder { color: #6b6b6b; }  /* environ 5,3:1 sur fond blanc */
- **Référence** : RGAA 3.2 / WCAG 1.4.3 Contraste minimum

### 8. 🟠 [MAJEURE] Erreur de champ signalée uniquement par une bordure rouge

- **Emplacement** : `css/style.css:189`

- **Extrait** : `border: 2px solid #d0021b;`
- **Problème** : La classe `.obligatoire` ne matérialise l'état de champ que par une bordure rouge, sans texte ni icône : les utilisateurs daltoniens ou sans perception de la couleur ne perçoivent pas le problème, et les erreurs de js/inscription.js:19 reposent sur ce seul signal.
- **Correction** : Garder la bordure et ajouter un message texte visible, associé au champ et annoncé (`aria-live` ou `role="alert"`), par exemple « Champ obligatoire ».
- **Référence** : RGAA 3.1 / WCAG 1.4.1 Utilisation de la couleur

### 9. 🟠 [MAJEURE] Mentions légales en gris foncé sur pied de page sombre

- **Emplacement** : `css/style.css:239`

- **Extrait** : `color: #555;`
- **Problème** : La couleur #555 sur le fond #333 du pied de page donne un contraste d'environ 1,7:1 : les mentions légales à 0,75rem sont presque illisibles.
- **Correction** : color: #bbb;  /* environ 6,6:1 sur #333 */
- **Référence** : RGAA 3.2 / WCAG 1.4.3 Contraste minimum

### 10. 🟠 [MAJEURE] Liens des mentions légales peu contrastés sur pied de page sombre

- **Emplacement** : `css/style.css:243`

- **Extrait** : `color: #666;`
- **Problème** : Les liens `.mentions a` en #666 sur le fond #333 du pied de page ont un contraste d'environ 2,2:1, sous le seuil de 4,5:1 pour du texte courant.
- **Correction** : color: #ddd;  /* environ 9,3:1 sur #333 */
- **Référence** : RGAA 3.2 / WCAG 1.4.3 Contraste minimum

### 11. 🟠 [MAJEURE] Photo de la galerie sans attribut alt

- **Emplacement** : `galerie.html:28`

- **Extrait** : `<img src="img/galerie-1.png">`
- **Problème** : Les quatre photos de la galerie sont le contenu principal de la page « La saison en images » et n'ont aucun alt : un lecteur d'écran annonce le nom de fichier ou rien, et les utilisateurs non voyants n'accèdent à aucune information de la page.
- **Correction** : &lt;img src="img/galerie-1.png" alt="Temps fort de la saison passée, photo 1 sur 4"&gt;  (remplacer par la description réelle de la photo)
- **Référence** : RGAA 4 1.1 / WCAG 1.1.1 Contenu non textuel

### 12. 🟠 [MAJEURE] Deuxième photo de la galerie sans attribut alt

- **Emplacement** : `galerie.html:29`

- **Extrait** : `<img src="img/galerie-2.png">`
- **Problème** : Photo informative de la galerie sans alternative textuelle : son contenu est inaccessible aux lecteurs d'écran. Mêmes lignes 30 et 31 pour les autres photos.
- **Correction** : &lt;img src="img/galerie-2.png" alt="Temps fort de la saison passée, photo 2 sur 4"&gt;  (remplacer par la description réelle de la photo)
- **Référence** : RGAA 4 1.1 / WCAG 1.1.1 Contenu non textuel

### 13. 🟠 [MAJEURE] Troisième photo de la galerie sans attribut alt

- **Emplacement** : `galerie.html:30`

- **Extrait** : `<img src="img/galerie-3.png">`
- **Problème** : Photo informative de la galerie sans alternative textuelle : son contenu est inaccessible aux lecteurs d'écran. Mêmes lignes 28, 29 et 31 pour les autres photos.
- **Correction** : &lt;img src="img/galerie-3.png" alt="Temps fort de la saison passée, photo 3 sur 4"&gt;  (remplacer par la description réelle de la photo)
- **Référence** : RGAA 4 1.1 / WCAG 1.1.1 Contenu non textuel

### 14. 🟠 [MAJEURE] Quatrième photo de la galerie sans attribut alt

- **Emplacement** : `galerie.html:31`

- **Extrait** : `<img src="img/galerie-4.png">`
- **Problème** : Photo informative de la galerie sans alternative textuelle : son contenu est inaccessible aux lecteurs d'écran. Mêmes lignes 28 à 30 pour les autres photos.
- **Correction** : &lt;img src="img/galerie-4.png" alt="Temps fort de la saison passée, photo 4 sur 4"&gt;  (remplacer par la description réelle de la photo)
- **Référence** : RGAA 4 1.1 / WCAG 1.1.1 Contenu non textuel

### 15. 🟠 [MAJEURE] Page sans déclaration de langue

- **Emplacement** : `index.html:2`

- **Extrait** : `<html>`
- **Problème** : L'élément racine n'a pas d'attribut lang : les lecteurs d'écran ne peuvent pas choisir la bonne prononciation du contenu français.
- **Correction** : &lt;html lang="fr"&gt;
- **Référence** : RGAA 8.3 / WCAG 3.1.1

### 16. 🟠 [MAJEURE] Zoom de la page bloqué

- **Emplacement** : `index.html:5`

- **Extrait** : `maximum-scale=1, user-scalable=no`
- **Problème** : La balise viewport interdit le zoom (user-scalable=no, maximum-scale=1) : les malvoyants ne peuvent pas agrandir le texte du site d'accueil.
- **Correction** : &lt;meta name="viewport" content="width=device-width, initial-scale=1"&gt;
- **Référence** : RGAA 10.4 / WCAG 1.4.4

### 17. 🟠 [MAJEURE] Logo sans alt dans un lien vers l'accueil

- **Emplacement** : `index.html:18`

- **Extrait** : `<img src="img/logo.png" class="logo">`
- **Problème** : Le seul contenu du lien vers l'accueil est une image sans alt : le lien n'a aucun nom accessible et son intitulé est vide pour les lecteurs d'écran.
- **Correction** : &lt;img src="img/logo.png" class="logo" alt="Club Omnisport des Tilleuls, retour à l'accueil"&gt;
- **Référence** : RGAA 1.1 / WCAG 1.1.1

### 18. 🟠 [MAJEURE] Vidéo en lecture automatique et en boucle sans contrôle de pause

- **Emplacement** : `index.html:31`

- **Extrait** : `autoplay loop muted playsinline`
- **Problème** : La vidéo démarre seule, tourne en boucle et n'offre aucun moyen de l'arrêter : une personne sensible au mouvement ou lisant le texte du bandeau ne peut pas figer ce contenu.
- **Correction** : &lt;video src="..." autoplay loop muted playsinline controls aria-label="Présentation de la saison"&gt;&lt;/video&gt;
- **Référence** : RGAA 13.8 / WCAG 2.2.2

### 19. 🟠 [MAJEURE] Flèche précédente du carrousel inaccessible au clavier

- **Emplacement** : `index.html:50`

- **Extrait** : `<div class="fleche gauche" onclick="carrouselPrecedent()">‹</div>`
- **Problème** : La commande précédent est un div à onclick sans tabindex, sans rôle ni nom accessible : le carrousel d'actualités ne peut être parcouru qu'à la souris.
- **Correction** : &lt;button type="button" class="fleche gauche" aria-label="Actualité précédente" onclick="carrouselPrecedent()"&gt;‹&lt;/button&gt;
- **Référence** : RGAA 7.1 / WCAG 2.1.1

### 20. 🟠 [MAJEURE] Flèche suivante du carrousel inaccessible au clavier

- **Emplacement** : `index.html:52`

- **Extrait** : `<div class="fleche droite" onclick="carrouselSuivant()">›</div>`
- **Problème** : La commande suivant est un div à onclick sans tabindex, sans rôle ni nom accessible : impossible de passer à l'actualité suivante au clavier ou avec un lecteur d'écran.
- **Correction** : &lt;button type="button" class="fleche droite" aria-label="Actualité suivante" onclick="carrouselSuivant()"&gt;›&lt;/button&gt;
- **Référence** : RGAA 7.1 / WCAG 2.1.1

### 21. 🟠 [MAJEURE] En-têtes de tableau simulés en cellules gras

- **Emplacement** : `index.html:60`

- **Extrait** : `<td><b>Date</b></td>`
- **Problème** : Le tableau des matchs n'a aucun th ni scope ni caption : les en-têtes sont de simples td en gras, donc les lecteurs d'écran ne lient pas les cellules à leur colonne (idem lignes 61 à 63).
- **Correction** : &lt;thead&gt;&lt;tr&gt;&lt;th scope="col"&gt;Date&lt;/th&gt;&lt;th scope="col"&gt;Section&lt;/th&gt;&lt;th scope="col"&gt;Adversaire&lt;/th&gt;&lt;th scope="col"&gt;Lieu&lt;/th&gt;&lt;/tr&gt;&lt;/thead&gt; avec &lt;caption&gt;Prochains matchs&lt;/caption&gt; dans &lt;table class="matchs"&gt;
- **Référence** : WCAG 1.3.1 / RGAA 5

### 22. 🟠 [MAJEURE] Langue de la page déclarée en anglais sur un contenu français

- **Emplacement** : `inscription.html:2`

- **Extrait** : `<html lang="en">`
- **Problème** : Le lecteur d'écran applique la prononciation anglaise à tout le texte français de la page (titres, libellés, message de confirmation), ce qui rend la lecture incompréhensible pour les utilisateurs de synthèses vocales.
- **Correction** : &lt;html lang="fr"&gt;
- **Référence** : RGAA 8.3 / WCAG 3.1.1 Langue de la page

### 23. 🟠 [MAJEURE] Champs obligatoires signalés par la seule couleur

- **Emplacement** : `inscription.html:28`

- **Extrait** : `<p>Les champs en <span class="rouge">rouge</span> sont obligatoires.</p>`
- **Problème** : L'information « champ obligatoire » n'est donnée que par la couleur rouge, invisible pour les personnes daltoniennes ou aveugles, et les champs ne sont pas marqués comme requis dans le code (aucun attribut required ni aria-required).
- **Correction** : &lt;p&gt;Les champs suivis d'un astérisque (*) sont obligatoires.&lt;/p&gt; — et ajouter « (obligatoire) » ou « * » dans chaque &lt;label&gt; associé, avec required sur l'input.
- **Référence** : RGAA 3.1 / WCAG 1.4.1 Utilisation de la couleur

### 24. 🟠 [MAJEURE] Champ Nom sans étiquette

- **Emplacement** : `inscription.html:33`

- **Extrait** : `<input type="text" name="nom" placeholder="Nom"`
- **Problème** : Le champ n'a qu'un placeholder, qui disparaît à la saisie et n'est pas un nom accessible ; le lecteur d'écran annonce un champ sans nom et l'utilisateur ne sait pas quoi saisir.
- **Correction** : &lt;label for="nom"&gt;Nom&lt;/label&gt; puis &lt;input type="text" id="nom" name="nom" class="obligatoire"&gt;
- **Référence** : RGAA 11.1 / WCAG 3.3.2 Étiquettes ou instructions et 1.3.1

### 25. 🟠 [MAJEURE] Champ Prénom sans étiquette

- **Emplacement** : `inscription.html:34`

- **Extrait** : `<input type="text" name="prenom" placeholder="Prénom"`
- **Problème** : Le champ n'a qu'un placeholder : sans étiquette associée, il n'a pas de nom accessible et disparaît dès la saisie.
- **Correction** : &lt;label for="prenom"&gt;Prénom&lt;/label&gt; puis &lt;input type="text" id="prenom" name="prenom" class="obligatoire"&gt;
- **Référence** : RGAA 11.1 / WCAG 3.3.2 Étiquettes ou instructions et 1.3.1

### 26. 🟠 [MAJEURE] Champ Date de naissance sans étiquette

- **Emplacement** : `inscription.html:35`

- **Extrait** : `<input type="text" name="naissance" placeholder="Date de naissance`
- **Problème** : Le format attendu (JJ/MM/AAAA) n'est porté que par le placeholder ; sans label, le champ n'a pas de nom accessible et le format disparaît à la saisie.
- **Correction** : &lt;label for="naissance"&gt;Date de naissance (JJ/MM/AAAA)&lt;/label&gt; puis &lt;input type="text" id="naissance" name="naissance" class="obligatoire"&gt;
- **Référence** : RGAA 11.1 / WCAG 3.3.2 Étiquettes ou instructions et 1.3.1

### 27. 🟠 [MAJEURE] Champ E-mail sans étiquette

- **Emplacement** : `inscription.html:47`

- **Extrait** : `<input type="email" name="email" placeholder="E-mail"`
- **Problème** : Le champ n'a qu'un placeholder, sans étiquette associée : pas de nom accessible pour le lecteur d'écran, et l'intitulé disparaît à la saisie.
- **Correction** : &lt;label for="email"&gt;E-mail&lt;/label&gt; puis &lt;input type="email" id="email" name="email" class="obligatoire"&gt;
- **Référence** : RGAA 11.1 / WCAG 3.3.2 Étiquettes ou instructions et 1.3.1

### 28. 🟠 [MAJEURE] Champ Téléphone sans étiquette

- **Emplacement** : `inscription.html:48`

- **Extrait** : `<input type="tel" name="telephone" placeholder="Téléphone">`
- **Problème** : Le champ n'a qu'un placeholder, sans étiquette associée : il n'a pas de nom accessible et son intitulé disparaît à la saisie.
- **Correction** : &lt;label for="telephone"&gt;Téléphone&lt;/label&gt; puis &lt;input type="tel" id="telephone" name="telephone"&gt;
- **Référence** : RGAA 11.1 / WCAG 3.3.2 Étiquettes ou instructions et 1.3.1

### 29. 🟠 [MAJEURE] Champ Adresse postale sans étiquette

- **Emplacement** : `inscription.html:49`

- **Extrait** : `<input type="text" name="adresse" placeholder="Adresse postale">`
- **Problème** : Le champ n'a qu'un placeholder, sans étiquette associée : il n'a pas de nom accessible et son intitulé disparaît à la saisie.
- **Correction** : &lt;label for="adresse"&gt;Adresse postale&lt;/label&gt; puis &lt;input type="text" id="adresse" name="adresse"&gt;
- **Référence** : RGAA 11.1 / WCAG 3.3.2 Étiquettes ou instructions et 1.3.1

### 30. 🟠 [MAJEURE] Erreur de champ obligatoire signalée uniquement par la couleur de bordure

- **Emplacement** : `js/inscription.js:19`

- **Extrait** : `$(".obligatoire").css("border-color", "#d0021b");`
- **Problème** : Quand un champ obligatoire est vide, le script change seulement la couleur de sa bordure et quitte sans message texte, sans aria-invalid ni aria-describedby, et sans déplacer le focus. Les utilisateurs de lecteur d'écran et les personnes daltoniennes ne savent donc ni que l'envoi a échoué ni quel champ corriger.
- **Correction** : Afficher un message texte annoncé, par exemple $("#message-formulaire").text("Veuillez renseigner les champs obligatoires : " + champsVides.join(", ")); puis poser aria-invalid="true" sur chaque champ vide et déplacer le focus sur le premier : $(champsVides[0]).attr("aria-invalid", "true").trigger("focus");
- **Référence** : RGAA 11.10 / WCAG 1.4.1 Utilisation de la couleur et WCAG 3.3.1 Identification des erreurs

### 31. 🟠 [MAJEURE] Ouverture du menu sans mise à jour de aria-expanded

- **Emplacement** : `js/main.js:9`

- **Extrait** : `document.getElementById("menu").classList.toggle("ouvert");`
- **Problème** : basculerMenu() affiche ou masque la navigation en changeant seulement la classe « ouvert », sans mettre à jour aria-expanded sur le bouton du menu (index.html:19). Un lecteur d'écran n'annonce donc jamais si le menu est ouvert ou fermé.
- **Correction** : function basculerMenu() { var menu = document.getElementById("menu"); menu.classList.toggle("ouvert"); document.querySelector(".burger").setAttribute("aria-expanded", menu.classList.contains("ouvert")); }
- **Référence** : RGAA 7.1 / WCAG 4.1.2 Nom, rôle, valeur

### 32. 🟡 [MINEURE] Absence de lien d'évitement vers le contenu principal

- **Emplacement** : `galerie.html:11`

- **Extrait** : `<header class="entete">`
- **Problème** : L'en-tête précède directement &lt;main&gt; sans lien « Aller au contenu » : un utilisateur clavier ou lecteur d'écran doit parcourir les cinq liens de navigation à chaque page avant d'atteindre le contenu.
- **Correction** : &lt;a href="#contenu" class="evitement"&gt;Aller au contenu principal&lt;/a&gt; puis &lt;main id="contenu" class="container"&gt;
- **Référence** : RGAA 4 12.7 / WCAG 2.4.1 Contournement de blocs

### 33. 🟡 [MINEURE] Deuxième titre de niveau 1 sur la page

- **Emplacement** : `index.html:40`

- **Extrait** : `<h1>Actualités du club</h1>`
- **Problème** : La page comporte deux h1 (bandeau ligne 33 et ce titre) : la structure du document est ambiguë pour la navigation par titres.
- **Correction** : &lt;h2&gt;Actualités du club&lt;/h2&gt; (fermer par &lt;/h2&gt;)
- **Référence** : RGAA 9.2 / WCAG 1.3.1

### 34. 🟡 [MINEURE] Titre de niveau 3 directement sous le h1

- **Emplacement** : `index.html:57`

- **Extrait** : `<h3>Prochains matchs</h3>`
- **Problème** : Le titre « Prochains matchs » est un h3 placé après le h1 sans aucun h2 : la hiérarchie saute un niveau et le même défaut touche « Nos sections » (ligne 71).
- **Correction** : &lt;h2&gt;Prochains matchs&lt;/h2&gt; (et de même pour « Nos sections », ligne 71)
- **Référence** : RGAA 9.2 / WCAG 1.3.1

### 35. 🟡 [MINEURE] Titres des cartes de section : saut de niveau h3 vers h5

- **Emplacement** : `index.html:74`

- **Extrait** : `<h5>Basket</h5>`
- **Problème** : Les titres des cartes sections sont des h5 placés après le h3 « Nos sections » : le niveau h4 est sauté et la structure devient incohérente (idem lignes 79 et 84).
- **Correction** : &lt;h3&gt;Basket&lt;/h3&gt; (idem « Handball » et « Volley-ball », lignes 79 et 84)
- **Référence** : RGAA 9.2 / WCAG 1.3.1

### 36. 🟡 [MINEURE] Message de résultat du formulaire non annoncé

- **Emplacement** : `inscription.html:62`

- **Extrait** : `<p id="message-formulaire"></p>`
- **Problème** : La zone destinée au message de retour de l'envoi n'a ni role="status" ni aria-live : le lecteur d'écran ne signale ni la confirmation ni l'erreur après la soumission.
- **Correction** : &lt;p id="message-formulaire" role="status"&gt;&lt;/p&gt;
- **Référence** : WCAG 4.1.3 Messages de statut / RGAA 7.5

### 37. 🟡 [MINEURE] Titres des actualités en h4 directement sous le h1 de la page

- **Emplacement** : `js/main.js:53`

- **Extrait** : `document.createElement("h4");`
- **Problème** : Les actualités générées sont des h4 insérés dans #actualites, placé directement sous le h1 « Actualités du club » (index.html:40) sans h2 ni h3 intermédiaires : la hiérarchie saute de h1 à h4, ce qui désoriente la navigation par titres.
- **Correction** : var titre = document.createElement("h2");
- **Référence** : RGAA 9.2 / WCAG 1.3.1 Information et relations


## Sécurité

### 38. 🔴 [CRITIQUE] Contenu réservé aux bénévoles masqué seulement par l'attribut hidden

- **Emplacement** : `admin.html:19`

- **Extrait** : `<section id="tableau-bord" hidden>`
- **Problème** : La section contenant les liens vers les fichiers d'adhérents et les certificats médicaux est livrée dans le HTML à tout visiteur ; l'attribut hidden ne fait que la cacher à l'écran, et son affichage dépend d'un drapeau localStorage « benevole » écrit par js/admin.js:7 et relu à js/admin.js:14-16, donc modifiable par n'importe quel utilisateur.
- **Correction** : Ne pas écrire ces liens dans le HTML statique : les faire générer par l'API après vérification de la session côté serveur (par exemple `fetch(API + '/export/inscriptions.csv', { headers: { Authorization: 'Bearer ' + token } })`) et remplacer le contrôle localStorage par ce contrôle serveur.
- **Référence** : OWASP A01:2021 Broken Access Control ; OWASP A07:2021 Identification and Authentication Failures

### 39. 🔴 [CRITIQUE] Mot de passe bénévoles en clair livré au navigateur via config.js

- **Emplacement** : `admin.html:26`

- **Extrait** : `<script src="js/config.js"></script>`
- **Problème** : Cette inclusion charge js/config.js, qui contient motDePasseBenevoles en clair (js/config.js:9) ; n'importe qui peut lire ce mot de passe dans le source de la page et l'utiliser, car js/admin.js:6 compare la saisie à CONFIG.motDePasseBenevoles dans le navigateur.
- **Correction** : Retirer motDePasseBenevoles de js/config.js, supprimer cette ligne d'inclusion et déplacer la vérification du mot de passe côté serveur (API) qui renvoie un jeton de session, puis changer le mot de passe déjà exposé.
- **Référence** : OWASP A02:2021 Cryptographic Failures ; OWASP A07:2021 Identification and Authentication Failures

### 40. 🔴 [CRITIQUE] Secrets et mot de passe bénévoles livrés à tous les visiteurs

- **Emplacement** : `index.html:96`

- **Extrait** : `<script src="js/config.js"></script>`
- **Problème** : Cette ligne charge js/config.js sur chaque page : la clé Brevo (brevoApiKey, js/config.js:5) et le mot de passe bénévoles en clair (motDePasseBenevoles, js/config.js:9) sont donc lisibles par n'importe quel visiteur. Un mot de passe comparé dans le navigateur ne constitue pas une authentification.
- **Correction** : Retirer js/config.js du site public, révoquer la clé brevoApiKey et changer le mot de passe motDePasseBenevoles, puis déplacer la vérification d'accès côté serveur (API) ; ne conserver côté client que des identifiants publics.
- **Référence** : OWASP A07:2021 Identification and Authentication Failures / OWASP A05:2021 Security Misconfiguration

### 41. 🔴 [CRITIQUE] Authentification des bénévoles décidée dans le navigateur

- **Emplacement** : `js/admin.js:6`

- **Extrait** : `if (saisie === CONFIG.motDePasseBenevoles) {`
- **Problème** : Le mot de passe saisi est comparé en clair au secret CONFIG.motDePasseBenevoles défini dans js/config.js, lui-même servi publiquement avec le JavaScript. N'importe quel visiteur peut lire le mot de passe dans le code source et accéder à l'espace bénévoles, qui expose les liens d'export des inscriptions et des certificats médicaux.
- **Correction** : Supprimer le secret de js/config.js et déplacer la vérification côté serveur : remplacer la comparaison par un appel POST vers l'API (par exemple `fetch("https://api.club-tilleuls.example/connexion", { method: "POST", credentials: "include", body: new FormData(e.target) })`) qui vérifie le mot de passe, crée une session et renvoie un cookie `HttpOnly; Secure; SameSite=Strict`.
- **Référence** : OWASP A07:2021 Identification and Authentication Failures ; OWASP A02:2021 Cryptographic Failures (secret exposé côté client)

### 42. 🔴 [CRITIQUE] Accès au tableau de bord contrôlé par un drapeau localStorage

- **Emplacement** : `js/admin.js:14`

- **Extrait** : `if (localStorage.getItem("benevole") === "oui") {`
- **Problème** : L'affichage du tableau de bord dépend uniquement de la valeur « oui » stockée dans localStorage (écrite en ligne 7), que n'importe quel utilisateur peut modifier dans les outils du navigateur. Le contrôle d'accès est donc contournable sans mot de passe, et les liens d'export restent protégés uniquement par un attribut `hidden`.
- **Correction** : Ne plus utiliser localStorage pour l'autorisation : supprimer les lignes 7 et 14-16 et n'afficher le tableau de bord qu'après une réponse positive du serveur (appel authentifié à l'API qui renvoie 401 sans session valide), en gérant le cas 401 par l'affichage du formulaire de connexion.
- **Référence** : OWASP A01:2021 Broken Access Control ; OWASP A07:2021 Identification and Authentication Failures

### 43. 🔴 [CRITIQUE] Clé d'API Brevo (secret) écrite en dur dans un script public

- **Emplacement** : `js/config.js:5`

- **Extrait** : `brevoApiKey: "xkey…[masqué]`
- **Problème** : La clé Brevo, au format de clé privée (préfixe xkeysib-), est livrée à tout visiteur dans le JavaScript public, et aucun fichier du dépôt ne la lit (CONFIG.brevoApiKey n'est référencée nulle part). Quiconque la lit peut envoyer des e-mails ou accéder au compte Brevo du club, et la fuite reste exploitable tant qu'elle n'est pas révoquée.
- **Correction** : Supprimer la ligne 5 de js/config.js, révoquer la clé dans le tableau de bord Brevo et en générer une nouvelle, stockée uniquement côté serveur (variable d'environnement) et jamais dans le code livré au navigateur.
- **Référence** : OWASP A02:2021 Cryptographic Failures / OWASP Secrets Management Cheat Sheet

### 44. 🔴 [CRITIQUE] Mot de passe de l'espace bénévoles en clair dans le JavaScript public

- **Emplacement** : `js/config.js:9`

- **Extrait** : `motDePasseBenevoles: "Till`
- **Problème** : Le mot de passe de l'espace bénévoles est écrit en clair dans js/config.js et chargé par le navigateur de chaque visiteur ; la comparaison avec la saisie se fait côté client (js/admin.js:6), donc n'importe qui lit le mot de passe dans les sources et accède au tableau de bord.
- **Correction** : Supprimer la ligne 9 de js/config.js et retirer toute comparaison de mot de passe du navigateur ; authentifier les bénévoles côté serveur (identifiants stockés sous forme de hachage argon2 ou bcrypt) et changer le mot de passe actuel, déjà compromis.
- **Référence** : OWASP A07:2021 Identification and Authentication Failures

### 45. 🔴 [CRITIQUE] XSS réfléchie via le paramètre ?q= inséré en innerHTML

- **Emplacement** : `js/main.js:28`

- **Extrait** : `trouvees.length + " résultat(s) pour <strong>" + q + "</strong>";`
- **Problème** : Le paramètre q, lu depuis l'URL (js/main.js:21), est concaténé brut dans une chaîne HTML puis affecté à innerHTML (js/main.js:27). Un lien piégé du type index.html?q=&lt;img src=x onerror=...&gt; exécute du script dans le navigateur de la victime.
- **Correction** : Construire le résultat sans HTML : var r = document.getElementById("resultat-recherche"); r.textContent = trouvees.length + " résultat(s) pour "; var s = document.createElement("strong"); s.textContent = q; r.appendChild(s);
- **Référence** : OWASP A03:2021 Injection (XSS, CWE-79)

### 46. 🔴 [CRITIQUE] XSS stockée : URL d'image des actualités concaténée dans du HTML

- **Emplacement** : `js/main.js:68`

- **Extrait** : `'<img src="' + a.image + '" alt="">' +`
- **Problème** : a.image provient de l'API des actualités (chargerActualites, js/main.js:34-37) et est concaténé sans échappement dans l'attribut src d'une chaîne passée à jQuery .html() (js/main.js:67). Une valeur contenant un guillemet ferme l'attribut et injecte un gestionnaire d'événement exécuté chez chaque visiteur de la page d'accueil, alors que afficherActualites (js/main.js:54-58) affiche les mêmes données avec textContent.
- **Correction** : Créer l'image par l'API DOM au lieu du HTML : var img = $("&lt;img&gt;").attr({ src: a.image, alt: "" }); puis $("#carrousel-contenu").empty().append(img, p);
- **Référence** : OWASP A03:2021 Injection (XSS stockée, CWE-79)

### 47. 🔴 [CRITIQUE] XSS stockée : titre d'actualité inséré brut dans le carrousel

- **Emplacement** : `js/main.js:69`

- **Extrait** : `"<p>" + a.titre + " — " + formaterDate(a.date) + "</p>"`
- **Problème** : a.titre, issu de l'API, est concaténé sans échappement dans la chaîne passée à .html() (js/main.js:67-70). Un titre contenant du balisage HTML est interprété et exécuté, alors que le même titre est affiché en textContent dans afficherActualites (js/main.js:54).
- **Correction** : Remplacer la chaîne HTML par un nœud texte : var p = $("&lt;p&gt;").text(a.titre + " — " + formaterDate(a.date)); puis .empty().append(img, p) sur #carrousel-contenu.
- **Référence** : OWASP A03:2021 Injection (XSS stockée, CWE-79)

### 48. 🟠 [MAJEURE] Clé d'API Google Maps écrite en dur dans l'iframe

- **Emplacement** : `contact.html:33`

- **Extrait** : `src="https://www.google.com/maps/embed/v1/place?key=`
- **Problème** : Une clé d'API Google (Maps Embed) est codée en dur dans l'URL de l'iframe, donc lisible par quiconque consulte le code source de la page. Sans restriction de référent, n'importe qui peut la réutiliser et consommer le quota ou la facturation du club.
- **Correction** : Restreindre la clé dans Google Cloud Console (restriction par référent HTTP au domaine du club et limitation à l'API Maps Embed), la régénérer si elle a déjà été publiée, puis la charger depuis une configuration hors dépôt plutôt que de la coller dans le HTML.
- **Référence** : OWASP A02:2021 Cryptographic Failures / OWASP Cheat Sheet Secrets Management

### 49. 🟠 [MAJEURE] Formulaire de contact envoyé en HTTP non chiffré

- **Emplacement** : `contact.html:37`

- **Extrait** : `<form id="form-contact" action="http://api.club-tilleuls.example/contact"`
- **Problème** : Le formulaire transmet en clair le nom, l'adresse e-mail et le message de la personne via une URL http://, interceptables sur le réseau (Wi-Fi public, réseau intermédiaire) ; ces données personnelles ne sont protégées ni en confidentialité ni en intégrité.
- **Correction** : &lt;form id="form-contact" action="https://api.club-tilleuls.example/contact" method="post"&gt;
- **Référence** : OWASP A02:2021 Cryptographic Failures / RGPD art. 32 (sécurité du traitement)

### 50. 🟠 [MAJEURE] jQuery 3.4.1 affecté par des XSS connues

- **Emplacement** : `index.html:11`

- **Extrait** : `src="https://cdnjs.cloudflare.com/ajax/libs/jquery/3.4.1/jquery.js"`
- **Problème** : jQuery 3.4.1 est antérieur à 3.5 et est touché par CVE-2020-11022 et CVE-2020-11023 (XSS via htmlPrefilter lors d'un appel à .html() avec du HTML non fiable) ; le site appelle .html() sur des données d'API (js/main.js:67).
- **Correction** : Remplacer par jQuery 3.5.0 ou supérieur : &lt;script src="https://cdnjs.cloudflare.com/ajax/libs/jquery/3.5.0/jquery.min.js" integrity="sha384-…" crossorigin="anonymous"&gt;&lt;/script&gt;, avec le hash SRI du fichier 3.5.0.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components (CVE-2020-11022, CVE-2020-11023)

### 51. 🟠 [MAJEURE] Script jQuery chargé depuis le CDN sans SRI

- **Emplacement** : `index.html:11`

- **Extrait** : `<script src="https://cdnjs.cloudflare.com/ajax/libs/jquery/3.4.1/jquery.js">`
- **Problème** : Le script jQuery est chargé depuis cdnjs sans attribut integrity : si le CDN ou le fichier est altéré, le code arbitraire s'exécute avec les droits du site, y compris sur l'espace bénévoles.
- **Correction** : Ajouter integrity="sha384-…" et crossorigin="anonymous" à la balise, avec le hash du fichier jquery 3.5.0 ou supérieur.
- **Référence** : OWASP A08:2021 Software and Data Integrity Failures (Subresource Integrity)

### 52. 🟠 [MAJEURE] Script Bootstrap chargé depuis le CDN sans SRI

- **Emplacement** : `index.html:12`

- **Extrait** : `<script src="https://cdnjs.cloudflare.com/ajax/libs/twitter-bootstrap/3.3.7/js/bootstrap.js">`
- **Problème** : Bootstrap JavaScript est chargé depuis cdnjs sans attribut integrity, donc toute altération du fichier distant serait exécutée sur chaque page du site.
- **Correction** : Ajouter integrity="sha384-…" et crossorigin="anonymous" à la balise du fichier bootstrap.js 3.3.7.
- **Référence** : OWASP A08:2021 Software and Data Integrity Failures (Subresource Integrity)

### 53. 🟠 [MAJEURE] Lodash 4.17.15 affecté par des CVE connues

- **Emplacement** : `index.html:13`

- **Extrait** : `/ajax/libs/lodash.js/4.17.15/lodash.js`
- **Problème** : Lodash 4.17.15 est antérieur à 4.17.21 et est touché par les CVE-2020-8203 (pollution de prototype via zipObjectDeep) et CVE-2021-23337 (injection de commande via template).
- **Correction** : Remplacer par lodash 4.17.21 : &lt;script src="https://cdnjs.cloudflare.com/ajax/libs/lodash.js/4.17.21/lodash.min.js" integrity="sha384-…" crossorigin="anonymous"&gt;&lt;/script&gt;.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components

### 54. 🟠 [MAJEURE] Script Lodash chargé depuis le CDN sans SRI

- **Emplacement** : `index.html:13`

- **Extrait** : `<script src="https://cdnjs.cloudflare.com/ajax/libs/lodash.js/4.17.15/lodash.js">`
- **Problème** : Le script lodash est chargé depuis cdnjs sans attribut integrity : une altération du fichier distant serait exécutée dans le contexte du site.
- **Correction** : Ajouter integrity="sha384-…" et crossorigin="anonymous" à la balise du fichier lodash 4.17.21.
- **Référence** : OWASP A08:2021 Software and Data Integrity Failures (Subresource Integrity)

### 55. 🟠 [MAJEURE] Script Moment.js chargé depuis le CDN sans SRI

- **Emplacement** : `index.html:14`

- **Extrait** : `<script src="https://cdnjs.cloudflare.com/ajax/libs/moment.js/2.29.1/moment-with-locales.js">`
- **Problème** : Moment.js est chargé depuis cdnjs sans attribut integrity, donc une altération du fichier distant serait exécutée sur chaque page.
- **Correction** : Ajouter integrity="sha384-…" et crossorigin="anonymous" à la balise du fichier moment-with-locales.js 2.29.1.
- **Référence** : OWASP A08:2021 Software and Data Integrity Failures (Subresource Integrity)

### 56. 🟠 [MAJEURE] jQuery 3.4.1 chargé sans SRI et dans une version vulnérable

- **Emplacement** : `inscription.html:10`

- **Extrait** : `src="https://cdnjs.cloudflare.com/ajax/libs/jquery/3.4.1/jquery.js"`
- **Problème** : La page charge jQuery 3.4.1 depuis cdnjs sans attribut integrity, alors que cette version est antérieure à 3.5 et concernée par la CVE-2020-11022 (XSS via des appels à html()/append() sur du contenu non fiable). Si le CDN était compromis ou si le script était remplacé, le code s'exécuterait sur la page d'inscription où sont saisies des données de santé.
- **Correction** : Passer à jQuery 3.5.0 ou supérieure et ajouter le hash SRI de cette version : &lt;script src="https://cdnjs.cloudflare.com/ajax/libs/jquery/3.5.0/jquery.min.js" integrity="sha384-&lt;hash SRI de la version retenue&gt;" crossorigin="anonymous"&gt;&lt;/script&gt;
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components / OWASP A08:2021 Software and Data Integrity Failures (SRI)

### 57. 🟠 [MAJEURE] Adresse de l'API en HTTP non chiffré

- **Emplacement** : `js/config.js:3`

- **Extrait** : `apiUrl: "http://api.club-tilleuls.example"`
- **Problème** : L'URL de l'API est en http://, donc les données envoyées par js/inscription.js:25-28 (certificat médical, allergies, traitements) et par le formulaire contact.html:37 circulent en clair sur le réseau et peuvent être lues ou modifiées par un intermédiaire.
- **Correction** : Remplacer la valeur de la ligne 3 par apiUrl: "https://api.club-tilleuls.example" et forcer le HTTPS côté serveur (redirection et HSTS), en s'assurant que l'API répond bien en TLS.
- **Référence** : OWASP A02:2021 Cryptographic Failures / RGPD art. 32 (sécurité du traitement)

### 58. 🟠 [MAJEURE] Clé d'API Google Maps écrite en dur et publique

- **Emplacement** : `js/config.js:4`

- **Extrait** : `googleMapsKey: "AIza…[masqué]`
- **Problème** : La clé Google Maps est déclarée en dur dans un fichier servi à tous les visiteurs, et la même clé est répétée dans l'URL de l'iframe de contact.html:33 ; sans restriction de référent visible dans le dépôt, n'importe quel site peut consommer le quota et la facturation du club.
- **Correction** : Restreindre la clé par référent HTTP (domaine du club uniquement) et limiter ses API dans la console Google Cloud, puis retirer la clé de js/config.js au profit d'un appel passant par le serveur.
- **Référence** : OWASP A05:2021 Security Misconfiguration / Google Maps Platform : sécurisation des clés API

### 59. 🟠 [MAJEURE] Données de santé et d'identité journalisées dans la console

- **Emplacement** : `js/inscription.js:23`

- **Extrait** : `console.log("Inscription :", Object.fromEntries(donnees));`
- **Problème** : Le script écrit dans la console du navigateur l'intégralité du formulaire, dont le nom, la date de naissance, l'e-mail, les allergies et les traitements de l'adhérent. Toute personne ayant accès aux outils de développement, ou une extension malveillante, peut lire ces données de santé, sans aucun besoin de les obtenir par le serveur.
- **Correction** : Supprimer la ligne : console.log("Inscription :", Object.fromEntries(donnees));
- **Référence** : OWASP A09:2021 Security Logging and Monitoring Failures / RGPD art. 9 (données de santé)

### 60. 🟠 [MAJEURE] Certificat médical et données de santé envoyés en clair via HTTP

- **Emplacement** : `js/inscription.js:25`

- **Extrait** : `fetch(CONFIG.apiUrl + "/inscriptions", {`
- **Problème** : Le FormData contenant le certificat médical et les allergies ou traitements est envoyé à CONFIG.apiUrl, dont la valeur est une URL http:// définie à js/config.js:3. Ces données de santé transitent sans chiffrement et peuvent être lues ou modifiées par un intermédiaire sur le réseau.
- **Correction** : Définir apiUrl en https:// dans js/config.js:3 (ex. apiUrl: "https://api.club-tilleuls.example") et imposer HTTPS côté serveur avec redirection et HSTS.
- **Référence** : OWASP A02:2021 Cryptographic Failures / RGPD art. 32

### 61. 🟠 [MAJEURE] Site servi uniquement en HTTP, sans TLS ni HSTS

- **Emplacement** : `nginx.conf:2`

- **Extrait** : `listen 80;`
- **Problème** : Toutes les pages et ressources transitent en clair, y compris l'espace bénévoles et les données d'inscription qui partent vers une API en http:// (js/config.js:3). Un intermédiaire réseau peut lire ou modifier ces échanges, et aucun en-tête HSTS ne protège les visites ultérieures.
- **Correction** : Ajouter un bloc listen 443 ssl; avec certificat, rediriger le port 80 vers https (return 301 https://$host$request_uri;) et ajouter add_header Strict-Transport-Security "max-age=31536000" always; dans le bloc 443.
- **Référence** : OWASP A02:2021 Cryptographic Failures / OWASP A05:2021 Security Misconfiguration

### 62. 🟠 [MAJEURE] Listing des répertoires activé par nginx

- **Emplacement** : `nginx.conf:9`

- **Extrait** : `autoindex on;`
- **Problème** : Sans fichier index dans un sous-dossier, nginx affiche la liste complète de ses fichiers (dont les répertoires d'assets et tout fichier déposé par erreur dans /var/www/club-tilleuls). Cette exposition d'arborescence facilite la découverte des ressources non liées.
- **Correction** : autoindex off;
- **Référence** : OWASP A05:2021 Security Misconfiguration

### 63. 🟠 [MAJEURE] Aucun en-tête de sécurité HTTP défini sur le site

- **Emplacement** : `nginx.conf:11`

- **Extrait** : `location / {`
- **Problème** : Ni Content-Security-Policy, ni X-Frame-Options, ni X-Content-Type-Options ne sont envoyés, alors que le site charge jQuery et Bootstrap depuis un CDN et expose un espace bénévoles. Le site peut être affiché dans un iframe (clickjacking) et un script injecté n'est soumis à aucune restriction d'origine.
- **Correction** : Dans location / : add_header X-Frame-Options "DENY" always; add_header X-Content-Type-Options "nosniff" always; add_header Content-Security-Policy "default-src 'self'; script-src 'self' https://cdnjs.cloudflare.com" always;
- **Référence** : OWASP A05:2021 Security Misconfiguration / OWASP Secure Headers Project

### 64. 🟠 [MAJEURE] Bootstrap 3.3.7 déprécié et exposé à plusieurs XSS connues

- **Emplacement** : `package.json:9`

- **Extrait** : `"bootstrap": "3.3.7",`
- **Problème** : La version figée 3.3.7 est touchée par sept avis GitHub Advisory (XSS, dont GHSA-3mgp-fx93-9xv5 et GHSA-vxmc-5x29-h64v jusqu'à 3.4.1 inclus) et son auteur indique qu'elle n'est plus supportée ; le même Bootstrap 3.3.7 est chargé depuis cdnjs par les pages, donc les attributs data-* vulnérables restent exploitables sur le site.
- **Correction** : Remplacer par une version supportée non visée par les avis listés, par exemple "bootstrap": "5.3.3" (ou la dernière 5.x), puis adapter les pages et le CDN ; vérifier avec npm audit.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components ; OWASP A03:2021 Injection (XSS)

### 65. 🟠 [MAJEURE] jQuery 3.4.1 déprécié et touché par des XSS connues

- **Emplacement** : `package.json:10`

- **Extrait** : `"jquery": "3.4.1",`
- **Problème** : jQuery 3.4.1 est visé par les avis GHSA-jpcq-cgw6-v4j6 et GHSA-gxr4-xjj5-5px2 (XSS potentielle, versions touchées &lt;3.5.0), et le paquet est marqué déprécié par son auteur ; la même version est chargée depuis cdnjs par les pages du site.
- **Correction** : "jquery": "3.5.0" au minimum (première version non visée par GHSA-jpcq-cgw6-v4j6), idéalement la dernière 3.x ; mettre à jour aussi l'URL cdnjs correspondante.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components ; OWASP A03:2021 Injection (XSS)

### 66. 🟠 [MAJEURE] lodash 4.17.15 touché par des avis haute gravité (injection de commande, pollution de prototype)

- **Emplacement** : `package.json:11`

- **Extrait** : `"lodash": "4.17.15",`
- **Problème** : La version figée 4.17.15 est visée par cinq avis, dont trois de gravité haute : injection de commande (GHSA-35jh-r3h4-6jhm, &lt;4.17.21), pollution de prototype (GHSA-p6mc-m468-83gw, &lt;4.17.19) et injection de code via _.template (GHSA-r5fr-rjxr-66jc, jusqu'à 4.17.23 inclus), ainsi que ReDoS et pollution de prototype sur _.unset/_.omit/_.pullAt.
- **Correction** : Mettre à jour vers une version au-delà de 4.17.23 (première version non visée par GHSA-r5fr-rjxr-66jc), par exemple "lodash": "4.17.21" ne suffit pas : utiliser "lodash": "^4.18.0" ou la dernière 4.x, puis relancer npm audit.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components ; OWASP A03:2021 Injection

### 67. 🟠 [MAJEURE] moment 2.29.1 touché par une traversée de chemin et une ReDoS de gravité haute

- **Emplacement** : `package.json:12`

- **Extrait** : `"moment": "2.29.1"`
- **Problème** : La version figée 2.29.1 est visée par GHSA-8hfj-j24r-96c4 (traversée de chemin dans moment.locale, corrigée à partir de 2.29.2) et GHSA-wc69-rhjr-hc9g (complexité d'expression régulière, jusqu'à 2.29.3 inclus), deux avis de gravité haute.
- **Correction** : "moment": "2.29.4" au minimum (première version non visée par les deux avis), ou mieux remplacer moment par Intl/date-fns si seul le formatage est utilisé.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components

### 68. 🟡 [MINEURE] Feuille Bootstrap chargée depuis le CDN sans SRI

- **Emplacement** : `index.html:9`

- **Extrait** : `<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/twitter-bootstrap/3.3.7/css/bootstrap.css">`
- **Problème** : La feuille de style Bootstrap est chargée depuis cdnjs sans attribut integrity ; une altération du fichier distant modifierait l'affichage et pourrait masquer ou exposer du contenu.
- **Correction** : Ajouter integrity="sha384-…" et crossorigin="anonymous" à la balise du fichier bootstrap.css 3.3.7.
- **Référence** : OWASP A08:2021 Software and Data Integrity Failures (Subresource Integrity)

### 69. 🟡 [MINEURE] moment.js chargé depuis un CDN sans attribut integrity

- **Emplacement** : `inscription.html:11`

- **Extrait** : `<script src="https://cdnjs.cloudflare.com/ajax/libs/moment.js/2.29.1/`
- **Problème** : Le script moment-with-locales.js est chargé depuis cdnjs sans SRI, donc son contenu n'est pas vérifié par le navigateur. Une altération du fichier sur le CDN s'exécuterait dans la page qui recueille les données d'adhérents.
- **Correction** : Ajouter integrity="sha384-&lt;hash SRI de moment-with-locales.js 2.29.1&gt;" et crossorigin="anonymous" à la balise script.
- **Référence** : OWASP A08:2021 Software and Data Integrity Failures / OWASP Cheat Sheet Subresource Integrity

### 70. 🟡 [MINEURE] Champ de certificat médical sans restriction de type de fichier

- **Emplacement** : `inscription.html:55`

- **Extrait** : `<input type="file" id="certificat" name="certificat">`
- **Problème** : Le libellé annonce un certificat au format PDF, mais l'input n'a aucun attribut accept et inscription.js ne vérifie que la présence d'un fichier, sans contrôle de type ni de taille. N'importe quel fichier peut donc être sélectionné et transmis avec les données de santé.
- **Correction** : Ajouter accept="application/pdf" sur l'input, et contrôler côté script le type et la taille du fichier (file.type === 'application/pdf' et file.size borné) avant envoi.
- **Référence** : OWASP A04:2021 Insecure Design / OWASP ASVS V12.1 Validation des fichiers téléversés

### 71. 🟡 [MINEURE] Version de nginx révélée dans les en-têtes

- **Emplacement** : `nginx.conf:8`

- **Extrait** : `server_tokens on;`
- **Problème** : La directive affiche la version de nginx dans l'en-tête Server de chaque réponse, ce qui aide un attaquant à cibler les failles connues de cette version.
- **Correction** : server_tokens off;
- **Référence** : OWASP A05:2021 Security Misconfiguration

### 72. 🟡 [MINEURE] CORS ouvert à toutes les origines sur tout le site

- **Emplacement** : `nginx.conf:12`

- **Extrait** : `add_header Access-Control-Allow-Origin *;`
- **Problème** : Le wildcard autorise n'importe quel site tiers à lire toutes les ressources de location / via le navigateur. L'impact reste limité car le contenu est public et sans identifiants, mais aucune origine n'a de raison légitime d'être autorisée.
- **Correction** : Supprimer la ligne add_header Access-Control-Allow-Origin *; ou limiter à l'origine du site : add_header Access-Control-Allow-Origin "https://www.club-tilleuls.example";
- **Référence** : OWASP A05:2021 Security Misconfiguration / CNUMR BP


## Green IT

### 73. 🔴 [CRITIQUE] Vignette de galerie en PNG de 2 à 3 Mo

- **Emplacement** : `galerie.html:28`
- **Même défaut, vu aussi depuis** : `img/galerie-1.png` (2.1 Mo, 1200×900)
- **Extrait** : `<img src="img/galerie-1.png">`
- **Problème** : Cette image est affichée en vignette mais pèse entre 2,1 et 2,8 Mo en PNG, comme les trois autres de la galerie (lignes 29 à 31). Avec nginx.conf:16 qui pose `Cache-Control "no-store"` sur /img/, elle est retéléchargée à chaque visite de la page.
- **Correction** : Exporter la photo en WebP à la taille d'affichage de la vignette, puis écrire : &lt;img src="img/galerie-1.webp" width="&lt;largeur affichée&gt;" height="&lt;hauteur affichée&gt;" loading="lazy"&gt;
- **Référence** : RGESN (CNUMR) : images dimensionnées à leur affichage et au format adapté (WebP/AVIF)

### 74. 🔴 [CRITIQUE] Vignette de galerie en PNG de 2 à 3 Mo

- **Emplacement** : `galerie.html:29`
- **Même défaut, vu aussi depuis** : `img/galerie-2.png` (2.8 Mo, 1200×900)
- **Extrait** : `<img src="img/galerie-2.png">`
- **Problème** : Image affichée en vignette, en PNG de 2,1 à 2,8 Mo, alors qu'un format compressé et redimensionné suffit. Elle est retéléchargée à chaque visite à cause de `no-store` (nginx.conf:16).
- **Correction** : Exporter la photo en WebP à la taille d'affichage, avec width, height et loading="lazy" : &lt;img src="img/galerie-2.webp" width="&lt;largeur affichée&gt;" height="&lt;hauteur affichée&gt;" loading="lazy"&gt;
- **Référence** : RGESN (CNUMR) : images dimensionnées à leur affichage et au format adapté (WebP/AVIF)

### 75. 🔴 [CRITIQUE] Vignette de galerie en PNG de 2 à 3 Mo

- **Emplacement** : `galerie.html:30`
- **Même défaut, vu aussi depuis** : `img/galerie-3.png` (2.8 Mo, 1200×900)
- **Extrait** : `<img src="img/galerie-3.png">`
- **Problème** : Image affichée en vignette, en PNG de 2,1 à 2,8 Mo, alors qu'un format compressé et redimensionné suffit. Elle est retéléchargée à chaque visite à cause de `no-store` (nginx.conf:16).
- **Correction** : Exporter la photo en WebP à la taille d'affichage, avec width, height et loading="lazy" : &lt;img src="img/galerie-3.webp" width="&lt;largeur affichée&gt;" height="&lt;hauteur affichée&gt;" loading="lazy"&gt;
- **Référence** : RGESN (CNUMR) : images dimensionnées à leur affichage et au format adapté (WebP/AVIF)

### 76. 🔴 [CRITIQUE] Vignette de galerie en PNG de 2 à 3 Mo

- **Emplacement** : `galerie.html:31`
- **Même défaut, vu aussi depuis** : `img/galerie-4.png` (2.4 Mo, 1200×900)
- **Extrait** : `<img src="img/galerie-4.png">`
- **Problème** : Image affichée en vignette, en PNG de 2,1 à 2,8 Mo, alors qu'un format compressé et redimensionné suffit. Elle est retéléchargée à chaque visite à cause de `no-store` (nginx.conf:16).
- **Correction** : Exporter la photo en WebP à la taille d'affichage, avec width, height et loading="lazy" : &lt;img src="img/galerie-4.webp" width="&lt;largeur affichée&gt;" height="&lt;hauteur affichée&gt;" loading="lazy"&gt;
- **Référence** : RGESN (CNUMR) : images dimensionnées à leur affichage et au format adapté (WebP/AVIF)

### 77. 🔴 [CRITIQUE] Vidéo 4K en lecture automatique chargée à chaque visite de l'accueil

- **Emplacement** : `index.html:31`

- **Extrait** : `<video src="https://media.club-tilleuls.example/video/presentation-saison-4k.mp4" autoplay`
- **Problème** : La vidéo de présentation en 4K démarre en autoplay dès l'arrivée sur la page d'accueil, sans preload ni poster : un média de plusieurs Mo est téléchargé à chaque visite, y compris sur mobile où il consomme le forfait data sans être vu en totalité.
- **Correction** : Proposer une version compressée (720p ou 1080p, bitrate réduit) et différer le chargement : &lt;video ... preload="none" poster="img/accueil-poster.webp"&gt; sans autoplay, ou lancer la vidéo seulement après interaction de l'utilisateur.
- **Référence** : RGESN / CNUMR BP : médias (vidéo et poids des ressources)

### 78. 🟠 [MAJEURE] Logo de 858 Ko affiché à 56 px

- **Emplacement** : `galerie.html:12`
- **Même défaut, vu aussi depuis** : `img/logo.png` (857.9 Ko, 800×800) · `index.html:18`
- **Extrait** : `<img src="img/logo.png" alt="Club Omnisport des Tilleuls, accueil"`
- **Problème** : Le fichier img/logo.png pèse 857,9 Ko pour 800×800 px, alors que css/style.css:45 l'affiche à 56 px : plus de 99 % des octets sont inutiles. Le logo est chargé à chaque visite de la page.
- **Correction** : Remplacer img/logo.png par une version WebP de 112 px (2× la taille affichée) et écrire : &lt;img src="img/logo.webp" alt="Club Omnisport des Tilleuls, accueil" class="logo" width="56" height="56"&gt;
- **Référence** : RGESN (CNUMR) : images dimensionnées à leur affichage et au format adapté (WebP/AVIF)

### 79. 🟠 [MAJEURE] Quatre scripts CDN bloquants chargés dans le head sans defer

- **Emplacement** : `index.html:11`

- **Extrait** : `<script src="https://cdnjs.cloudflare.com/ajax/libs/jquery/3.4.1/jquery.js"></script>`
- **Problème** : jQuery, Bootstrap, lodash et moment (lignes 11 à 14) sont des scripts synchrones dans le head : le rendu de la page attend le téléchargement et l'exécution des quatre fichiers, ce qui retarde l'affichage du contenu sur chaque page.
- **Correction** : Ajouter defer aux quatre balises, en conservant l'ordre : &lt;script defer src="https://cdnjs.cloudflare.com/ajax/libs/jquery/3.4.1/jquery.js"&gt;&lt;/script&gt; (idem pour bootstrap.js, lodash.js et moment-with-locales.js).
- **Référence** : RGESN / CNUMR BP : performance, scripts bloquants (chargement différé des scripts)

### 80. 🟠 [MAJEURE] jQuery non minifié chargé en bloquant dans le head

- **Emplacement** : `inscription.html:10`

- **Extrait** : `jquery/3.4.1/jquery.js`
- **Problème** : La version complète jquery.js est servie en production au lieu de jquery.min.js, et la balise sans defer ni async bloque l'analyse du HTML jusqu'au téléchargement complet. Le surcoût de transfert et de parsing s'ajoute à chaque affichage de la page d'inscription.
- **Correction** : &lt;script defer src="https://cdnjs.cloudflare.com/ajax/libs/jquery/3.4.1/jquery.min.js"&gt;&lt;/script&gt;
- **Référence** : RGESN 4.x / CNUMR BP « différer le chargement des scripts non critiques » et « minifier les fichiers JavaScript »

### 81. 🟠 [MAJEURE] Moment.js avec toutes les locales chargé en bloquant dans le head

- **Emplacement** : `inscription.html:11`

- **Extrait** : `moment.js/2.29.1/moment-with-locales.js`
- **Problème** : moment-with-locales.js embarque l'ensemble des locales, non minifié, et est chargé sans defer dans le head : il bloque le rendu de la page d'inscription. Le fichier est servi en entier alors que le formulaire ne contrôle qu'une date au format JJ/MM/AAAA (champ naissance, ligne 35).
- **Correction** : &lt;script defer src="https://cdnjs.cloudflare.com/ajax/libs/moment.js/2.29.1/moment.min.js"&gt;&lt;/script&gt;, ou supprimer la balise si js/inscription.js valide la date sans moment
- **Référence** : RGESN 4.x / CNUMR BP « différer le chargement des scripts non critiques » ; « ne charger que le nécessaire »

### 82. 🟠 [MAJEURE] Scores interrogés toutes les 2 secondes, onglet masqué compris

- **Emplacement** : `js/config.js:7`

- **Extrait** : `rafraichissementScores: 2000,`
- **Problème** : Cette valeur fixe à 2000 ms la fréquence du rafraîchissement des scores, consommée par setInterval(rafraichirScores, CONFIG.rafraichissementScores) dans js/main.js:105, sans arrêt quand l'onglet est masqué. Cela représente environ 1 800 requêtes API par heure et par onglet ouvert, pour une donnée qui ne change qu'à chaque action de match.
- **Correction** : rafraichissementScores: 30000, // et dans js/main.js:105, ne rappeler l'API que si document.visibilityState === "visible"
- **Référence** : RGESN / CNUMR BP : limiter les requêtes réseau répétées et les traitements inutiles en arrière-plan

### 83. 🟠 [MAJEURE] Même liste d'actualités téléchargée une fois par catégorie

- **Emplacement** : `js/main.js:34`

- **Extrait** : `return fetch(CONFIG.apiUrl + "/actualites")`
- **Problème** : La boucle lance une requête identique vers /actualites pour chaque entrée de CONFIG.categories (js/config.js:8), soit 5 téléchargements de la même ressource à chaque chargement de l'accueil, filtrés ensuite côté client. Le réseau et le serveur travaillent cinq fois pour une seule réponse.
- **Correction** : Faire une seule requête puis filtrer en mémoire : return fetch(CONFIG.apiUrl + "/actualites").then(function (r) { return r.json(); }).then(function (toutes) { actualites = toutes.filter(function (a) { return CONFIG.categories.indexOf(a.categorie) !== -1; }); afficherActualites(); afficherCarrousel(); afficherRecherche(); });
- **Référence** : RGESN / CNUMR BP : limiter les requêtes réseau inutiles et répétées

### 84. 🟠 [MAJEURE] Interrogation des scores toutes les 2 secondes, même onglet masqué

- **Emplacement** : `js/main.js:105`

- **Extrait** : `setInterval(rafraichirScores, CONFIG.rafraichissementScores);`
- **Problème** : L'intervalle est réglé sur CONFIG.rafraichissementScores (js/config.js:7, soit 2000 ms) : environ 1 800 requêtes par heure et par onglet ouvert, y compris quand l'onglet est masqué ou que aucun match n'est en cours. Chaque visiteur consomme du réseau, du serveur et de la batterie sans bénéfice.
- **Correction** : Ne pas interroger quand l'onglet est masqué et espacer l'intervalle : setInterval(function () { if (!document.hidden) rafraichirScores(); }, CONFIG.rafraichissementScores); puis augmenter la valeur de rafraichissementScores dans js/config.js:7.
- **Référence** : RGESN / CNUMR BP : limiter le polling et les requêtes périodiques

### 85. 🟠 [MAJEURE] Compression gzip désactivée pour HTML, CSS et JavaScript

- **Emplacement** : `nginx.conf:20`

- **Extrait** : `    gzip off;`
- **Problème** : Avec gzip off, les fichiers texte (HTML, CSS, JavaScript) sont servis non compressés, ce qui alourdit chaque chargement de page, y compris les bibliothèques jQuery et Bootstrap chargées par la page d'accueil.
- **Correction** : gzip on;
  gzip_types text/css application/javascript application/json image/svg+xml;
- **Référence** : RGESN 4.x / CNUMR BP (compression des ressources transférées)

### 86. 🟡 [MINEURE] Quatre familles de polices web chargées pour une page de contact

- **Emplacement** : `contact.html:7`

- **Extrait** : `href="https://fonts.googleapis.com/css2?family=Montserrat:wght@100..900`
- **Problème** : La feuille de style charge quatre familles (Montserrat sur toute la plage 100 à 900, Open Sans 300 à 800, Bebas Neue, Pacifico) depuis un serveur tiers, ce qui ajoute des requêtes et des fichiers de polices sur une page au contenu très simple.
- **Correction** : Ne garder que les familles réellement appliquées dans css/style.css et les seules graisses utilisées, par exemple : href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;700&amp;display=swap".
- **Référence** : RGESN 4.x / CNUMR BP (polices web : limiter familles et graisses)

### 87. 🟡 [MINEURE] Carte Google Maps chargée à chaque visite sans chargement différé

- **Emplacement** : `contact.html:32`

- **Extrait** : `<iframe class="carte"`
- **Problème** : L'iframe Google Maps est servie en contenu tiers et se charge dès l'ouverture de la page, sans attribut loading="lazy" ni déclenchement à la demande, alors que la carte n'est qu'un repère géographique secondaire. Chaque visiteur télécharge les ressources de Google même s'il ne consulte que le formulaire.
- **Correction** : Ajouter loading="lazy" sur l'iframe (&lt;iframe class="carte" loading="lazy" ...&gt;) ou remplacer la carte par un bouton « Afficher la carte » qui n'injecte l'iframe qu'au clic.
- **Référence** : RGESN 4.x / CNUMR BP (scripts et widgets tiers)

### 88. 🟡 [MINEURE] Quatre familles de polices web chargées pour une page de texte simple

- **Emplacement** : `galerie.html:7`

- **Extrait** : `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@100..900`
- **Problème** : La feuille Google Fonts charge quatre familles, dont Montserrat sur toute la plage 100 à 900 et Open Sans sur 300 à 800, pour une page qui ne contient qu'un titre et deux paragraphes. Chaque graisse supplémentaire ajoute une requête tierce et des octets bloquants au rendu.
- **Correction** : Ne garder que les familles et graisses réellement utilisées sur cette page, par exemple : &lt;link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;700&amp;display=swap"&gt;
- **Référence** : RGESN (CNUMR) : limiter le nombre de polices web et de graisses chargées

### 89. 🟡 [MINEURE] Quatre familles de polices Google avec plage de graisses complète

- **Emplacement** : `index.html:8`

- **Extrait** : `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@100..900`
- **Problème** : La feuille charge quatre familles (Montserrat sur toute la plage 100 à 900, Open Sans, Bebas Neue, Pacifico) pour une vitrine qui n'utilise que quelques titres, ce qui ajoute des requêtes tierces et des fichiers de polices à chaque chargement.
- **Correction** : Ne garder que les familles et graisses réellement utilisées dans style.css, par exemple : family=Montserrat:wght@400;700 et supprimer les familles inutilisées.
- **Référence** : RGESN / CNUMR BP : polices web (limiter le nombre de familles et de graisses)

### 90. 🟡 [MINEURE] Quatre familles de polices web chargées en une seule feuille

- **Emplacement** : `inscription.html:7`

- **Extrait** : `family=Montserrat:wght@100..900&family=Open+Sans:wght@300..800`
- **Problème** : La feuille Google Fonts demande quatre familles, dont deux en axe variable complet (Montserrat 100..900, Open Sans 300..800), et elle est bloquante dans le head. Le navigateur télécharge ces fichiers même si la page n'utilise qu'une partie des graisses.
- **Correction** : Ne garder que les familles et graisses réellement appliquées dans css/style.css, par exemple : &lt;link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;700&amp;display=swap"&gt;
- **Référence** : RGESN 4.x / CNUMR BP « limiter le nombre de polices et de graisses »

### 91. 🟡 [MINEURE] Feuille Bootstrap servie dans sa version non minifiée

- **Emplacement** : `inscription.html:8`

- **Extrait** : `twitter-bootstrap/3.3.7/css/bootstrap.css`
- **Problème** : Le fichier bootstrap.css (et non bootstrap.min.css) est servi en production : la feuille complète de Bootstrap 3.3.7 est transférée avec espaces, commentaires et retours à la ligne inutiles, alors qu'une variante minifiée existe sur le même CDN.
- **Correction** : &lt;link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/twitter-bootstrap/3.3.7/css/bootstrap.min.css"&gt;
- **Référence** : RGESN 4.x / CNUMR BP « minifier les fichiers CSS et JavaScript »

### 92. 🟡 [MINEURE] Script de carrousel mort chargé à chaque visite de l'accueil

- **Emplacement** : `js/ancien-carrousel.js:3`

- **Extrait** : `var CarrouselEquipes = (function () {`
- **Problème** : Le module CarrouselEquipes (demarrer/arreter) n'est appelé nulle part, mais index.html:97 charge ce fichier sur chaque visite de la page d'accueil. Le téléchargement et l'analyse de ce code sont inutiles pour l'utilisateur.
- **Correction** : Supprimer js/ancien-carrousel.js du dépôt et retirer la balise &lt;script src="js/ancien-carrousel.js"&gt; de index.html:97 ; si le carrousel doit revenir, le réintégrer avec son appel d'initialisation.
- **Référence** : RGESN 5.x / CNUMR BP code mort (éco-conception : supprimer le code inutilisé)

### 93. 🟡 [MINEURE] Bibliothèque moment.js chargée pour une seule date à formater

- **Emplacement** : `js/inscription.js:31`

- **Extrait** : `moment(donnees.get("naissance"), "DD/MM/YYYY")`
- **Problème** : moment.js n'est utilisé ici que pour lire une date JJ/MM/AAAA et la reformater une fois (ligne 34). Cette bibliothèque complète, chargée par la page pour ce seul usage, alourdit inutilement le téléchargement et l'analyse JavaScript à chaque visite de la page d'inscription.
- **Correction** : var [j, m, a] = donnees.get("naissance").split("/"); var dateNaissance = new Date(+a, +m - 1, +j).toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" });  puis remplacer naissance.format("D MMMM YYYY") par dateNaissance à la ligne 34, et retirer la balise &lt;script&gt; de moment sur la page si aucun autre script ne s'en sert.
- **Référence** : RGESN 4.x / CNUMR BP « Limiter le poids des bibliothèques JavaScript »

### 94. 🟡 [MINEURE] Recalcul de la position de toutes les cartes à chaque événement de défilement

- **Emplacement** : `js/main.js:96`

- **Extrait** : `window.addEventListener("scroll", function () {`
- **Problème** : Le gestionnaire scroll n'est pas limité en débit : à chaque événement, il relit querySelectorAll puis getBoundingClientRect puis écrit le style de chaque carte, ce qui force des recalculs de mise en page répétés pendant le défilement. Un requestAnimationFrame ou un throttle réduirait ce coût à un calcul par image.
- **Correction** : Limiter la fréquence avec requestAnimationFrame : var attente = false; window.addEventListener("scroll", function () { if (attente) return; attente = true; requestAnimationFrame(function () { attente = false; document.querySelectorAll(".section-carte").forEach(function (carte) { var rect = carte.getBoundingClientRect(); carte.style.opacity = rect.top &lt; window.innerHeight ? 1 : 0.3; }); }); });
- **Référence** : RGESN / CNUMR BP : éviter les traitements coûteux déclenchés à chaque événement

### 95. 🟡 [MINEURE] Dépendances runtime lodash et moment installées sans usage depuis node_modules

- **Emplacement** : `package.json:11`

- **Extrait** : `"lodash": "4.17.15",`
- **Problème** : lodash et moment sont déclarés en dépendances de production alors que les pages les chargent déjà depuis cdnjs (index.html:9-14) et que le site n'a aucune étape de build qui les consomme depuis node_modules : chaque npm install télécharge et installe ces bibliothèques entières pour rien. Moment est en outre une bibliothèque dépréciée et volumineuse.
- **Correction** : Retirer "lodash" et "moment" du bloc "dependencies" de package.json (ne garder que les dépendances réellement servies depuis node_modules, ou supprimer le bloc si aucune), et remplacer moment par les méthodes natives Intl.DateTimeFormat / Date si les pages n'utilisent que du formatage de dates.
- **Référence** : RGESN 4.x / CNUMR BP (limiter les bibliothèques tierces au strict besoin)

## Méthode et sobriété

- Fichiers inventoriés : 20 ; lus ligne à ligne par les agents : 14 ; exclus (binaires, générés, lockfiles) : 6.
- Modèles : détection `haiku`, cartographe `haiku`, vérification `sonnet` (via Claude Code headless).
- Prompts : versionnés dans le dossier `prompts/` du dépôt de l'agent (cartographe ; détection = règles communes et pièges + checklist de l'axe ; structure ; vérificateur).
- Appels au modèle : 51 (+ 0 servis par le cache), tokens : [masqué] en entrée / 153036 en sortie, coût estimé : 0.4719 $.
- Durée totale : 225.3 s.
- Doublons inter-fichiers fusionnés par le code (même défaut vu depuis un asset et depuis la ligne qui le cite, ou depuis le manifeste et l'import d'une dépendance) : 7.
- Constats candidats écartés par le vérificateur (faux positifs probables, doublons) : 7.
- Dépendances : npm audit --package-lock-only (base GitHub Advisory) sur `package.json` (lockfile résolu pour l'audit) : 4 dépendance(s) directe(s) vulnérable(s), 2 dépréciée(s), en 1.7 s.

<details><summary>Fichiers non lus ligne à ligne</summary>

- `README.md` (733 o) : documentation
- `img/galerie-1.png` (2.1 Mo) : binaire (image) : seuls poids et dimensions sont analysés
- `img/galerie-2.png` (2.8 Mo) : binaire (image) : seuls poids et dimensions sont analysés
- `img/galerie-3.png` (2.8 Mo) : binaire (image) : seuls poids et dimensions sont analysés
- `img/galerie-4.png` (2.4 Mo) : binaire (image) : seuls poids et dimensions sont analysés
- `img/logo.png` (857.9 Ko) : binaire (image) : seuls poids et dimensions sont analysés

</details>

## Limites

Audit statique automatisé : les contrastes sont estimés depuis le code, sans rendu ; les vulnérabilités des dépendances npm viennent de `npm audit` (base GitHub Advisory) quand il est disponible, sinon des connaissances du modèle ; sans lockfile dans le dépôt, les dépendances transitives sont résolues le jour de l'audit ; le comportement à l'exécution n'est pas testé. Les constats sont à valider par un humain avant correction.
