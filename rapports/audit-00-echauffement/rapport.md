# Rapport d'audit : `audit-00-echauffement`

Dépôt audité : https://github.com/RoxaneGall/audit-00-echauffement · commit `21e195e` · généré le 04/12/2026 11:42 (heure de Paris) par le workflow agentique de ce dépôt, sans retouche manuelle.

## L'application en bref

Site vitrine statique de la boulangerie « Au Fournil des Lilas » (Paris 19e) : horaires, bouton de commande, formulaire de newsletter et carte. La pile est du HTML, CSS et JavaScript sans build, avec jQuery 3.7.1 chargé depuis un CDN. Il n'y a ni backend, ni base de données, ni CI, ni tâche planifiée. Le README indique un serveur `python -m http.server 8080` et précise « projet pédagogique : ne pas déployer ». Publiquement, le dépôt expose une clé API Google Maps en dur dans script.js:1, ainsi que des ressources tierces (Google Fonts, jQuery, Maps) chargées sans intégrité.

## Synthèse

| Axe | 🔴 Critique | 🟠 Majeure | 🟡 Mineure | Total |
|---|---|---|---|---|
| Accessibilité | 1 | 7 | 2 | **10** |
| Sécurité | 1 | 2 | 0 | **3** |
| Green IT | 1 | 4 | 2 | **7** |
| **Total** | 3 | 13 | 4 | **20** |

## Index des constats

| # | Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|---|
| 1 | Accessibilité | 🔴 critique | `index.html:40` | Bouton de commande non accessible au clavier |
| 2 | Accessibilité | 🟠 majeure | `index.html:2` | Langue de la page non déclarée |
| 3 | Accessibilité | 🟠 majeure | `index.html:13` | Logo sans attribut alt |
| 4 | Accessibilité | 🟠 majeure | `index.html:24` | Saut de niveau de titre (h1 vers h4) |
| 5 | Accessibilité | 🟠 majeure | `index.html:49` | Champ e-mail de la newsletter sans étiquette |
| 6 | Accessibilité | 🟠 majeure | `style.css:28` | Slogan en gris clair à contraste insuffisant sur le fond crème |
| 7 | Accessibilité | 🟠 majeure | `style.css:64` | Indicateur de focus supprimé sur les champs et les boutons |
| 8 | Accessibilité | 🟠 majeure | `style.css:78` | Mentions légales en gris très clair, illisibles sur fond crème |
| 9 | Accessibilité | 🟡 mineure | `script.js:19` | Horaires absents sans JavaScript |
| 10 | Accessibilité | 🟡 mineure | `script.js:46` | Carte Google Maps sans nom accessible ni alternative textuelle |
| 11 | Sécurité | 🔴 critique | `script.js:13` | XSS DOM : paramètre d'URL « prenom » injecté via innerHTML |
| 12 | Sécurité | 🟠 majeure | `index.html:9` | jQuery chargé depuis un CDN sans attribut integrity (SRI) |
| 13 | Sécurité | 🟠 majeure | `script.js:1` | Clé API Google Maps écrite en dur dans le dépôt |
| 14 | Green IT | 🔴 critique | `index.html:20` · `img/devanture.png` | Photo de devanture de 3,8 Mo chargée en PNG sur la page d'accueil |
| 15 | Green IT | 🟠 majeure | `index.html:9` | jQuery non minifiée et bloquante chargée dans le head pour trois appels |
| 16 | Green IT | 🟠 majeure | `index.html:13` · `img/logo.png` | Logo de 775 Ko servi en 600×600 px alors qu'il est affiché à 120 px |
| 17 | Green IT | 🟠 majeure | `script.js:31` | jQuery non minifiée chargée pour trois appels natifs |
| 18 | Green IT | 🟠 majeure | `script.js:59` | Relance de la lecture de horaires.json toutes les secondes |
| 19 | Green IT | 🟡 mineure | `index.html:7` | Trois familles de polices Google Fonts avec plages de graisses larges |
| 20 | Green IT | 🟡 mineure | `style.css:14` | Troisième famille de police web pour un seul titre |

## Accessibilité

### 1. 🔴 [CRITIQUE] Bouton de commande non accessible au clavier

- **Emplacement** : `index.html:40`

