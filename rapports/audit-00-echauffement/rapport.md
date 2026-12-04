# Rapport d'audit : `audit-00-echauffement`

Dépôt audité : https://github.com/RoxaneGall/audit-00-echauffement · commit `21e195e` · généré le 04/12/2026 08:50 par le workflow agentique de ce dépôt, sans retouche manuelle.

## L'application en bref

Site vitrine statique de la boulangerie « Au Fournil des Lilas » (Paris 19e) : horaires, faux formulaire de commande, inscription à la gazette et plan d'accès. Il n'y a ni backend, ni base de données, ni CI : c'est du HTML, du CSS et du JavaScript vanilla, avec jQuery 3.7.1 chargé depuis un CDN, servi tel quel par `python -m http.server` (README:10). Les seuls points d'entrée publics sont index.html, script.js, style.css, horaires.json et les images. Le fichier script.js expose en clair une clé API Google Maps (ligne 1), et l'URL accepte un paramètre `prenom` injecté dans innerHTML (lignes 11-14). Le front lit horaires.json toutes les secondes (ligne 59).

## Synthèse

| Axe | 🔴 Critique | 🟠 Majeure | 🟡 Mineure | Total |
|---|---|---|---|---|
| Accessibilité | 1 | 6 | 2 | **9** |
| Sécurité | 1 | 2 | 0 | **3** |
| Green IT | 2 | 3 | 3 | **8** |
| **Total** | 4 | 11 | 5 | **20** |

## Index des constats

| # | Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|---|
| 1 | Accessibilité | 🔴 critique | `index.html:40` | Action Commander inaccessible au clavier et aux technologies d'assistance |
| 2 | Accessibilité | 🟠 majeure | `index.html:2` | Page sans déclaration de langue |
| 3 | Accessibilité | 🟠 majeure | `index.html:24` | Saut de niveau de titre (h1 vers h4) |
| 4 | Accessibilité | 🟠 majeure | `index.html:49` | Champ e-mail de la gazette sans étiquette |
| 5 | Accessibilité | 🟠 majeure | `style.css:28` | Slogan trop peu contrasté sur le fond clair |
| 6 | Accessibilité | 🟠 majeure | `style.css:64` | Indicateur de focus supprimé sur les champs et boutons |
| 7 | Accessibilité | 🟠 majeure | `style.css:78` | Mentions de pied de page quasi illisibles |
| 8 | Accessibilité | 🟡 mineure | `index.html:13` | Logo sans attribut alt |
| 9 | Accessibilité | 🟡 mineure | `index.html:33` | Statut d'ouverture mis à jour sans annonce |
| 10 | Sécurité | 🔴 critique | `script.js:13` | XSS DOM réfléchie via le paramètre d'URL « prenom » inséré en innerHTML |
| 11 | Sécurité | 🟠 majeure | `index.html:9` | jQuery chargé depuis un CDN sans attribut integrity (SRI) |
| 12 | Sécurité | 🟠 majeure | `script.js:1` | Clé API Google Maps committée en clair dans le code client |
| 13 | Green IT | 🔴 critique | `index.html:20` | Photo de devanture de 3,8 Mo chargée sur la page d'accueil |
| 14 | Green IT | 🔴 critique | `script.js:59` | Polling de horaires.json toutes les secondes |
| 15 | Green IT | 🟠 majeure | `img/devanture.png:1` | Photo de devanture de 3,8 Mo chargée sur la page d'accueil |
| 16 | Green IT | 🟠 majeure | `img/logo.png:1` | Logo PNG de 775 Ko pour une affichage en vignette |
| 17 | Green IT | 🟠 majeure | `index.html:13` | Logo de 775 Ko servi en 600×600 alors qu'il est affiché à 120 px |
| 18 | Green IT | 🟡 mineure | `index.html:7` | Trois familles de polices et axes de graisses complets chargés en bloquant le rendu |
| 19 | Green IT | 🟡 mineure | `index.html:9` | jQuery non minifié chargé de façon bloquante dans le head |
| 20 | Green IT | 🟡 mineure | `script.js:60` | Script Google Maps chargé systématiquement au démarrage |

## Accessibilité

### 1. 🔴 [CRITIQUE] Action Commander inaccessible au clavier et aux technologies d'assistance