- **Extrait** : `<div class="bouton" onclick="ouvrirCommande()">`
- **Problème** : Le bouton « Commander » est un div sans rôle, non focusable (pas de tabindex) et sans gestion des touches Entrée/Espace : il est inaccessible au clavier et aux lecteurs d'écran, alors que la commande est la fonction principale de cette section. Le panneau révélé (index.html:41) n'est annoncé par aucun état aria-expanded.
- **Correction** : &lt;button type="button" class="bouton" onclick="ouvrirCommande()" aria-expanded="false" aria-controls="panneau-commande"&gt;Commander&lt;/button&gt;
- **Référence** : RGAA 4 7.1 / WCAG 2.1.1 Clavier et 4.1.2 Nom, rôle, valeur

### 2. 🟠 [MAJEURE] Langue de la page non déclarée

- **Emplacement** : `index.html:2`

- **Extrait** : `<html>`
- **Problème** : L'élément &lt;html&gt; n'a pas d'attribut lang alors que le contenu est en français : les lecteurs d'écran ne savent pas quelle langue de synthèse utiliser ni comment prononcer le texte.
- **Correction** : &lt;html lang="fr"&gt;
- **Référence** : RGAA 4 8.3 / WCAG 3.1.1 Langue de la page

### 3. 🟠 [MAJEURE] Logo sans attribut alt

- **Emplacement** : `index.html:13`

- **Extrait** : `<img src="img/logo.png" class="logo">`
- **Problème** : Le logo n'a aucun attribut alt, donc les lecteurs d'écran annoncent le nom du fichier ou un libellé générique. Le nom de la boulangerie est déjà donné par le h1 juste en dessous (index.html:14), le logo est donc décoratif et doit être marqué comme tel.
- **Correction** : &lt;img src="img/logo.png" class="logo" alt=""&gt;
- **Référence** : RGAA 4 1.1 / WCAG 1.1.1 Contenu non textuel

### 4. 🟠 [MAJEURE] Saut de niveau de titre (h1 vers h4)

- **Emplacement** : `index.html:24`

- **Extrait** : `<h4>Bienvenue</h4>`
- **Problème** : Le titre « Bienvenue » suit directement le h1 (index.html:14) en sautant les niveaux h2 et h3. Les utilisateurs de lecteurs d'écran naviguant par titres perdent la structure de la page, alors que les autres sections utilisent h2.
- **Correction** : &lt;h2&gt;Bienvenue&lt;/h2&gt;
- **Référence** : RGAA 4 9.1 / WCAG 1.3.1 Information et relations

### 5. 🟠 [MAJEURE] Champ e-mail de la newsletter sans étiquette

- **Emplacement** : `index.html:49`

- **Extrait** : `<input type="email" name="email" placeholder="Votre e-mail">`
- **Problème** : Le champ n'a ni &lt;label&gt; associé ni aria-label ni aria-labelledby : le placeholder disparaît à la saisie et n'est pas un nom accessible fiable, donc un utilisateur de lecteur d'écran ne sait pas ce que le champ attend.
- **Correction** : &lt;input type="email" name="email" placeholder="Votre e-mail" aria-label="Votre adresse e-mail"&gt;
- **Référence** : RGAA 4 11.1 / WCAG 3.3.2 Étiquettes ou instructions et 1.3.1

### 6. 🟠 [MAJEURE] Slogan en gris clair à contraste insuffisant sur le fond crème

- **Emplacement** : `style.css:28`

- **Extrait** : `color: #c9bfb3;`
- **Problème** : Le texte #c9bfb3 posé sur le fond #fffaf2 (body, style.css:5) affiche un contraste d'environ 1,7:1, très en dessous du seuil de 4,5:1 pour du texte courant. Le slogan, en italique, est difficile à lire pour les malvoyants et les personnes âgées.
- **Correction** : color: #8b4513;  /* contraste d'environ 6,8:1 sur #fffaf2 */
- **Référence** : RGAA 4 3.2 / WCAG 1.4.3 Contraste minimum

### 7. 🟠 [MAJEURE] Indicateur de focus supprimé sur les champs et les boutons

- **Emplacement** : `style.css:64`