- **Emplacement** : `index.html:40`
- **Extrait** : `<div class="bouton" onclick="ouvrirCommande()">Commander</div>`
- **Problème** : Le bouton « Commander » est un div avec onclick : il n'est ni focusable ni activable au clavier et n'expose aucun rôle de bouton. La seule manière d'ouvrir le panneau de commande (numéro de téléphone) est donc inaccessible à ces utilisateurs.
- **Correction** : <button type="button" class="bouton" onclick="ouvrirCommande()">Commander</button>
- **Référence** : RGAA 4 7.1 / WCAG 2.1.1 Clavier

### 2. 🟠 [MAJEURE] Page sans déclaration de langue

- **Emplacement** : `index.html:2`
- **Extrait** : `<html>`
- **Problème** : L'élément <html> n'a pas d'attribut lang, donc les lecteurs d'écran ne savent pas quelle langue utiliser pour la synthèse vocale et la prononciation du contenu français.
- **Correction** : <html lang="fr">
- **Référence** : RGAA 4 8.3 / WCAG 3.1.1 Langue de la page

### 3. 🟠 [MAJEURE] Saut de niveau de titre (h1 vers h4)

- **Emplacement** : `index.html:24`
- **Extrait** : `<h4>Bienvenue</h4>`
- **Problème** : Le titre « Bienvenue » passe directement du h1 au h4 sans h2 ni h3, ce qui casse la hiérarchie de la page. Les utilisateurs de lecteurs d'écran qui naviguent par titres perçoivent une structure erronée.
- **Correction** : <h2>Bienvenue</h2>
- **Référence** : RGAA 4 9.1 / WCAG 1.3.1 Information, structure et relations

### 4. 🟠 [MAJEURE] Champ e-mail de la gazette sans étiquette

- **Emplacement** : `index.html:49`
- **Extrait** : `<input type="email" name="email" placeholder="Votre e-mail">`
- **Problème** : Le champ e-mail n'a ni label, ni aria-label, ni aria-labelledby : seul le placeholder sert d'indication, il disparaît à la saisie et n'est pas une étiquette fiable pour les technologies d'assistance.
- **Correction** : <label for="email-gazette">Votre adresse e-mail</label>
<input type="email" id="email-gazette" name="email" placeholder="Votre e-mail" autocomplete="email" required>
- **Référence** : RGAA 4 11.1 / WCAG 3.3.2 Étiquettes ou instructions

### 5. 🟠 [MAJEURE] Slogan trop peu contrasté sur le fond clair