- **Extrait** : `outline: none;`
- **Problème** : La règle `input:focus, button:focus { outline: none; }` supprime le contour de focus sans le remplacer : un utilisateur au clavier ne voit plus quel champ de la newsletter ou quel bouton est actif.
- **Correction** : input:focus, button:focus { outline: 3px solid #8b4513; outline-offset: 2px; }
- **Référence** : RGAA 4 10.7 / WCAG 2.4.7 Focus visible

### 8. 🟠 [MAJEURE] Mentions légales en gris très clair, illisibles sur fond crème

- **Emplacement** : `style.css:78`

- **Extrait** : `color: #d8d0c6;`
- **Problème** : Le texte #d8d0c6 de .mentions, en 0,8rem, posé sur le fond #fffaf2 (body, style.css:5), n'atteint qu'un contraste d'environ 1,5:1. Le texte est quasiment invisible, et la taille réduite aggrave la gêne.
- **Correction** : color: #5c4a3a;  /* contraste d'environ 7,2:1 sur #fffaf2 */
- **Référence** : RGAA 4 3.2 / WCAG 1.4.3 Contraste minimum

### 9. 🟡 [MINEURE] Horaires absents sans JavaScript

- **Emplacement** : `script.js:19`

- **Extrait** : `liste.textContent = "";`
- **Problème** : La liste #liste-horaires est vidée puis remplie uniquement par afficherHoraires() : sans JavaScript, ou si le script ne s'exécute pas, les horaires d'ouverture n'apparaissent nulle part dans la page (les &lt;li&gt; doivent être présents dans index.html:34).
- **Correction** : Écrire les &lt;li&gt; des horaires directement dans index.html:34 (Mardi au samedi : 7h00 – 20h00, Dimanche : 7h00 – 13h30, Lundi : Fermé) et ne garder dans script.js que la régénération à partir de HORAIRES, ou supprimer le vidage et ne pas toucher au contenu statique.
- **Référence** : RGAA 4 13.1 / WCAG 1.3.1 Information et relations

### 10. 🟡 [MINEURE] Carte Google Maps sans nom accessible ni alternative textuelle

- **Emplacement** : `script.js:46`

- **Extrait** : `new google.maps.Map(document.getElementById("carte"), {`
- **Problème** : Le conteneur #carte reçoit une carte interactive sans rôle ni libellé : un lecteur d'écran l'annonce comme un simple bloc vide, et l'adresse n'est donnée que dans le pied de page (index.html:61).
- **Correction** : const conteneur = document.getElementById("carte"); conteneur.setAttribute("role", "region"); conteneur.setAttribute("aria-label", "Plan d'accès : Au Fournil des Lilas, Paris 19e"); new google.maps.Map(conteneur, { center: { lat: 48.8771, lng: 2.3925 }, zoom: 16 });
- **Référence** : RGAA 4 1.1 / WCAG 1.1.1 Contenu non textuel


## Sécurité

### 11. 🔴 [CRITIQUE] XSS DOM : paramètre d'URL « prenom » injecté via innerHTML

- **Emplacement** : `script.js:13`

- **Extrait** : `document.getElementById("message-accueil").innerHTML =`
- **Problème** : Le paramètre prenom lu depuis l'URL (script.js:11) est concaténé sans échappement (script.js:14) puis inséré en HTML brut dans #message-accueil (index.html:25) ; une URL du type ?prenom=&lt;img src=x onerror=...&gt; exécute du JavaScript dans l'origine du site, et le lien peut être diffusé à des clients.
- **Correction** : document.getElementById("message-accueil").textContent = "Bonjour " + prenom + ", ravi de vous revoir !";
- **Référence** : OWASP A03:2021 Injection / CWE-79 : Cross-site Scripting (DOM-based)

### 12. 🟠 [MAJEURE] jQuery chargé depuis un CDN sans attribut integrity (SRI)

- **Emplacement** : `index.html:9`

- **Extrait** : `<script src="https://code.jquery.com/jquery-3.7.1.js"></script>`
- **Problème** : Le script jQuery est chargé depuis code.jquery.com sans attribut integrity ni crossorigin : si le CDN ou le transport est compromis, un script arbitraire s'exécute dans le contexte de la page, avec accès au DOM et aux paramètres d'URL. Ce script étant tiers et versionné (jQuery 3.7.1), le hash SRI est connu et peut être ajouté.
- **Correction** : &lt;script src="https://code.jquery.com/jquery-3.7.1.js" integrity="&lt;hash SRI sha384 publié par jQuery pour jquery-3.7.1.js&gt;" crossorigin="anonymous"&gt;&lt;/script&gt;
- **Référence** : OWASP A08:2021 Software and Data Integrity Failures / MDN Subresource Integrity

### 13. 🟠 [MAJEURE] Clé API Google Maps écrite en dur dans le dépôt

- **Emplacement** : `script.js:1`

- **Extrait** : `const MAPS_API_KEY = "`
- **Problème** : La clé est versionnée en clair dans script.js:1 et concaténée à l'URL du script Maps (script.js:41), donc visible de tout visiteur et de quiconque clone le dépôt. Elle peut être utilisée par un tiers pour consommer le quota et générer des frais sur le compte Google Cloud.
- **Correction** : Supprimer la clé du fichier, la révoquer dans la console Google Cloud, en générer une nouvelle restreinte par référent HTTP (domaine de production uniquement) et la charger depuis une configuration non versionnée, par exemple : const MAPS_API_KEY = wind…[masqué]; (défini par un fichier de configuration ignoré par Git).
- **Référence** : OWASP A07:2021 Identification and Authentication Failures / CWE-798 : identifiants en dur


## Green IT

### 14. 🔴 [CRITIQUE] Photo de devanture de 3,8 Mo chargée en PNG sur la page d'accueil

- **Emplacement** : `index.html:20`
- **Même défaut, vu aussi depuis** : `img/devanture.png` (3.8 Mo, 1600×1100)
- **Extrait** : `<img src="img/devanture.png" alt="La devanture de la boulangerie`
- **Problème** : L'image pèse 3,8 Mo pour 1600×1100 px et s'affiche sur toute la largeur de la page (style.css:32-35). Elle est téléchargée à chaque visite de l'unique page, en PNG, sans format moderne ni `srcset`, ce qui alourdit fortement le chargement, surtout sur mobile.
- **Correction** : Exporter la photo en WebP (ou AVIF) redimensionnée à la largeur réellement affichée, puis référencer `<img src="img/devanture.webp" width="1600" height="1100" alt="La devanture de la boulangerie, rue des Lilas">` (avec les dimensions réelles de l'export).
- **Référence** : RGESN 4.x / CNUMR BP : images (formats modernes, dimensionnement adapté à l'affichage)

### 15. 🟠 [MAJEURE] jQuery non minifiée et bloquante chargée dans le head pour trois appels

- **Emplacement** : `index.html:9`

- **Extrait** : `<script src="https://code.jquery.com/jquery-3.7.1.js"></script>`
- **Problème** : La bibliothèque entière, en version non minifiée (`jquery-3.7.1.js`), est téléchargée et exécutée avant le rendu, alors que script.js n'utilise que `.text()` (script.js:31), `.removeAttr()` (script.js:36) et `.on("submit")` (script.js:52), trois fonctions natives du DOM.
- **Correction** : Supprimer cette ligne, remplacer `$(...).text(x)` par `el.textContent = x`, `.removeAttr(n)` par `el.removeAttribute(n)` et `.on("submit", f)` par `form.addEventListener("submit", f)`, puis charger script.js avec `<script src="script.js" defer></script>`.
- **Référence** : RGESN 4.x / CNUMR BP : bibliothèques tierces (dépendance superflue, JavaScript natif) et performance de chargement

### 16. 🟠 [MAJEURE] Logo de 775 Ko servi en 600×600 px alors qu'il est affiché à 120 px

- **Emplacement** : `index.html:13`
- **Même défaut, vu aussi depuis** : `img/logo.png` (775.2 Ko, 600×600)
- **Extrait** : `<img src="img/logo.png" class="logo">`
- **Problème** : Le fichier logo.png pèse 775 Ko pour une image affichée à 120 px de côté (style.css:23-25) : plus de 95 % des octets sont inutiles à l'affichage. Le PNG n'a pas de version moderne ni de dimension adaptée.
- **Correction** : Remplacer le fichier par une version WebP de 240 px (2× la taille affichée) et écrire `<img src="img/logo.webp" class="logo" width="120" height="120" alt="">` si le logo est purement décoratif, ou garder un `alt` explicite s'il porte le nom de la boulangerie.
- **Référence** : RGESN 4.x / CNUMR BP : images (dimensionnement et format adaptés)

### 17. 🟠 [MAJEURE] jQuery non minifiée chargée pour trois appels natifs

- **Emplacement** : `script.js:31`

- **Extrait** : `$("#statut-ouverture").text(data.ouvert`
- **Problème** : La bibliothèque jQuery 3.7.1 complète, en version non minifiée et bloquante dans le head (index.html:9), n'est utilisée que pour `.text()` (ligne 31), `.removeAttr()` (ligne 36) et `.on("submit")` (ligne 52). Ces trois usages sont couverts nativement par le DOM, la bibliothèque alourdit donc chaque chargement de page pour un gain nul.
- **Correction** : Remplacer par `document.getElementById("statut-ouverture").textContent = data.ouvert ? "Ouvert en ce moment" : "Fermé en ce moment";`, `document.getElementById("panneau-commande").removeAttribute("hidden");` et `document.getElementById("form-newsletter").addEventListener("submit", function (e) { ... });`, puis supprimer la balise `<script>` de jQuery à index.html:9.
- **Référence** : RGESN 4.x / CNUMR BP « limiter le recours aux bibliothèques lourdes pour un usage minime »

### 18. 🟠 [MAJEURE] Relance de la lecture de horaires.json toutes les secondes

- **Emplacement** : `script.js:59`

- **Extrait** : `setInterval(rafraichirStatut, 1000);`
- **Problème** : La minuterie relance fetch("horaires.json") (script.js:28) chaque seconde, indéfiniment, alors que le statut d'ouverture ne change qu'aux heures d'ouverture et de fermeture. Chaque visiteur génère ainsi environ 3 600 requêtes par heure pour un fichier qui ne change pas, sans cache ni arrêt.
- **Correction** : Supprimer la ligne 59 et ne conserver que l'appel initial `rafraichirStatut();` (ligne 58) ; si un rafraîchissement périodique est voulu, le limiter par exemple à `setInterval(rafraichirStatut, 60 * 60 * 1000);` (une fois par heure) et ajouter `cache: "no-cache"` à l'appel fetch de la ligne 28.
- **Référence** : RGESN 4.x / CNUMR BP « limiter les requêtes réseau inutiles » ; RGESN « réduire les appels serveur répétés »

### 19. 🟡 [MINEURE] Trois familles de polices Google Fonts avec plages de graisses larges

- **Emplacement** : `index.html:7`

- **Extrait** : `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Playfair`
- **Problème** : La feuille charge trois familles (Playfair Display en plage variable 100–900, Lobster, Roboto en six graisses) pour un site vitrine, ce qui ajoute plusieurs requêtes et fichiers de police à chaque visite.
- **Correction** : Ne conserver que les familles et les graisses réellement utilisées dans style.css, par exemple `family=Roboto:wght@400;700` et `family=Playfair+Display:wght@700`, en supprimant les plages `100..900` et les graisses inutilisées.
- **Référence** : RGESN 4.x / CNUMR BP : polices web (limiter les familles et les graisses chargées)

### 20. 🟡 [MINEURE] Troisième famille de police web pour un seul titre

- **Emplacement** : `style.css:14`

- **Extrait** : `font-family: "Lobster", cursive;`
- **Problème** : Le site charge trois familles de polices web (Roboto, Lobster, Playfair Display) alors que Lobster ne sert qu'au titre h1 de l'en-tête. Chaque famille supplémentaire ajoute une requête et des fichiers de police téléchargés pour un usage minime.
- **Correction** : Retirer Lobster et appliquer Playfair Display au h1 : h1 { font-family: "Playfair Display", serif; } (ou ne charger que la graisse utilisée).
- **Référence** : RGESN 4.x / CNUMR BP (polices web : limiter le nombre de familles et de graisses)

## Méthode et sobriété

- Fichiers inventoriés : 8 ; lus ligne à ligne par les agents : 5 ; exclus (binaires, générés, lockfiles) : 3.
- Modèles : détection `haiku`, cartographe `haiku`, vérification `sonnet` (via Claude Code headless).
- Prompts : versionnés dans le dossier `prompts/` du dépôt de l'agent (cartographe ; détection = règles communes et pièges + checklist de l'axe ; structure ; vérificateur).
- Appels au modèle : 15 (+ 0 servis par le cache), tokens : [masqué] en entrée / 39205 en sortie, coût estimé : 0.1104 $.
- Durée totale : 68.6 s.
- Doublons inter-fichiers fusionnés par le code (même défaut vu depuis un asset et depuis la ligne qui le cite, ou depuis le manifeste et l'import d'une dépendance) : 2.
- Constats candidats écartés par le vérificateur (faux positifs probables, doublons) : 0.
- Dépendances : npm audit : sans manifeste npm.

<details><summary>Fichiers non lus ligne à ligne</summary>

- `README.md` (267 o) : documentation
- `img/devanture.png` (3.8 Mo) : binaire (image) : seuls poids et dimensions sont analysés
- `img/logo.png` (775.2 Ko) : binaire (image) : seuls poids et dimensions sont analysés

</details>

## Limites

Audit statique automatisé : les contrastes sont estimés depuis le code, sans rendu ; les vulnérabilités des dépendances npm viennent de `npm audit` (base GitHub Advisory) quand il est disponible, sinon des connaissances du modèle ; sans lockfile dans le dépôt, les dépendances transitives sont résolues le jour de l'audit ; le comportement à l'exécution n'est pas testé. Les constats sont à valider par un humain avant correction.