- **Emplacement** : `style.css:28`
- **Extrait** : `color: #c9bfb3;`
- **Problème** : Le slogan (texte courant en italique, hérité du fond #fffaf2 du body) a un contraste d'environ 1,7:1, très en dessous du seuil de 4,5:1. Il est difficilement lisible pour les malvoyants et en plein soleil.
- **Correction** : color: #6b5b4b;  /* contraste ≈ 6,3:1 sur #fffaf2 */
- **Référence** : RGAA 4 3.2 / WCAG 1.4.3 Contraste (minimum)

### 6. 🟠 [MAJEURE] Indicateur de focus supprimé sur les champs et boutons

- **Emplacement** : `style.css:64`
- **Extrait** : `outline: none;`
- **Problème** : La règle supprime le contour de focus de tous les input et button sans aucun style de remplacement dans la feuille : un utilisateur au clavier ne voit plus quel champ (dont l'e-mail de la gazette) ou quel bouton est actif.
- **Correction** : input:focus, button:focus { outline: 2px solid #8b4513; outline-offset: 2px; }
- **Référence** : RGAA 4 10.7 / WCAG 2.4.7 Focus visible

### 7. 🟠 [MAJEURE] Mentions de pied de page quasi illisibles

- **Emplacement** : `style.css:78`
- **Extrait** : `color: #d8d0c6;`
- **Problème** : Les mentions, en texte petit (0,8rem), ont un contraste d'environ 1,5:1 sur le fond #fffaf2 hérité : le texte est pratiquement invisible pour une grande partie des utilisateurs.
- **Correction** : color: #6b5b4b;  /* contraste ≈ 6,3:1 sur #fffaf2 */
- **Référence** : RGAA 4 3.2 / WCAG 1.4.3 Contraste (minimum)

### 8. 🟡 [MINEURE] Logo sans attribut alt

- **Emplacement** : `index.html:13`
- **Extrait** : `<img src="img/logo.png" class="logo">`
- **Problème** : L'image du logo n'a pas d'attribut alt, ce qui est un défaut. Le nom de la boutique est déjà donné par le h1 juste après, donc le logo est purement décoratif et doit avoir un alt vide.
- **Correction** : <img src="img/logo.png" class="logo" alt="">
- **Référence** : RGAA 4 1.1 / WCAG 1.1.1 Contenu non textuel

### 9. 🟡 [MINEURE] Statut d'ouverture mis à jour sans annonce

- **Emplacement** : `index.html:33`
- **Extrait** : `<p id="statut-ouverture">Chargement…</p>`
- **Problème** : Le paragraphe affichant l'état d'ouverture de la boulangerie est remplacé dynamiquement par le script, sans aria-live ni role status. Les lecteurs d'écran ne signalent pas ce changement d'état à l'utilisateur.
- **Correction** : <p id="statut-ouverture" role="status">Chargement…</p>
- **Référence** : RGAA 4 7.5 / WCAG 4.1.3 Messages de statut


## Sécurité

### 10. 🔴 [CRITIQUE] XSS DOM réfléchie via le paramètre d'URL « prenom » inséré en innerHTML

- **Emplacement** : `script.js:13`
- **Extrait** : `document.getElementById("message-accueil").innerHTML =`
- **Problème** : Le paramètre `prenom` de l'URL est concaténé puis écrit en innerHTML sans échappement. Un lien piégé du type index.html?prenom=<img src=x onerror=...> exécute du JavaScript arbitraire dans le contexte du site, pour qui clique sur le lien (vol de données, actions au nom de l'utilisateur, redirection).
- **Correction** : document.getElementById("message-accueil").textContent = "Bonjour " + prenom + ", ravi de vous revoir !";  // et, optionnellement, limiter la longueur : prenom.slice(0, 50)
- **Référence** : OWASP A03:2021 Injection (XSS) ; OWASP Cheat Sheet DOM based XSS Prevention

### 11. 🟠 [MAJEURE] jQuery chargé depuis un CDN sans attribut integrity (SRI)

- **Emplacement** : `index.html:9`
- **Extrait** : `<script src="https://code.jquery.com/jquery-3.7.1.js"></script>`
- **Problème** : Le script jQuery est exécuté avec les pleins droits sur la page mais sans empreinte d'intégrité : si le CDN est compromis ou la réponse altérée, du code arbitraire s'exécute sur le site et peut voler ou modifier les données saisies (formulaire de commande, e-mail de la gazette).
- **Correction** : <script src="https://code.jquery.com/jquery-3.7.1.min.js" integrity="sha384-<empreinte officielle publiée par jQuery pour ce fichier>" crossorigin="anonymous"></script>  (remplacer la valeur par l'empreinte officielle, à copier depuis la page de téléchargement jQuery)
- **Référence** : OWASP A08:2021 Software and Data Integrity Failures / OWASP Cheat Sheet HTML5 Security (SRI)

### 12. 🟠 [MAJEURE] Clé API Google Maps committée en clair dans le code client

- **Emplacement** : `script.js:1`
- **Extrait** : `const MAPS_API_KEY = "AIza`
- **Problème** : La clé API Google Maps est écrite en dur dans un fichier versionné et publié, donc lisible par tout visiteur (elle est de toute façon exposée dans l'URL du script chargé en ligne 41). Sans restriction côté console Google, n'importe qui peut la réutiliser et consommer le quota ou facturer le compte du restaurant.
- **Correction** : Dans la Google Cloud Console : restreindre la clé par référent HTTP (domaine du site uniquement), limiter l'API à « Maps JavaScript API », fixer un quota/budget d'alerte, puis régénérer la clé si elle a été exposée. Sortir la valeur du dépôt ne suffit pas, car une clé Maps JS est visible côté navigateur : la restriction est la vraie protection.
- **Référence** : OWASP A05:2021 Security Misconfiguration ; OWASP Cheat Sheet Secrets Management ; Google Maps Platform : restriction des clés d'API par référent HTTP


## Green IT

### 13. 🔴 [CRITIQUE] Photo de devanture de 3,8 Mo chargée sur la page d'accueil

- **Emplacement** : `index.html:20`
- **Extrait** : `<img src="img/devanture.png" alt="La devanture`
- **Problème** : Le fichier devanture.png pèse 3,8 Mo pour 1600×1100 px et est affiché en pleine largeur dans le hero, donc téléchargé à chaque visite de la page d'accueil. Le poids est très supérieur à ce qu'exige un affichage web et pénalise fortement le chargement et l'empreinte réseau.
- **Correction** : <img src="img/devanture-1200.webp" width="1200" height="825" alt="La devanture de la boulangerie, rue des Lilas">  (exporter en WebP ou AVIF, redimensionné à la largeur d'affichage réelle, ex. 1200 px max ; ajouter un srcset pour les petits écrans)
- **Référence** : RGESN / CNUMR BP sur le poids et le format des images (formats modernes, dimensions adaptées à l'affichage)

### 14. 🔴 [CRITIQUE] Polling de horaires.json toutes les secondes

- **Emplacement** : `script.js:59`
- **Extrait** : `setInterval(rafraichirStatut, 1000);`
- **Problème** : `rafraichirStatut` relance un `fetch("horaires.json")` chaque seconde (lignes 27-33) pour un statut qui ne change qu'à l'ouverture ou à la fermeture, soit environ 3 600 requêtes par heure et par onglet, y compris onglet masqué. Le même fetch est aussi lancé une fois au chargement (ligne 58), juste avant ce polling.
- **Correction** : Supprimer le polling et calculer le statut côté client à partir de HORAIRES et de l'heure courante, ou, à défaut, espacer fortement la relance : `setInterval(rafraichirStatut, 5 * 60 * 1000);` en ne relançant que si `document.visibilityState === "visible"`.
- **Référence** : RGESN / CNUMR BP : limiter les requêtes réseau inutiles et le polling à intervalle court

### 15. 🟠 [MAJEURE] Photo de devanture de 3,8 Mo chargée sur la page d'accueil

- **Emplacement** : `img/devanture.png:1`
- **Extrait** : `devanture.png`
- **Problème** : img/devanture.png pèse 3,8 Mo pour des dimensions de 1600×1100, et est utilisée par index.html:20. Elle est donc téléchargée à chaque visite de la page publique, ce qui alourdit fortement la page et pénalise les mobiles et les connexions lentes.
- **Correction** : Exporter l'image en WebP (ou AVIF) redimensionnée à la largeur d'affichage réelle (1200 px maximum), viser moins de 300 Ko, puis remplacer la balise par <picture><source type="image/webp" srcset="img/devanture.webp"><img src="img/devanture.webp" loading="lazy" width="1200" height="825" alt="..."></picture> (adapter le alt au contenu réel de l'image).
- **Référence** : RGESN 2024 / CNUMR BP « Images : format et poids adaptés »

### 16. 🟠 [MAJEURE] Logo PNG de 775 Ko pour une affichage en vignette

- **Emplacement** : `img/logo.png:1`
- **Extrait** : `logo.png`
- **Problème** : img/logo.png pèse 775,2 Ko pour 600×600 px et est utilisée par index.html:13. Ce poids est disproportionné pour un logo, qui est en général affiché bien plus petit, et il est téléchargé sur chaque page.
- **Correction** : Si le logo est vectoriel, le fournir en SVG (quelques Ko). Sinon, le convertir en WebP ou en PNG optimisé à 2× la taille d'affichage (par exemple 300×300 px) et viser moins de 50 Ko, en adaptant la référence dans index.html:13.
- **Référence** : RGESN 2024 / CNUMR BP « Images : format et poids adaptés »

### 17. 🟠 [MAJEURE] Logo de 775 Ko servi en 600×600 alors qu'il est affiché à 120 px

- **Emplacement** : `index.html:13`
- **Extrait** : `<img src="img/logo.png" class="logo">`
- **Problème** : logo.png pèse 775 Ko pour 600×600 px alors qu'il est affiché à environ 120 px dans l'en-tête : plusieurs centaines de Ko sont téléchargés pour rien à chaque chargement de page. Un fichier de 240 px en WebP rendrait le même rendu net sur écrans Retina pour une fraction du poids.
- **Correction** : <img src="img/logo-240.webp" width="120" height="120" class="logo">
- **Référence** : RGESN / CNUMR BP sur le poids et le format des images (dimensions adaptées, format WebP/AVIF)

### 18. 🟡 [MINEURE] Trois familles de polices et axes de graisses complets chargés en bloquant le rendu

- **Emplacement** : `index.html:7`
- **Extrait** : `href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@100..900&family=Lobster`
- **Problème** : La feuille de style charge Playfair Display sur toute la plage 100..900, Lobster et Roboto en six graisses, depuis un service tiers et de façon bloquante dans le head, alors que le site est une vitrine simple. Le poids n'est pas mesurable ici, mais le nombre de familles et de graisses est excessif pour l'usage et ajoute une requête tierce au premier affichage.
- **Correction** : Ne garder que les familles et graisses réellement utilisées dans style.css, par exemple : <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Roboto:wght@400;700&display=swap" rel="stylesheet"> (ou auto-héberger les polices en WOFF2 sous-ensemblées)
- **Référence** : RGESN / CNUMR BP sur les polices web (limiter familles et graisses, éviter les services tiers superflus)

### 19. 🟡 [MINEURE] jQuery non minifié chargé de façon bloquante dans le head

- **Emplacement** : `index.html:9`
- **Extrait** : `<script src="https://code.jquery.com/jquery-3.7.1.js"></script>`
- **Problème** : La bibliothèque est servie en version non minifiée (jquery-3.7.1.js au lieu de .min.js) et sans defer, donc elle bloque l'analyse du HTML avant le premier affichage. Une version minifiée plus légère et un chargement différé réduiraient le transfert et le temps de blocage.
- **Correction** : <script src="https://code.jquery.com/jquery-3.7.1.min.js" defer></script>  (et ajouter defer à <script src="script.js"> pour conserver l'ordre d'exécution)
- **Référence** : RGESN / CNUMR BP sur les scripts (version minifiée en production, chargement différé des scripts bloquants)

### 20. 🟡 [MINEURE] Script Google Maps chargé systématiquement au démarrage

- **Emplacement** : `script.js:60`
- **Extrait** : `chargerCarte();`
- **Problème** : `chargerCarte()` injecte le script de l'API Google Maps à chaque chargement de page, même si la carte est sous la ligne de flottaison ou si l'utilisateur ne consulte jamais le plan d'accès. Ce tiers pèse sur le temps de chargement et les requêtes sortantes.
- **Correction** : Différer l'appel avec un IntersectionObserver sur l'élément `#carte`, par exemple : `new IntersectionObserver((entries, obs) => { if (entries[0].isIntersecting) { chargerCarte(); obs.disconnect(); } }).observe(document.getElementById("carte"));`
- **Référence** : RGESN / CNUMR BP : charger les scripts tiers et ressources lourdes uniquement à la demande

## Méthode et sobriété

- Fichiers inventoriés : 8 ; lus ligne à ligne par les agents : 5 ; exclus (binaires, générés, lockfiles) : 3.
- Modèles : détection `haiku`, cartographe `haiku`, vérification `sonnet` (via Claude Code headless).
- Appels au modèle : 2 (+ 14 servis par le cache), tokens : 11297 en entrée / 3182 en sortie, coût estimé : 0.0218 $.
- Durée totale : 20.2 s.
- Constats candidats écartés par le vérificateur (faux positifs probables, doublons) : 3.

<details><summary>Fichiers non lus ligne à ligne</summary>

- `README.md` (267 o) : documentation
- `img/devanture.png` (3.8 Mo) : binaire (image) : seuls poids et dimensions sont analysés
- `img/logo.png` (775.2 Ko) : binaire (image) : seuls poids et dimensions sont analysés

</details>

## Limites

Audit statique automatisé : les contrastes sont estimés depuis le code, sans rendu ; les vulnérabilités des dépendances viennent des connaissances du modèle, sans base CVE ; le comportement à l'exécution n'est pas testé. Les constats sont à valider par un humain avant correction.
