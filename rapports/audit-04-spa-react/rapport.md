# Rapport d'audit : `audit-04-spa-react`

Dépôt audité : https://github.com/RoxaneGall/audit-04-spa-react · commit `0ffb5e5` · généré le 04/12/2026 11:52 (heure de Paris) par le workflow agentique de ce dépôt, sans retouche manuelle.

## L'application en bref

Application React 18 / Vite 5 (SPA « Agenda des assos », Maison des associations de Villebrune) : agenda des événements, inscriptions, statistiques (Chart.js) et espace d'administration. Le dépôt ne contient que le front ; l'API (http://api.maison-assos.example/v1) et la base de données sont externes et absents du dépôt, donc non auditables ici. La CI (GitHub Actions) build le front et l'envoie en FTP clair vers l'hébergement ; un Dockerfile lance le serveur de développement Vite. Exposé publiquement : le bundle JS (et son sourcemap commité dans dist/) contenant un jeton admin en dur, des scripts tiers chargés depuis index.html (Google Analytics, Hotjar, Facebook), et les pages agenda/statistiques.

## Synthèse

| Axe | 🔴 Critique | 🟠 Majeure | 🟡 Mineure | Total |
|---|---|---|---|---|
| Accessibilité | 6 | 19 | 1 | **26** |
| Sécurité | 6 | 15 | 5 | **26** |
| Green IT | 1 | 16 | 14 | **31** |
| **Total** | 13 | 50 | 20 | **83** |

## Index des constats

| # | Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|---|
| 1 | Accessibilité | 🔴 critique | `src/App.jsx:28` | Onglet « Agenda » en div cliquable, inaccessible au clavier |
| 2 | Accessibilité | 🔴 critique | `src/App.jsx:29` | Onglet « Statistiques » en div cliquable, inaccessible au clavier |
| 3 | Accessibilité | 🔴 critique | `src/App.jsx:31` | Onglet « Administration » en div cliquable, inaccessible au clavier |
| 4 | Accessibilité | 🔴 critique | `src/components/FiltreCategorie.jsx:14` | Bouton d'ouverture du filtre en div non focusable ni utilisable au clavier |
| 5 | Accessibilité | 🔴 critique | `src/components/FiltreCategorie.jsx:19` | Option « Toutes les catégories » non accessible au clavier |
| 6 | Accessibilité | 🔴 critique | `src/components/FiltreCategorie.jsx:21` | Options de catégorie en div cliquable non accessibles au clavier |
| 7 | Accessibilité | 🟠 majeure | `index.html:2` | Langue de la page non déclarée sur l'élément html |
| 8 | Accessibilité | 🟠 majeure | `src/App.jsx:26` | Logo de la Maison des associations sans attribut alt |
| 9 | Accessibilité | 🟠 majeure | `src/App.jsx:47` | Vue statistiques sans titre de niveau 1 |
| 10 | Accessibilité | 🟠 majeure | `src/App.jsx:58` | Bouton « remonter en haut » sans nom accessible |
| 11 | Accessibilité | 🟠 majeure | `src/components/Bandeau.jsx:13` | Bandeau à défilement automatique sans contrôle de pause |
| 12 | Accessibilité | 🟠 majeure | `src/components/BoutonIcone.jsx:3` | Bouton ne contenant qu'une icône sans nom accessible |
| 13 | Accessibilité | 🟠 majeure | `src/components/Connexion.jsx:17` | Échec de connexion signalé uniquement par une classe CSS |
| 14 | Accessibilité | 🟠 majeure | `src/components/Connexion.jsx:37` | Champ e-mail sans étiquette (placeholder seul) |
| 15 | Accessibilité | 🟠 majeure | `src/components/Connexion.jsx:44` | Champ mot de passe sans étiquette (placeholder seul) |
| 16 | Accessibilité | 🟠 majeure | `src/components/Graphique.jsx:41` | Graphique Chart.js sans alternative textuelle |
| 17 | Accessibilité | 🟠 majeure | `src/components/ListeEvenements.jsx:29` | Affiche d'événement sans attribut alt |
| 18 | Accessibilité | 🟠 majeure | `src/components/ListeEvenements.jsx:31` | Titre d'événement en h3 sans h2 : saut de niveau |
| 19 | Accessibilité | 🟠 majeure | `src/components/ListeEvenements.jsx:35` | Bouton favori sans nom accessible |
| 20 | Accessibilité | 🟠 majeure | `src/components/ListeEvenements.jsx:36` | Bouton favori bascule sans état aria-pressed |
| 21 | Accessibilité | 🟠 majeure | `src/styles/app.css:15` | Indicateur de focus supprimé sur tous les éléments |
| 22 | Accessibilité | 🟠 majeure | `src/styles/app.css:68` | Texte blanc superposé aux photos du bandeau sans fond de repli |
| 23 | Accessibilité | 🟠 majeure | `src/styles/app.css:90` | Dates et lieux d'événements à contraste insuffisant |
| 24 | Accessibilité | 🟠 majeure | `src/styles/app.css:115` | Animation de pulsation infinie sur les boutons-icônes |
| 25 | Accessibilité | 🟠 majeure | `src/styles/app.css:130` | Texte du pied de page quasi illisible sur fond gris clair |
| 26 | Accessibilité | 🟡 mineure | `src/App.jsx:25` | Absence de lien d'évitement vers le contenu principal |
| 27 | Sécurité | 🔴 critique | `.github/workflows/deploy.yml:4` | Workflow déclenché par pull_request_target avec checkout du code de la PR et secrets FTP |
| 28 | Sécurité | 🔴 critique | `dist/assets/index-B_TXm7Th.js:234` | Jeton admin codé en dur dans le bundle JS publié |
| 29 | Sécurité | 🔴 critique | `dist/assets/index-B_TXm7Th.js.map:1` | Source map publiée contenant le jeton admin et le code source |
| 30 | Sécurité | 🔴 critique | `src/api.js:19` | Jeton admin codé en dur injecté dans le bundle client |
| 31 | Sécurité | 🔴 critique | `src/components/ListeEvenements.jsx:34` | Description d'événement insérée en HTML brut (XSS stockée) |
| 32 | Sécurité | 🔴 critique | `src/config.js:4` | Jeton JWT administrateur codé en dur dans le code source |
| 33 | Sécurité | 🟠 majeure | `.github/workflows/deploy.yml:26` | Identifiants FTP écrits dans les logs de la CI |
| 34 | Sécurité | 🟠 majeure | `.github/workflows/deploy.yml:28` | Envoi FTP en clair avec mot de passe |
| 35 | Sécurité | 🟠 majeure | `Dockerfile:1` | Conteneur exécuté en root (aucune directive USER) |
| 36 | Sécurité | 🟠 majeure | `Dockerfile:8` | Serveur de développement Vite exposé publiquement en production |
| 37 | Sécurité | 🟠 majeure | `package.json:13` | Dépendance axios 0.21.1 affectée par plusieurs avis haute gravité |
| 38 | Sécurité | 🟠 majeure | `package.json:17` | Dépendance lodash 4.17.20 affectée par une injection de commande et une injection de code |
| 39 | Sécurité | 🟠 majeure | `package.json:18` | Dépendance moment 2.29.1 affectée par un path traversal et un ReDoS |
| 40 | Sécurité | 🟠 majeure | `package.json:25` | Vite 5.4.11 affecté par des contournements de server.fs.deny sur le serveur de développement |
| 41 | Sécurité | 🟠 majeure | `src/App.jsx:30` | Accès à l'espace d'administration décidé par un rôle lu dans le localStorage |
| 42 | Sécurité | 🟠 majeure | `src/api.js:4` | Jetons envoyés vers une API en http clair |
| 43 | Sécurité | 🟠 majeure | `src/api.js:13` | Réponses API entières journalisées dans la console |
| 44 | Sécurité | 🟠 majeure | `src/components/Connexion.jsx:13` | Jeton d'authentification stocké dans localStorage |
| 45 | Sécurité | 🟠 majeure | `src/config.js:1` | API d'administration appelée en HTTP non chiffré |
| 46 | Sécurité | 🟠 majeure | `vite.config.js:7` | Serveur de développement Vite exposé sur toutes les interfaces réseau |
| 47 | Sécurité | 🟠 majeure | `vite.config.js:11` | Source maps publiées en production alors que le bundle contient un jeton admin en dur |
| 48 | Sécurité | 🟡 mineure | `.github/workflows/deploy.yml:10` | Aucun bloc permissions : le GITHUB_TOKEN garde des droits étendus |
| 49 | Sécurité | 🟡 mineure | `.github/workflows/deploy.yml:13` | Actions tierces non épinglées par SHA de commit |
| 50 | Sécurité | 🟡 mineure | `.github/workflows/deploy.yml:19` | Node 18 utilisé en CI alors que le runtime est en fin de vie |
| 51 | Sécurité | 🟡 mineure | `Dockerfile:1` | Image de base Node non épinglée (tag latest) |
| 52 | Sécurité | 🟡 mineure | `index.html:4` | Aucune politique CSP déclarée dans la page |
| 53 | Green IT | 🔴 critique | `src/components/ListeEvenements.jsx:11` | GET /evenements relancé à chaque rendu (boucle infinie) |
| 54 | Green IT | 🟠 majeure | `.gitignore:1` | dist/ versionné : artefacts de build et source map commités |
| 55 | Green IT | 🟠 majeure | `Dockerfile:1` | Image de base node:latest complète au lieu d'une variante -alpine ou -slim |
| 56 | Green IT | 🟠 majeure | `dist/assets/index-B_TXm7Th.js:1` | Bundle JS unique de 950 Ko sans découpage |
| 57 | Green IT | 🟠 majeure | `dist/assets/index-DgmLivYl.css:1` | Feuille CSS générée de 335 Ko sans découpage |
| 58 | Green IT | 🟠 majeure | `index.html:8` | Script Google Analytics bloquant dans le head, sans async ni defer |
| 59 | Green IT | 🟠 majeure | `index.html:9` | Script Hotjar bloquant dans le head, sans async ni defer |
| 60 | Green IT | 🟠 majeure | `index.html:10` | Pixel Facebook bloquant dans le head, en troisième traceur tiers |
| 61 | Green IT | 🟠 majeure | `package.json:16` · `src/App.jsx:2` | jQuery embarqué pour un seul usage dans une application React |
| 62 | Green IT | 🟠 majeure | `public/img/bandeau-2.png:1` · `src/components/Bandeau.jsx:5` | Bandeau PNG de 3,8 Mo servi sur la page d'accueil |
| 63 | Green IT | 🟠 majeure | `public/img/bandeau-3.png:1` · `src/components/Bandeau.jsx:6` | Bandeau PNG de 3,8 Mo servi sur la page d'accueil |
| 64 | Green IT | 🟠 majeure | `src/App.jsx:3` · `src/components/ListeEvenements.jsx:3` · `src/main.jsx:6` | Bibliothèque moment chargée pour une seule configuration de locale |
| 65 | Green IT | 🟠 majeure | `src/App.jsx:7` | Composant de statistiques (Chart.js) importé statiquement dans le composant racine |
| 66 | Green IT | 🟠 majeure | `src/components/Bandeau.jsx:4` · `dist/img/bandeau-1.png` · `public/img/bandeau-1.png` | Visuels du bandeau livrés en PNG lourds au lieu de WebP ou AVIF |
| 67 | Green IT | 🟠 majeure | `src/components/Bandeau.jsx:19` | Trois PNG de plusieurs Mo chargés dès le montage du bandeau |
| 68 | Green IT | 🟠 majeure | `src/components/Graphique.jsx:16` | Polling de la fréquentation toutes les 5 secondes, même onglet masqué |
| 69 | Green IT | 🟠 majeure | `src/components/ListeEvenements.jsx:2` | Bibliothèque lodash entière importée pour trois fonctions |
| 70 | Green IT | 🟡 mineure | `.github/workflows/deploy.yml:4` | Build et déploiement relancés à chaque commit de chaque pull request |
| 71 | Green IT | 🟡 mineure | `.github/workflows/deploy.yml:21` | Dépendances réinstallées intégralement à chaque build, sans cache |
| 72 | Green IT | 🟡 mineure | `.github/workflows/deploy.yml:27` | Chaque fichier du build est renvoyé en entier à chaque déploiement |
| 73 | Green IT | 🟡 mineure | `Dockerfile:4` | Couche d'installation des dépendances invalidée à chaque modification du code |
| 74 | Green IT | 🟡 mineure | `index.html:7` | Trois familles de polices et neuf graisses de Poppins chargées en feuille bloquante |
| 75 | Green IT | 🟡 mineure | `src/App.jsx:9` | Espace d'administration importé statiquement alors qu'il n'est rendu que dans une vue |
| 76 | Green IT | 🟡 mineure | `src/components/Graphique.jsx:7` | Enregistrement de tous les composants Chart.js pour un seul graphique en barres |
| 77 | Green IT | 🟡 mineure | `src/components/ListeEvenements.jsx:28` | Clé de liste basée sur l'index d'une liste filtrée et triée |
| 78 | Green IT | 🟡 mineure | `src/main.jsx:3` | Feuille Bootstrap complète importée sur tout le site |
| 79 | Green IT | 🟡 mineure | `src/main.jsx:4` | JavaScript complet de Bootstrap (et Popper) chargé au démarrage |
| 80 | Green IT | 🟡 mineure | `src/main.jsx:5` | Feuille Font Awesome complète (toutes familles) importée au démarrage |
| 81 | Green IT | 🟡 mineure | `src/styles/app.css:69` | Troisième famille de police web pour un seul texte décoratif |
| 82 | Green IT | 🟡 mineure | `src/styles/app.css:115` | Animation infinie permanente sur l'icône de bouton |
| 83 | Green IT | 🟡 mineure | `vite.config.js:12` | Seuil d'alerte de taille des chunks relevé à 5000 Ko, masquant le bundle trop lourd |

## Accessibilité

### 1. 🔴 [CRITIQUE] Onglet « Agenda » en div cliquable, inaccessible au clavier

- **Emplacement** : `src/App.jsx:28`

- **Extrait** : `onClick={() => setVue("agenda")}>Agenda</div>`
- **Problème** : Le menu de navigation est un div avec onClick : il n'est ni focusable ni activable au clavier, et n'a aucun rôle, donc les utilisateurs clavier et lecteur d'écran ne peuvent pas changer de vue.
- **Correction** : &lt;button type="button" className={vue === "agenda" ? "onglet actif" : "onglet"} aria-current={vue === "agenda" ? "page" : undefined} onClick={() =&gt; setVue("agenda")}&gt;Agenda&lt;/button&gt;
- **Référence** : RGAA 4 7.1 / WCAG 2.1.1 Clavier

### 2. 🔴 [CRITIQUE] Onglet « Statistiques » en div cliquable, inaccessible au clavier

- **Emplacement** : `src/App.jsx:29`

- **Extrait** : `onClick={() => setVue("stats")}>Statistiques</div>`
- **Problème** : Le div avec onClick n'est ni focusable ni activable au clavier et n'expose aucun rôle : la vue statistiques est inaccessible sans souris.
- **Correction** : &lt;button type="button" className={vue === "stats" ? "onglet actif" : "onglet"} aria-current={vue === "stats" ? "page" : undefined} onClick={() =&gt; setVue("stats")}&gt;Statistiques&lt;/button&gt;
- **Référence** : RGAA 4 7.1 / WCAG 2.1.1 Clavier

### 3. 🔴 [CRITIQUE] Onglet « Administration » en div cliquable, inaccessible au clavier

- **Emplacement** : `src/App.jsx:31`

- **Extrait** : `onClick={() => setVue("admin")}>Administration</div>`
- **Problème** : Le div avec onClick n'est ni focusable ni activable au clavier : l'espace d'administration, affiché aux administrateurs, ne peut pas être ouvert sans souris.
- **Correction** : &lt;button type="button" className={vue === "admin" ? "onglet actif" : "onglet"} aria-current={vue === "admin" ? "page" : undefined} onClick={() =&gt; setVue("admin")}&gt;Administration&lt;/button&gt;
- **Référence** : RGAA 4 7.1 / WCAG 2.1.1 Clavier

### 4. 🔴 [CRITIQUE] Bouton d'ouverture du filtre en div non focusable ni utilisable au clavier

- **Emplacement** : `src/components/FiltreCategorie.jsx:14`

- **Extrait** : `<div className="filtre-bouton" onClick={() => setOuvert(!ouvert)}>`
- **Problème** : Le déclencheur du menu catégorie est un div avec onClick : il n'est ni focusable (pas de tabindex), ni activable au clavier (Entrée/Espace), il n'a aucun rôle et n'annonce pas son état (aria-expanded absent). Un utilisateur clavier ou lecteur d'écran ne peut donc ni ouvrir le filtre ni savoir qu'il s'agit d'un contrôle déployable.
- **Correction** : &lt;button type="button" className="filtre-bouton" aria-expanded={ouvert} onClick={() =&gt; setOuvert(!ouvert)}&gt;  (et fermer par &lt;/button&gt; à la ligne 16)
- **Référence** : RGAA 4 7.1.1 / WCAG 2.1.1 Clavier ; RGAA 4 7.1.2 / WCAG 4.1.2 Nom, rôle, valeur

### 5. 🔴 [CRITIQUE] Option « Toutes les catégories » non accessible au clavier

- **Emplacement** : `src/components/FiltreCategorie.jsx:19`

- **Extrait** : `<div className="filtre-option" onClick={() => choisir(null)}>`
- **Problème** : L'option de réinitialisation du filtre est un div cliquable sans tabindex, sans rôle et sans gestion des touches : il est impossible de revenir à « Toutes les catégories » sans souris.
- **Correction** : &lt;button type="button" className="filtre-option" onClick={() =&gt; choisir(null)}&gt;Toutes les catégories&lt;/button&gt;
- **Référence** : RGAA 4 7.1.1 / WCAG 2.1.1 Clavier

### 6. 🔴 [CRITIQUE] Options de catégorie en div cliquable non accessibles au clavier

- **Emplacement** : `src/components/FiltreCategorie.jsx:21`

- **Extrait** : `<div key={c} className="filtre-option" onClick={() => choisir(c)}>{c}</div>`
- **Problème** : Chaque catégorie de la liste est un div avec onClick, non focusable et sans rôle : aucune catégorie ne peut être choisie au clavier ni annoncée par un lecteur d'écran, ce qui rend le filtrage par catégorie inopérant pour ces utilisateurs.
- **Correction** : &lt;button key={c} type="button" className="filtre-option" onClick={() =&gt; choisir(c)}&gt;{c}&lt;/button&gt;
- **Référence** : RGAA 4 7.1.1 / WCAG 2.1.1 Clavier ; RGAA 4 7.1.2 / WCAG 4.1.2 Nom, rôle, valeur

### 7. 🟠 [MAJEURE] Langue de la page non déclarée sur l'élément html

- **Emplacement** : `index.html:2`

- **Extrait** : `<html>`
- **Problème** : L'élément &lt;html&gt; n'a pas d'attribut lang alors que la page est rédigée en français. Les lecteurs d'écran ne peuvent pas choisir la bonne synthèse vocale ni la prononciation, ce qui rend le contenu de l'agenda difficile à comprendre.
- **Correction** : &lt;html lang="fr"&gt;
- **Référence** : RGAA 4 8.3 / WCAG 3.1.1 Langue de la page (niveau A)

### 8. 🟠 [MAJEURE] Logo de la Maison des associations sans attribut alt

- **Emplacement** : `src/App.jsx:26`

- **Extrait** : `<img src="/img/logo.svg" className="logo" />`
- **Problème** : Le logo, qui identifie l'organisation, n'a pas d'attribut alt : le lecteur d'écran annonce le nom du fichier ou rien, et l'utilisateur ne sait pas quelle structure gère le site.
- **Correction** : &lt;img src="/img/logo.svg" className="logo" alt="Maison des associations de Villebrune" /&gt;
- **Référence** : RGAA 4 1.1 / WCAG 1.1.1 Contenu non textuel

### 9. 🟠 [MAJEURE] Vue statistiques sans titre de niveau 1

- **Emplacement** : `src/App.jsx:47`

- **Extrait** : `{vue === "stats" && <Graphique />}`
- **Problème** : Quand la vue statistiques est affichée, la page n'a aucun h1 : le seul titre est le h2 de src/components/Graphique.jsx:33, ce qui casse la structure de la page et la navigation par titres. La vue administration (ligne 48) a le même défaut via src/components/Administration.jsx:17.
- **Correction** : &lt;main className="container"&gt;{vue === "stats" &amp;&amp; &lt;&gt;&lt;h1&gt;Statistiques des associations&lt;/h1&gt;&lt;Graphique /&gt;&lt;/&gt;}
- **Référence** : RGAA 4 9.1 / WCAG 1.3.1 Info et relations

### 10. 🟠 [MAJEURE] Bouton « remonter en haut » sans nom accessible

- **Emplacement** : `src/App.jsx:58`

- **Extrait** : `<BoutonIcone icone="fa-arrow-up" onClick={remonter} />`
- **Problème** : Le bouton ne reçoit aucun libellé et ne contient qu'une icône : le lecteur d'écran annonce un bouton vide. Le composant src/components/BoutonIcone.jsx:3-4 ne fournit pas de nom par défaut.
- **Correction** : &lt;BoutonIcone icone="fa-arrow-up" libelle="Revenir en haut de la page" onClick={remonter} /&gt; (et dans BoutonIcone, transmettre libelle à aria-label du bouton et mettre aria-hidden="true" sur l'icône)
- **Référence** : RGAA 4 6.1 / WCAG 4.1.2 Nom, rôle, valeur

### 11. 🟠 [MAJEURE] Bandeau à défilement automatique sans contrôle de pause

- **Emplacement** : `src/components/Bandeau.jsx:13`

- **Extrait** : `const minuteur = setInterval(() => setCourant((c)`
- **Problème** : Le bandeau change de visuel et de texte toutes les 3 secondes sans fin et sans bouton pour l'arrêter, ce qui gêne les personnes ayant des troubles de l'attention ou de la lecture et celles qui lisent lentement. Le défilement doit être contrôlable par l'utilisateur.
- **Correction** : Ajouter un état `const [enPause, setEnPause] = useState(false);`, ne lancer le setInterval que si `!enPause` (dépendance `[enPause]`), et rendre dans le bandeau un bouton texte « Mettre en pause » / « Reprendre le défilement » avec `aria-pressed={enPause}` qui appelle `setEnPause`.
- **Référence** : RGAA 4 13.8 / WCAG 2.2.2 Pause, arrêt, masquage (niveau A)

### 12. 🟠 [MAJEURE] Bouton ne contenant qu'une icône sans nom accessible

- **Emplacement** : `src/components/BoutonIcone.jsx:3`

- **Extrait** : `<button type="button" className="bouton-icone" onClick={onClick}>`
- **Problème** : Le bouton ne contient que la balise d'icône `<i>` vide et aucun `aria-label`, `aria-labelledby` ni texte : un lecteur d'écran l'annonce comme « bouton » sans intitulé, et l'utilisateur ne sait pas ce qu'il déclenche. Comme le composant ne reçoit aucun libellé en prop, chaque appel hérite de ce défaut.
- **Correction** : Ajouter une prop `libelle` à la signature `export default function BoutonIcone({ icone, onClick, libelle })` et écrire `<button type="button" className="bouton-icone" onClick={onClick} aria-label={libelle}>`, en ajoutant `aria-hidden="true"` sur `<i className={"fa " + icone}></i>` ; chaque appel transmet alors un libellé réel (ex. « Revenir en haut de la page »).
- **Référence** : RGAA 4 11.9 / WCAG 2.2 4.1.2 Nom, rôle, valeur

### 13. 🟠 [MAJEURE] Échec de connexion signalé uniquement par une classe CSS

- **Emplacement** : `src/components/Connexion.jsx:17`

- **Extrait** : `setErreur(true);`
- **Problème** : L'échec de connexion ne modifie que la classe « champ invalide » (couleur) sans aucun message texte ni région annoncée : un utilisateur de lecteur d'écran ou daltonien n'apprend jamais que la connexion a échoué.
- **Correction** : Ajouter sous le bouton, dans le formulaire : {erreur &amp;&amp; &lt;p role="alert"&gt;Adresse e-mail ou mot de passe incorrect.&lt;/p&gt;}
- **Référence** : RGAA 11.10 et 11.13 / WCAG 3.3.1 Identification des erreurs, 4.1.3 Messages d'état

### 14. 🟠 [MAJEURE] Champ e-mail sans étiquette (placeholder seul)

- **Emplacement** : `src/components/Connexion.jsx:37`

- **Extrait** : `      <input`
- **Problème** : Le champ e-mail n'a qu'un placeholder, qui disparaît à la saisie et n'est pas une étiquette fiable : un lecteur d'écran l'annonce sans nom. Le formulaire de connexion est donc partiellement inutilisable pour les personnes aveugles ou malvoyantes.
- **Correction** : &lt;input type="email" aria-label="Adresse e-mail" placeholder="E-mail" value={email} onChange={(e) =&gt; setEmail(e.target.value)} className={erreur ? "champ invalide" : "champ"} /&gt;  (ou un &lt;label htmlFor&gt; associé à un id)
- **Référence** : RGAA 11.1 / WCAG 3.3.2 Étiquettes ou instructions

### 15. 🟠 [MAJEURE] Champ mot de passe sans étiquette (placeholder seul)

- **Emplacement** : `src/components/Connexion.jsx:44`

- **Extrait** : `      <input`
- **Problème** : Le champ mot de passe n'a qu'un placeholder, sans nom accessible : un lecteur d'écran annonce seulement un champ de mot de passe sans indication de son rôle. Le champ disparaît visuellement dès la première frappe.
- **Correction** : &lt;input type="password" aria-label="Mot de passe" placeholder="Mot de passe" value={motDePasse} onChange={(e) =&gt; setMotDePasse(e.target.value)} className={erreur ? "champ invalide" : "champ"} /&gt;
- **Référence** : RGAA 11.1 / WCAG 3.3.2 Étiquettes ou instructions

### 16. 🟠 [MAJEURE] Graphique Chart.js sans alternative textuelle

- **Emplacement** : `src/components/Graphique.jsx:41`

- **Extrait** : `<Bar data={donnees} />`
- **Problème** : Le canvas Chart.js n'a ni nom accessible ni équivalent textuel : les valeurs de fréquentation par catégorie ne sont accessibles qu'à la vue, et un lecteur d'écran n'annonce rien d'utile sur ce bloc.
- **Correction** : &lt;div className="graphique" role="img" aria-label={"Participants par catégorie : " + stats.map((s) =&gt; s.categorie + " " + s.participants).join(", ")}&gt;  (et conserver &lt;Bar data={donnees} /&gt; à l'intérieur)
- **Référence** : RGAA 4 1.1 / WCAG 2.2 1.1.1 Contenu non textuel

### 17. 🟠 [MAJEURE] Affiche d'événement sans attribut alt

- **Emplacement** : `src/components/ListeEvenements.jsx:29`

- **Extrait** : `<img src={evenement.affiche} className="affiche" />`
- **Problème** : L'affiche est une image porteuse d'information (visuel de l'événement) sans alternative : un lecteur d'écran annonce le nom du fichier ou rien. Le titre n'est pas repris par l'image.
- **Correction** : &lt;img src={evenement.affiche} alt={"Affiche : " + evenement.titre} className="affiche" /&gt;
- **Référence** : RGAA 4 1.1 / WCAG 1.1.1 Contenu non textuel

### 18. 🟠 [MAJEURE] Titre d'événement en h3 sans h2 : saut de niveau

- **Emplacement** : `src/components/ListeEvenements.jsx:31`

- **Extrait** : `<h3>{evenement.titre}</h3>`
- **Problème** : Le titre de chaque carte est un h3 alors que la page n'a qu'un h1 (src/App.jsx:42) : le niveau h2 est sauté, la hiérarchie des titres de l'agenda est cassée.
- **Correction** : &lt;h2&gt;{evenement.titre}&lt;/h2&gt;
- **Référence** : RGAA 4 9.1 / WCAG 1.3.1 Information et relations

### 19. 🟠 [MAJEURE] Bouton favori sans nom accessible

- **Emplacement** : `src/components/ListeEvenements.jsx:35`

- **Extrait** : `<BoutonIcone`
- **Problème** : Aucun libellé n'est transmis à BoutonIcone (src/components/BoutonIcone.jsx:3-4), qui rend un bouton ne contenant qu'une icône : le lecteur d'écran annonce un bouton sans nom.
- **Correction** : &lt;BoutonIcone libelle={favoris.includes(evenement.id) ? "Retirer des favoris" : "Ajouter aux favoris"} onClick={() =&gt; basculerFavori(evenement.id)} /&gt; et dans BoutonIcone.jsx, rendre le bouton avec aria-label={libelle}
- **Référence** : RGAA 4 11.9 / WCAG 4.1.2 Nom, rôle, valeur

### 20. 🟠 [MAJEURE] Bouton favori bascule sans état aria-pressed

- **Emplacement** : `src/components/ListeEvenements.jsx:36`

- **Extrait** : `icone={favoris.includes(evenement.id) ? "fa-solid fa-heart"`
- **Problème** : Le statut favori n'est transmis que par l'icône cœur plein ou vide : un utilisateur de lecteur d'écran ne sait pas si l'événement est déjà en favori, l'état de la bascule n'est pas exposé.
- **Correction** : Passer aria-pressed={favoris.includes(evenement.id)} à BoutonIcone (src/components/BoutonIcone.jsx:3-4) et le rendre sur le &lt;button&gt; : &lt;BoutonIcone aria-pressed={favoris.includes(evenement.id)} ... /&gt;
- **Référence** : RGAA 4 11.9 / WCAG 4.1.2 Nom, rôle, valeur

### 21. 🟠 [MAJEURE] Indicateur de focus supprimé sur tous les éléments

- **Emplacement** : `src/styles/app.css:15`

- **Extrait** : `outline: none !important;`
- **Problème** : La règle globale `*:focus` retire l'outline et le box-shadow avec `!important`, sans aucun style de remplacement : un utilisateur clavier ne voit plus où se trouve le focus sur les liens, boutons, champs et onglets de toute l'application.
- **Correction** : *:focus-visible { outline: 3px solid var(--bleu); outline-offset: 2px; }  /* et .entete :focus-visible { outline-color: #fff; } pour le fond bleu */
- **Référence** : RGAA 10.7 / WCAG 2.4.7 Visible Focus

### 22. 🟠 [MAJEURE] Texte blanc superposé aux photos du bandeau sans fond de repli

- **Emplacement** : `src/styles/app.css:68`

- **Extrait** : `color: #fff;`
- **Problème** : Le texte `.bandeau-texte` est blanc, sans couleur de fond, et posé au-dessus d'images qui changent (classe `cachee`, fondu d'opacité) : le contraste dépend de la photo et peut descendre sous les 3:1 exigés pour du gros texte.
- **Correction** : .bandeau-texte { color: #fff; background: rgba(29, 78, 137, 0.85); padding: 0.25rem 0.75rem; border-radius: 4px; }
- **Référence** : RGAA 3.2 / WCAG 1.4.3 Contraste minimum

### 23. 🟠 [MAJEURE] Dates et lieux d'événements à contraste insuffisant

- **Emplacement** : `src/styles/app.css:90`

- **Extrait** : `color: #9aa5b1;`
- **Problème** : Le gris #9aa5b1 sur fond blanc (`.carte-evenement`, ligne 79) donne un rapport d'environ 2,5:1 pour un texte de 0,85rem : très en dessous du seuil de 4,5:1 pour le texte courant.
- **Correction** : .date, .lieu { color: #5a6673; font-size: 0.85rem; }  /* #5a6673 sur #fff : environ 6:1 */
- **Référence** : RGAA 3.2 / WCAG 1.4.3 Contraste minimum

### 24. 🟠 [MAJEURE] Animation de pulsation infinie sur les boutons-icônes

- **Emplacement** : `src/styles/app.css:115`

- **Extrait** : `animation: pulsation 1.5s infinite;`
- **Problème** : L'icône de bouton pulse en boucle sans fin et sans arrêt possible, et aucune règle `prefers-reduced-motion` ne la désactive : contenu en mouvement qui se lance seul et ne peut pas être stoppé.
- **Correction** : .bouton-icone { /* animation supprimée */ }
  @media (prefers-reduced-motion: reduce) { .bouton-icone { animation: none; } }
- **Référence** : RGAA 13.8 / WCAG 2.2.2 Pause, arrêt, masquage

### 25. 🟠 [MAJEURE] Texte du pied de page quasi illisible sur fond gris clair

- **Emplacement** : `src/styles/app.css:130`

- **Extrait** : `color: #b0b8c1;`
- **Problème** : Le gris #b0b8c1 sur le fond #f4f6f8 (ligne 129) a un rapport de contraste d'environ 1,85:1, bien loin des 4,5:1 requis pour du texte courant.
- **Correction** : .pied { padding: 2rem; background: #f4f6f8; color: #4a5561; }  /* environ 7:1 sur #f4f6f8 */
- **Référence** : RGAA 3.2 / WCAG 1.4.3 Contraste minimum

### 26. 🟡 [MINEURE] Absence de lien d'évitement vers le contenu principal

- **Emplacement** : `src/App.jsx:25`

- **Extrait** : `<header className="entete">`
- **Problème** : Aucun lien « Aller au contenu » n'est placé en tête de page : un utilisateur clavier doit parcourir l'en-tête et la navigation à chaque changement de page avant d'atteindre &lt;main&gt;.
- **Correction** : &lt;a className="evitement" href="#contenu"&gt;Aller au contenu principal&lt;/a&gt; avant le header, et &lt;main id="contenu" className="container"&gt; à la ligne 39
- **Référence** : RGAA 4 12.7 / WCAG 2.4.1 Contournement de blocs


## Sécurité

### 27. 🔴 [CRITIQUE] Workflow déclenché par pull_request_target avec checkout du code de la PR et secrets FTP

- **Emplacement** : `.github/workflows/deploy.yml:4`

- **Extrait** : `pull_request_target:`
- **Problème** : Le déclencheur pull_request_target donne accès aux secrets du dépôt, et la ligne 15 checkout le head.sha de la PR : npm install (ligne 21) et npm run build (ligne 22) exécutent du code non revu, qui peut lire FTP_USER et FTP_PASSWORD (lignes 26 et 28) et les exfiltrer, ou déposer du contenu malveillant sur l'hébergement.
- **Correction** : Remplacer le déclencheur par « pull_request » (sans secrets pour les PR externes) ou ne garder que « push: branches: [main] » ; supprimer la ligne 15 « ref: ${{ github.event.pull_request.head.sha }} » et déployer uniquement sur push, avec « ref » absent (commit de main).
- **Référence** : OWASP A05:2021 Security Misconfiguration / CI/CD Top 10 CICD-SEC-4 Poisoned Pipeline Execution

### 28. 🔴 [CRITIQUE] Jeton admin codé en dur dans le bundle JS publié

- **Emplacement** : `dist/assets/index-B_TXm7Th.js:234`

- **Extrait** : `index-B_TXm7Th.js`
- **Problème** : Le bundle dist/assets/index-B_TXm7Th.js contient en clair la valeur secrète définie dans src/config.js:4 ; n'importe quel visiteur peut la lire et s'en servir pour les actions d'administration.
- **Correction** : Révoquer et régénérer le jeton admin, retirer la valeur de src/config.js:4, et faire passer l'authentification admin par une session côté API ; ne plus committer dist/.
- **Référence** : OWASP A07:2021 Identification and Authentication Failures

### 29. 🔴 [CRITIQUE] Source map publiée contenant le jeton admin et le code source

- **Emplacement** : `dist/assets/index-B_TXm7Th.js.map:1`

- **Extrait** : `index-B_TXm7Th.js.map`
- **Problème** : La source map dist/assets/index-B_TXm7Th.js.map (3,8 Mo) contient en clair la valeur secrète définie dans src/config.js:4 et expose le code source complet de l'application.
- **Correction** : Révoquer le jeton, désactiver la génération des source maps en production (build.sourcemap: false dans vite.config.js) et retirer dist/ du dépôt.
- **Référence** : OWASP A07:2021 Identification and Authentication Failures

### 30. 🔴 [CRITIQUE] Jeton admin codé en dur injecté dans le bundle client

- **Emplacement** : `src/api.js:19`

- **Extrait** : `headers: { Authorization: "Bearer " + ADMIN_TOKEN },`
- **Problème** : ADMIN_TOKEN, un JWT de compte de service au rôle admin défini en dur dans src/config.js:4, est ajouté en en-tête Bearer dans le client HTTP et se retrouve donc dans le bundle public et dans le sourcemap publié dans dist/ (activé par vite.config.js:11). Tout visiteur qui extrait ce jeton peut appeler /admin de l'API et lister ou supprimer les inscriptions, sans passer par l'interface.
- **Correction** : Retirer le jeton du front : supprimer ADMIN_TOKEN de src/config.js:4 et de cette instance, faire passer les opérations d'administration par une session utilisateur authentifiée vérifiée côté API (le jeton admin reste côté serveur), puis désactiver le sourcemap de production (build.sourcemap: false dans vite.config.js) et régénérer dist/ après rotation du jeton.
- **Référence** : OWASP A07:2021 Identification and Authentication Failures / CWE-798 Hard-coded credentials

### 31. 🔴 [CRITIQUE] Description d'événement insérée en HTML brut (XSS stockée)

- **Emplacement** : `src/components/ListeEvenements.jsx:34`

- **Extrait** : `dangerouslySetInnerHTML={{ __html: evenement.description }}`
- **Problème** : Le champ evenement.description, récupéré depuis GET /evenements (src/api.js:12 et src/components/ListeEvenements.jsx:12), est injecté tel quel dans le DOM via dangerouslySetInnerHTML sans aucun assainissement. Une description contenant une balise &lt;img onerror&gt; ou &lt;script&gt;-équivalent exécute du JavaScript dans le navigateur de chaque visiteur de l'agenda et de l'administrateur, ce qui permet de voler la session ou le jeton admin présent dans le bundle.
- **Correction** : Afficher la description en texte : &lt;div className="description"&gt;{evenement.description}&lt;/div&gt; ; si le HTML enrichi est voulu, assainir avant l'injection : &lt;div className="description" dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(evenement.description) }} /&gt;
- **Référence** : OWASP A03:2021 Injection / OWASP XSS Prevention Cheat Sheet ; CWE-79

### 32. 🔴 [CRITIQUE] Jeton JWT administrateur codé en dur dans le code source

- **Emplacement** : `src/config.js:4`

- **Extrait** : `export const ADMIN_TOKEN = "eyJh…[masqué]`
- **Problème** : La constante ADMIN_TOKEN contient un JWT de compte de service à rôle admin, versionné dans le dépôt et intégré au bundle public. Il est injecté en Bearer par src/api.js:17-20 pour lister et supprimer les inscriptions, et il est lisible dans dist/assets/index-B_TXm7Th.js.map (sourcemap commité), ce qui permet à tout visiteur d'agir en administrateur sur l'API.
- **Correction** : Supprimer la constante du fichier et ne jamais embarquer de jeton privilégié côté client : authentifier l'administrateur via une route de connexion de l'API (jeton de session court, stocké en cookie httpOnly), puis révoquer et régénérer le jeton exposé, et retirer le sourcemap de dist/ (build.sourcemap désactivé dans vite.config.js).
- **Référence** : OWASP A07:2021 Identification and Authentication Failures / CWE-798 Hard-coded Credentials

### 33. 🟠 [MAJEURE] Identifiants FTP écrits dans les logs de la CI

- **Emplacement** : `.github/workflows/deploy.yml:26`

- **Extrait** : `echo "Connexion FTP avec ${{ secrets.FTP_USER }}`
- **Problème** : La commande echo imprime l'utilisateur et le mot de passe FTP dans les journaux GitHub Actions, où ils sont consultables par toute personne ayant accès aux logs du dépôt ; le masquage automatique des secrets n'est pas garanti pour les formes transformées.
- **Correction** : Supprimer la ligne : « echo "Connexion FTP avec ..." » ; passer les secrets par la section env du step (env: FTP_USER: ${{ secrets.FTP_USER }}, FTP_PASSWORD: ${{ secrets.FTP_PASSWORD }}) et ne jamais les afficher.
- **Référence** : OWASP A09:2021 Security Logging and Monitoring Failures / CWE-532 Insertion of Sensitive Information into Log File

### 34. 🟠 [MAJEURE] Envoi FTP en clair avec mot de passe

- **Emplacement** : `.github/workflows/deploy.yml:28`

- **Extrait** : `curl -T "$f" "ftp://ftp.maison-assos.example/www/`
- **Problème** : Le protocole ftp:// transmet le nom d'utilisateur et le mot de passe en clair sur le réseau ; un intermédiaire peut les intercepter, puis modifier le site déployé.
- **Correction** : Utiliser FTPS explicite : curl -T "$f" "ftps://ftp.maison-assos.example/www/${f#dist/}" --ssl-reqd --user "$FTP_USER:$FTP_PASSWORD" --ftp-create-dirs, ou SFTP si l'hébergeur le propose.
- **Référence** : OWASP A02:2021 Cryptographic Failures / CWE-319 Cleartext Transmission of Sensitive Information

### 35. 🟠 [MAJEURE] Conteneur exécuté en root (aucune directive USER)

- **Emplacement** : `Dockerfile:1`

- **Extrait** : `FROM node:latest`
- **Problème** : Aucune directive `USER` n'est définie : le serveur de développement et tout code exécuté par npm tournent avec les droits root du conteneur, ce qui aggrave l'impact d'une compromission (écriture dans l'image, élévation vers l'hôte en cas de faille du runtime).
- **Correction** : Ajouter avant le `CMD` : `USER node`, et copier les fichiers avec `COPY --chown=node:node . .` (l'image officielle Node fournit l'utilisateur `node`).
- **Référence** : CIS Docker Benchmark 4.1 / OWASP Docker Security Cheat Sheet (Rule #2 : least privilege)

### 36. 🟠 [MAJEURE] Serveur de développement Vite exposé publiquement en production

- **Emplacement** : `Dockerfile:8`

- **Extrait** : `CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]`
- **Problème** : Le conteneur lance `vite` en mode dev sur 0.0.0.0 (avec `host: true` défini dans vite.config.js:7) : le code source non minifié et les modules du projet sont servis à tout client joignant le port 5173, et le serveur de dev n'a ni les en-têtes de durcissement ni les contrôles d'un serveur de production.
- **Correction** : Construire le bundle dans une étape dédiée (`RUN npm run build`) puis ne servir que `dist/` avec un serveur statique de production (par exemple nginx), sans `--host 0.0.0.0` ni `npm run dev`.
- **Référence** : OWASP A05:2021 Security Misconfiguration / CIS Docker Benchmark 5.x

### 37. 🟠 [MAJEURE] Dépendance axios 0.21.1 affectée par plusieurs avis haute gravité

- **Emplacement** : `package.json:13`

- **Extrait** : `"axios": "0.21.1",`
- **Problème** : La version figée 0.21.1 est touchée par GHSA-jr5f-v2jv-69x6 (SSRF et fuite d'identifiants via URL absolue, versions &lt;0.30.0), GHSA-cph5-m8f7-6c5x (ReDoS, &lt;0.21.2) et plusieurs avis de pollution de prototype et d'injection d'en-têtes (versions &lt;=0.31.0). Comme le front envoie ses requêtes API via axios, un en-tête d'autorisation peut fuir vers une URL absolue non prévue.
- **Correction** : Remplacer "axios": "0.21.1" par une version non visée par GHSA-jr5f-v2jv-69x6 et GHSA-pmwg-cvhr-8vh7 (au-delà de 0.31.0), puis régénérer package-lock.json et relancer npm audit.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components

### 38. 🟠 [MAJEURE] Dépendance lodash 4.17.20 affectée par une injection de commande et une injection de code

- **Emplacement** : `package.json:17`

- **Extrait** : `"lodash": "4.17.20",`
- **Problème** : La version 4.17.20 est touchée par GHSA-35jh-r3h4-6jhm (injection de commande, &lt;4.17.21), GHSA-r5fr-rjxr-66jc (injection de code via _.template, &lt;=4.17.23), ainsi que par deux avis modérés (ReDoS et pollution de prototype dans _.unset/_.omit).
- **Correction** : Remplacer "lodash": "4.17.20" par une version supérieure à 4.17.23 (non visée par GHSA-r5fr-rjxr-66jc), puis régénérer package-lock.json.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components

### 39. 🟠 [MAJEURE] Dépendance moment 2.29.1 affectée par un path traversal et un ReDoS

- **Emplacement** : `package.json:18`

- **Extrait** : `"moment": "2.29.1",`
- **Problème** : La version 2.29.1 est touchée par GHSA-8hfj-j24r-96c4 (path traversal dans moment.locale, &lt;2.29.2) et GHSA-wc69-rhjr-hc9g (complexité de regex, &gt;=2.18.0 &lt;2.29.4), ce qui expose le code appelant à une lecture de chemins arbitraires et à un déni de service.
- **Correction** : Remplacer "moment": "2.29.1" par "moment": "2.29.4", puis régénérer package-lock.json.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components

### 40. 🟠 [MAJEURE] Vite 5.4.11 affecté par des contournements de server.fs.deny sur le serveur de développement

- **Emplacement** : `package.json:25`

- **Extrait** : `"vite": "5.4.11"`
- **Problème** : La version 5.4.11 est touchée par plusieurs avis modérés (GHSA-vg6x-rcgg-rjx6, GHSA-x574-m823-4x7w, GHSA-356w-63v5-8wf4, GHSA-859w-5945-r5v3, GHSA-xcj6-pq6g-qj4x) permettant de lire des fichiers hors de la liste de restriction du serveur. Le Dockerfile du dépôt lance ce serveur de développement, donc ces contournements deviennent accessibles au réseau.
- **Correction** : Remplacer "vite": "5.4.11" par une version supérieure à 5.4.18 (non visée par GHSA-859w-5945-r5v3), puis régénérer package-lock.json ; ne pas exposer le serveur de développement dans l'image de production.
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components

### 41. 🟠 [MAJEURE] Accès à l'espace d'administration décidé par un rôle lu dans le localStorage

- **Emplacement** : `src/App.jsx:30`

- **Extrait** : `{utilisateur && utilisateur.role === "admin" && (`
- **Problème** : Le rôle est lu depuis localStorage (src/App.jsx:16, alimenté par src/components/Connexion.jsx:13-14) et sert seul à afficher l'onglet Administration puis à rendre &lt;Administration /&gt; (src/App.jsx:48). Un utilisateur peut modifier localStorage pour se donner role « admin » et afficher l'interface d'administration, la garde étant entièrement côté navigateur.
- **Correction** : Ne pas dériver le rôle du stockage local : récupérer le profil auprès de l'API avec le jeton (par exemple GET /v1/auth/moi) et n'afficher l'onglet qu'à partir de cette réponse, par exemple `{utilisateur?.role === "admin" && (` après `setUtilisateur(profilRenvoyeParApi)`. L'API doit en plus contrôler le rôle sur chaque route d'administration.
- **Référence** : OWASP A01:2021 Broken Access Control / OWASP ASVS V4.1 (contrôle d'accès appliqué côté serveur)

### 42. 🟠 [MAJEURE] Jetons envoyés vers une API en http clair

- **Emplacement** : `src/api.js:4`

- **Extrait** : `const api = axios.create({ baseURL: API_URL });`
- **Problème** : L'API est appelée à l'adresse http://api.maison-assos.example/v1 (URL définie dans src/config.js via API_URL) : les en-têtes Authorization Bearer, y compris le jeton admin et le jeton utilisateur, transitent donc en clair et peuvent être interceptés ou modifiés sur le réseau.
- **Correction** : Passer l'URL de l'API en https dans src/config.js (API_URL = "https://api.maison-assos.example/v1") et imposer HTTPS côté serveur avec redirection et HSTS.
- **Référence** : OWASP A02:2021 Cryptographic Failures / CWE-319 Cleartext Transmission of Sensitive Information

### 43. 🟠 [MAJEURE] Réponses API entières journalisées dans la console

- **Emplacement** : `src/api.js:13`

- **Extrait** : `console.log("API", reponse.config.url, reponse.data);`
- **Problème** : Chaque réponse de l'API est écrite dans la console du navigateur, y compris data.jeton renvoyé par /auth/connexion et les données personnelles des inscrits. Ces informations sont visibles par quiconque ouvre les outils de développement ou par tout script tiers de la page.
- **Correction** : Supprimer la ligne de journalisation : `return reponse;` sans console.log, ou ne journaliser que l'URL et le statut en retirant reponse.data.
- **Référence** : OWASP A09:2021 Security Logging and Monitoring Failures / CWE-532 Insertion of sensitive information into log file

### 44. 🟠 [MAJEURE] Jeton d'authentification stocké dans localStorage

- **Emplacement** : `src/components/Connexion.jsx:13`

- **Extrait** : `localStorage.setItem("jeton", data.jeton);`
- **Problème** : Le jeton d'accès renvoyé par l'API est écrit dans localStorage, où tout script s'exécutant sur la page peut le lire (XSS, scripts tiers Google Analytics, Hotjar et Facebook chargés depuis index.html). Il reste en clair dans le navigateur et est réutilisable par un tiers tant qu'il n'expire pas.
- **Correction** : Ne pas exposer le jeton au JavaScript : faire poser le jeton par l'API en cookie `Set-Cookie: jeton=...; HttpOnly; Secure; SameSite=Strict`, supprimer la ligne 13 (`localStorage.setItem("jeton", data.jeton);`) et envoyer les requêtes avec `api.post("/auth/connexion", { email, motDePasse }, { withCredentials: true })` ; le front ne garde que `utilisateur` pour l'affichage.
- **Référence** : OWASP ASVS 4.0 V3.4 (cookies de session HttpOnly/Secure/SameSite) / OWASP HTML5 Security Cheat Sheet (stockage local) / OWASP A07:2021 Identification and Authentication Failures

### 45. 🟠 [MAJEURE] API d'administration appelée en HTTP non chiffré

- **Emplacement** : `src/config.js:1`

- **Extrait** : `export const API_URL = "http://api.maison-assos.example/v1";`
- **Problème** : L'URL de l'API est en http://, donc les requêtes admin, y compris l'en-tête Authorization contenant le jeton, circulent en clair sur le réseau et peuvent être lues ou modifiées par un intermédiaire. Cette valeur est utilisée par src/api.js:17-20 pour les appels admin.
- **Correction** : export const API_URL = "https://api.maison-assos.example/v1";
- **Référence** : OWASP A02:2021 Cryptographic Failures / RGESN 4.x

### 46. 🟠 [MAJEURE] Serveur de développement Vite exposé sur toutes les interfaces réseau

- **Emplacement** : `vite.config.js:7`

- **Extrait** : `host: true,`
- **Problème** : `host: true` fait écouter le serveur de développement Vite sur 0.0.0.0, donc accessible depuis le réseau. Ce serveur sert le code non minifié et les modules sources, et il est lancé en production via le Dockerfile du dépôt.
- **Correction** : Ne pas lancer le serveur de développement en production : servir le build statique (`vite build` puis un serveur HTTP statique), et limiter l'écoute du serveur de dev à `host: "127.0.0.1"` hors conteneur.
- **Référence** : OWASP A05:2021 Security Misconfiguration

### 47. 🟠 [MAJEURE] Source maps publiées en production alors que le bundle contient un jeton admin en dur

- **Emplacement** : `vite.config.js:11`

- **Extrait** : `sourcemap: true,`
- **Problème** : Avec `sourcemap: true`, Vite génère des fichiers .map qui reconstituent le code source original, et le sourcemap est commité dans dist/ et publié avec le site. Le jeton admin codé en dur dans le code source devient ainsi lisible en clair par tout visiteur, ce qui permet d'accéder à l'espace d'administration de l'API.
- **Correction** : sourcemap: false,  // puis retirer dist/**/*.map du dépôt et de l'hébergement, révoquer le jeton admin exposé et le charger depuis une variable d'environnement côté serveur
- **Référence** : OWASP A05:2021 Security Misconfiguration / OWASP A02:2021 Cryptographic Failures (exposition de secrets)

### 48. 🟡 [MINEURE] Aucun bloc permissions : le GITHUB_TOKEN garde des droits étendus

- **Emplacement** : `.github/workflows/deploy.yml:10`

- **Extrait** : `build-deploy:`
- **Problème** : Sans bloc permissions, le jeton GITHUB_TOKEN du job reçoit les droits par défaut du dépôt (souvent en écriture) ; un script compromis du build peut modifier le dépôt ou ses releases.
- **Correction** : Ajouter au niveau du workflow : « permissions:\n  contents: read » sous la ligne 2.
- **Référence** : OWASP CI/CD Top 10 CICD-SEC-2 Inadequate Identity and Access Management

### 49. 🟡 [MINEURE] Actions tierces non épinglées par SHA de commit

- **Emplacement** : `.github/workflows/deploy.yml:13`

- **Extrait** : `uses: actions/checkout@v3`
- **Problème** : actions/checkout@v3 et actions/setup-node@v3 (ligne 17) pointent vers un tag mutable : une modification de ce tag par le mainteneur de l'action change le code exécuté avec les secrets de déploiement.
- **Correction** : Épingler par SHA complet, par exemple « uses: actions/checkout@&lt;sha-complet-v3-ou-plus-récent&gt; # v3 », et faire de même pour setup-node.
- **Référence** : OWASP CI/CD Top 10 CICD-SEC-3 Dependency Chain Abuse / SLSA

### 50. 🟡 [MINEURE] Node 18 utilisé en CI alors que le runtime est en fin de vie

- **Emplacement** : `.github/workflows/deploy.yml:19`

- **Extrait** : `node-version: 18`
- **Problème** : Node 18 n'est plus maintenu depuis avril 2025 : la CI exécute npm install et le build avec un runtime qui ne reçoit plus de correctifs de sécurité.
- **Correction** : Passer à une version maintenue : « node-version: 22 » (ou la version LTS active en 2026).
- **Référence** : OWASP A06:2021 Vulnerable and Outdated Components

### 51. 🟡 [MINEURE] Image de base Node non épinglée (tag latest)

- **Emplacement** : `Dockerfile:1`

- **Extrait** : `FROM node:latest`
- **Problème** : Le tag `latest` change sans prévenir à chaque publication : deux builds successifs peuvent embarquer des versions de Node et d'OS différentes, et une image compromise sous ce tag est reprise automatiquement au build suivant.
- **Correction** : Remplacer par une version LTS précise, par exemple `FROM node:<version-LTS-épinglée>-slim`, et épingler le digest : `FROM node:<version-LTS-épinglée>-slim@sha256:<digest>`.
- **Référence** : OWASP Docker Security Cheat Sheet / CIS Docker Benchmark 4.7

### 52. 🟡 [MINEURE] Aucune politique CSP déclarée dans la page

- **Emplacement** : `index.html:4`

- **Extrait** : `<meta charset="UTF-8" />`
- **Problème** : index.html ne déclare aucune Content-Security-Policy, alors que la page charge des scripts de quatre domaines tiers (googletagmanager, hotjar, facebook) et sert un espace d'administration. Sans CSP, une injection de script éventuelle n'est pas bornée à des sources connues.
- **Correction** : Ajouter dans &lt;head&gt; une balise &lt;meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' https://www.googletagmanager.com https://static.hotjar.example https://connect.facebook.net; style-src 'self' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; connect-src 'self' http://api.maison-assos.example" /&gt; (ou la configurer en en-tête HTTP côté hébergement).
- **Référence** : OWASP A05:2021 Security Misconfiguration / OWASP Cheat Sheet HTTP Headers (CSP)


## Green IT

### 53. 🔴 [CRITIQUE] GET /evenements relancé à chaque rendu (boucle infinie)

- **Emplacement** : `src/components/ListeEvenements.jsx:11`

- **Extrait** : `useEffect(() => {`
- **Problème** : L'effet n'a pas de tableau de dépendances, donc il s'exécute après chaque rendu. Or chaque réponse appelle setEvenements avec un nouveau tableau (ligne 12), ce qui provoque un nouveau rendu, puis un nouvel appel : la liste est requêtée en boucle sans fin tant que le composant est monté.
- **Correction** : useEffect(() =&gt; {
  api.get("/evenements").then((reponse) =&gt; setEvenements(reponse.data));
  }, []);
- **Référence** : RGESN / CNUMR BP : limiter les requêtes réseau au nécessaire

### 54. 🟠 [MAJEURE] dist/ versionné : artefacts de build et source map commités

- **Emplacement** : `.gitignore:1`

- **Extrait** : `node_modules/`
- **Problème** : Le .gitignore ne contient que node_modules/ et .DS_Store, donc dist/ est versionné : le bundle, la source map de 3,8 Mo, trois bandeaux PNG de 3,1 à 3,8 Mo (dist/img/) et des polices en double format (ttf et woff2) sont dans le dépôt alors que la CI reconstruit le front à chaque déploiement.
- **Correction** : Ajouter `dist/` à .gitignore puis exécuter `git rm -r --cached dist/` pour retirer les artefacts de l'index.
- **Référence** : RGESN 4.x / CNUMR BP (artefacts de build versionnés)

### 55. 🟠 [MAJEURE] Image de base node:latest complète au lieu d'une variante -alpine ou -slim

- **Emplacement** : `Dockerfile:1`

- **Extrait** : `FROM node:latest`
- **Problème** : L'image `node:latest` est la variante Debian complète (plus d'un gigaoctet), tirée à chaque build sans version figée. Elle alourdit le téléchargement, le stockage et le temps de build en CI pour un simple serveur de développement.
- **Correction** : FROM node:22-alpine
- **Référence** : RGESN 6.x / CNUMR BP sobriété des serveurs et conteneurs

### 56. 🟠 [MAJEURE] Bundle JS unique de 950 Ko sans découpage

- **Emplacement** : `dist/assets/index-B_TXm7Th.js:1`

- **Extrait** : `index-B_TXm7Th.js`
- **Problème** : Le fichier dist/assets/index-B_TXm7Th.js pèse 949,9 Ko en un seul bloc, incluant Chart.js réservé aux pages statistiques et l'espace d'administration, chargés même sur l'agenda public.
- **Correction** : Charger src/components/Graphique.jsx et src/components/Administration.jsx en import dynamique (`React.lazy(() => import('./components/Graphique.jsx'))`) et configurer build.rollupOptions.output.manualChunks dans vite.config.js.
- **Référence** : RGESN 4.x / CNUMR BP (découpage du code)

### 57. 🟠 [MAJEURE] Feuille CSS générée de 335 Ko sans découpage

- **Emplacement** : `dist/assets/index-DgmLivYl.css:1`

- **Extrait** : `index-DgmLivYl.css`
- **Problème** : La feuille dist/assets/index-DgmLivYl.css pèse 335,1 Ko, au-delà du seuil de 300 Ko, et embarque l'intégralité de Bootstrap et de Font Awesome alors que l'application n'en utilise qu'une partie.
- **Correction** : Importer uniquement les composants Bootstrap utilisés (imports SCSS ciblés) et les icônes Font Awesome employées, puis mesurer à nouveau le poids du build.
- **Référence** : RGESN 4.x / CNUMR BP (CSS et polices)

### 58. 🟠 [MAJEURE] Script Google Analytics bloquant dans le head, sans async ni defer

- **Emplacement** : `index.html:8`

- **Extrait** : `<script src="https://www.googletagmanager.com/gtag/js`
- **Problème** : Le script gtag.js est chargé de façon synchrone dans &lt;head&gt; : le parseur HTML attend son téléchargement avant d'afficher l'agenda, sur toutes les pages de la SPA. Ce traceur tiers ralentit donc le premier affichage pour chaque visiteur.
- **Correction** : &lt;script async src="https://www.googletagmanager.com/gtag/js?id=G-4KD82LQZ1M"&gt;&lt;/script&gt; (ou le retirer du head si les statistiques de visite ne sont pas exploitées)
- **Référence** : RGESN / CNUMR BP : scripts tiers et ressources bloquantes

### 59. 🟠 [MAJEURE] Script Hotjar bloquant dans le head, sans async ni defer

- **Emplacement** : `index.html:9`

- **Extrait** : `<script src="https://static.hotjar.example/c/hotjar-3812044.js`
- **Problème** : Hotjar est chargé de façon synchrone dans &lt;head&gt; sur toutes les pages : le rendu est retardé par un outil tiers d'enregistrement de sessions, et il s'exécute pour chaque visite de l'agenda et de l'espace d'administration.
- **Correction** : &lt;script defer src="https://static.hotjar.example/c/hotjar-3812044.js?sv=6"&gt;&lt;/script&gt;, ou ne charger Hotjar que sur les pages où il est exploité
- **Référence** : RGESN / CNUMR BP : scripts tiers et ressources bloquantes

### 60. 🟠 [MAJEURE] Pixel Facebook bloquant dans le head, en troisième traceur tiers

- **Emplacement** : `index.html:10`

- **Extrait** : `<script src="https://connect.facebook.net/fr_FR/fbevents.js"></script>`
- **Problème** : Le SDK fbevents.js est chargé de façon synchrone dans &lt;head&gt;, en plus de Google Analytics et Hotjar : trois traceurs tiers bloquent le premier rendu de chaque page, et le pixel Facebook s'ajoute à un outil d'analyse déjà présent.
- **Correction** : &lt;script defer src="https://connect.facebook.net/fr_FR/fbevents.js"&gt;&lt;/script&gt;, ou supprimer le pixel s'il n'alimente aucune campagne
- **Référence** : RGESN / CNUMR BP : scripts tiers superflus et ressources bloquantes

### 61. 🟠 [MAJEURE] jQuery embarqué pour un seul usage dans une application React

- **Emplacement** : `package.json:16`
- **Même défaut, vu aussi depuis** : `src/App.jsx:2`
- **Extrait** : `"jquery": "3.6.0"`
- **Problème** : jQuery 3.6.0 ajoute une bibliothèque complète au bundle pour un seul usage dans src/App.jsx:2, alors que React et le DOM natif suffisent.
- **Correction** : Retirer jquery du manifeste et remplacer l'usage de src/App.jsx:2 par document.querySelector ou par l'état React.
- **Référence** : RGESN 4.x / CNUMR BP (dépendances lourdes pour un usage minime)

### 62. 🟠 [MAJEURE] Bandeau PNG de 3,8 Mo servi sur la page d'accueil

- **Emplacement** : `public/img/bandeau-2.png:1`
- **Même défaut, vu aussi depuis** : `src/components/Bandeau.jsx:5`
- **Extrait** : `bandeau-2.png`
- **Problème** : L'image public/img/bandeau-2.png pèse 3,8 Mo pour 1920×800 px en PNG et est chargée par src/components/Bandeau.jsx:5. Le téléchargement est massif à chaque chargement du bandeau.
- **Correction** : Convertir l'image en WebP (qualité 75-80), la redimensionner à 1200 px de large (viser moins de 300 Ko) et mettre à jour la référence dans src/components/Bandeau.jsx:5.
- **Référence** : RGESN 4.x / CNUMR BP (images : format et poids)

### 63. 🟠 [MAJEURE] Bandeau PNG de 3,8 Mo servi sur la page d'accueil

- **Emplacement** : `public/img/bandeau-3.png:1`
- **Même défaut, vu aussi depuis** : `src/components/Bandeau.jsx:6`
- **Extrait** : `bandeau-3.png`
- **Problème** : L'image public/img/bandeau-3.png pèse 3,8 Mo pour 1920×800 px en PNG et est chargée par src/components/Bandeau.jsx:6. Le téléchargement est massif à chaque chargement du bandeau.
- **Correction** : Convertir l'image en WebP (qualité 75-80), la redimensionner à 1200 px de large (viser moins de 300 Ko) et mettre à jour la référence dans src/components/Bandeau.jsx:6.
- **Référence** : RGESN 4.x / CNUMR BP (images : format et poids)

### 64. 🟠 [MAJEURE] Bibliothèque moment chargée pour une seule configuration de locale

- **Emplacement** : `src/App.jsx:3`
- **Même défaut, vu aussi depuis** : `src/components/ListeEvenements.jsx:3` · `src/main.jsx:6`
- **Extrait** : `import moment from "moment";`
- **Problème** : Dans ce fichier, `moment` ne sert qu'à `moment.locale("fr")` (ligne 12) : aucune date n'est formatée ici, mais la bibliothèque entière est importée dans le point d'entrée de l'application. Moment est une dépendance lourde et dépréciée pour un usage minime.
- **Correction** : Supprimer `import moment from "moment";` (ligne 3) et `moment.locale("fr");` (ligne 12), puis formater les dates avec l'API native `new Intl.DateTimeFormat("fr-FR", { dateStyle: "long" }).format(date)`.
- **Référence** : RGESN / CNUMR BP : limiter les bibliothèques JavaScript superflues (écoconception)

### 65. 🟠 [MAJEURE] Composant de statistiques (Chart.js) importé statiquement dans le composant racine

- **Emplacement** : `src/App.jsx:7`

- **Extrait** : `import Graphique from "./components/Graphique";`
- **Problème** : `Graphique` n'est rendu que lorsque `vue === "stats"` (ligne 47), mais son import statique l'intègre au bundle initial servi à tous les visiteurs, y compris ceux qui ne consultent que l'agenda.
- **Correction** : Remplacer l'import par `const Graphique = React.lazy(() => import("./components/Graphique"));` et encadrer le rendu ligne 47 d'un `<Suspense fallback={null}>`.
- **Référence** : RGESN / CNUMR BP : chargement différé des composants non essentiels au premier affichage

### 66. 🟠 [MAJEURE] Visuels du bandeau livrés en PNG lourds au lieu de WebP ou AVIF

- **Emplacement** : `src/components/Bandeau.jsx:4`
- **Même défaut, vu aussi depuis** : `dist/img/bandeau-1.png` (3.1 Mo) · `public/img/bandeau-1.png` (3.1 Mo, 1920×800)
- **Extrait** : `{ src: "/img/bandeau-1.png", texte: "Forum des associations`
- **Problème** : Les trois visuels référencés aux lignes 4, 5 et 6 sont des PNG de 3,1 à 3,8 Mo chacun, format peu adapté à des photos ou visuels larges ; une version WebP ou AVIF, nettement plus légère, n'est pas proposée.
- **Correction** : Convertir /img/bandeau-1.png, bandeau-2.png et bandeau-3.png en WebP (ou AVIF) et référencer ces fichiers, par exemple src: "/img/bandeau-1.webp".
- **Référence** : RGESN / CNUMR BP (images : formats modernes et poids réduit)

### 67. 🟠 [MAJEURE] Trois PNG de plusieurs Mo chargés dès le montage du bandeau

- **Emplacement** : `src/components/Bandeau.jsx:19`

- **Extrait** : `{IMAGES.map((image, i) => (`
- **Problème** : Les trois images sont rendues dans le DOM sans loading="lazy" et seule l'une d'elles est visible à la fois, mais le navigateur télécharge les trois fichiers (environ 10,7 Mo au total, cités dans l'inventaire des assets : /img/bandeau-1.png à /img/bandeau-3.png, lignes 4 à 6) à chaque chargement de la page qui affiche le bandeau.
- **Correction** : Ne rendre que l'image courante : {(() =&gt; { const image = IMAGES[courant]; return &lt;img key={image.src} src={image.src} className="visible" /&gt;; })()} ; à défaut, ajouter loading={i === courant ? "eager" : "lazy"} sur la balise img de la ligne 20.
- **Référence** : RGESN / CNUMR BP (médias : chargement différé des images hors écran)

### 68. 🟠 [MAJEURE] Polling de la fréquentation toutes les 5 secondes, même onglet masqué

- **Emplacement** : `src/components/Graphique.jsx:16`

- **Extrait** : `const minuteur = setInterval(charger, RAFRAICHISSEMENT_MS);`
- **Problème** : Le composant relance GET /stats/frequentation toutes les RAFRAICHISSEMENT_MS (valeur de 5000 ms définie dans src/config.js:8) tant que la page est montée, sans pause quand l'onglet est caché. Des statistiques de fréquentation changent rarement, donc la plupart de ces requêtes et de ces rendus de Chart.js sont inutiles et consomment réseau et batterie.
- **Correction** : Supprimer le minuteur et ne charger qu'au montage et au changement de période : remplacer les lignes 15-17 par `charger();` puis `return undefined;` (ou retirer `RAFRAICHISSEMENT_MS` de l'import si la mise à jour périodique n'est pas voulue).
- **Référence** : RGESN 4.x / CNUMR BP (limiter les requêtes réseau répétées et le polling)

### 69. 🟠 [MAJEURE] Bibliothèque lodash entière importée pour trois fonctions

- **Emplacement** : `src/components/ListeEvenements.jsx:2`

- **Extrait** : `import _ from "lodash";`
- **Problème** : Seules _.filter, _.orderBy et _.xor sont utilisées dans ce fichier, mais la bibliothèque complète est chargée dans le bundle de la page agenda.
- **Correction** : Remplacer par des méthodes natives : const visibles = evenements.filter((e) =&gt; !categorie || e.categorie === categorie).sort((a, b) =&gt; a.date.localeCompare(b.date)); et basculerFavori : setFavoris(favoris.includes(id) ? favoris.filter((f) =&gt; f !== id) : [...favoris, id]);
- **Référence** : RGESN / CNUMR BP : dépendances JavaScript légères

### 70. 🟡 [MINEURE] Build et déploiement relancés à chaque commit de chaque pull request

- **Emplacement** : `.github/workflows/deploy.yml:4`

- **Extrait** : `pull_request_target:`
- **Problème** : Le déclencheur `pull_request_target` lance à chaque événement de PR (ouverture, push de commit) un build complet et un envoi FTP de tout `dist/`, en plus du run sur `push` vers main. Les commits intermédiaires consomment des minutes de CI et des transferts inutiles.
- **Correction** : Restreindre le job de déploiement au seul événement `push` sur main (par exemple `if: github.event_name == 'push'` sur le job `build-deploy`, ligne 10), ou ne garder que le build pour les PR sans étape d'envoi.
- **Référence** : RGESN / CNUMR BP (CI : éviter les exécutions et déploiements inutiles)

### 71. 🟡 [MINEURE] Dépendances réinstallées intégralement à chaque build, sans cache

- **Emplacement** : `.github/workflows/deploy.yml:21`

- **Extrait** : `- run: npm install`
- **Problème** : Le job utilise `npm install` sans cache : `actions/setup-node` (lignes 17-19) n'active pas `cache: npm`, donc chaque exécution télécharge et résout toutes les dépendances depuis le registre. `npm install` peut aussi modifier le lockfile au lieu de respecter strictement la version figée.
- **Correction** : Ajouter `cache: npm` sous `with:` de `actions/setup-node@v3` (lignes 17-19) et remplacer la ligne 21 par `- run: npm ci`.
- **Référence** : RGESN / CNUMR BP (CI : réduire les ressources consommées, mise en cache des dépendances)

### 72. 🟡 [MINEURE] Chaque fichier du build est renvoyé en entier à chaque déploiement

- **Emplacement** : `.github/workflows/deploy.yml:27`

- **Extrait** : `for f in $(find dist -type f); do`
- **Problème** : La boucle lance un `curl` par fichier, donc une nouvelle connexion FTP par fichier, et renvoie l'intégralité de `dist/` (fichiers inchangés compris) à chaque exécution. Le transfert et le temps de connexion sont donc répétés inutilement.
- **Correction** : Utiliser un outil de synchronisation incrémentale sur une seule connexion (par exemple `lftp -e "mirror -R --only-newer dist/ www/; quit"`) à la place de la boucle `for f in $(find dist -type f)` (ligne 27-29).
- **Référence** : RGESN / CNUMR BP (sobriété des transferts et des traitements côté serveur et CI)

### 73. 🟡 [MINEURE] Couche d'installation des dépendances invalidée à chaque modification du code

- **Emplacement** : `Dockerfile:4`

- **Extrait** : `RUN npm install`
- **Problème** : Avec `COPY . .` (ligne 4) placé avant `npm install`, toute modification d'un fichier source invalide le cache de couche et refait l'installation complète des dépendances à chaque build. Copier d'abord les manifestes permet de réutiliser cette couche.
- **Correction** : COPY package*.json ./ puis RUN npm ci, et placer COPY . . après cette étape
- **Référence** : RGESN 6.x / CNUMR BP build et CI sans cache

### 74. 🟡 [MINEURE] Trois familles de polices et neuf graisses de Poppins chargées en feuille bloquante

- **Emplacement** : `index.html:7`

- **Extrait** : `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Poppins`
- **Problème** : La feuille Google Fonts demande Poppins en neuf graisses (100 à 900), Merriweather en quatre et Caveat, depuis une feuille externe bloquant le rendu de la page. Chaque graisse supplémentaire ajoute des octets téléchargés et des requêtes inutiles pour tous les visiteurs, y compris sur les pages qui n'en utilisent pas.
- **Correction** : Ne demander que les graisses réellement utilisées, par exemple : &lt;link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&amp;family=Merriweather:wght@400;700&amp;family=Caveat&amp;display=swap" /&gt;
- **Référence** : RGESN / CNUMR BP : limiter les polices web et leurs graisses au strict nécessaire

### 75. 🟡 [MINEURE] Espace d'administration importé statiquement alors qu'il n'est rendu que dans une vue

- **Emplacement** : `src/App.jsx:9`

- **Extrait** : `import Administration from "./components/Administration";`
- **Problème** : `Administration` n'est rendu que si `vue === "admin"` (ligne 48) et seulement pour un compte admin, mais il est inclus dans le bundle initial de tous les visiteurs.
- **Correction** : Remplacer l'import par `const Administration = React.lazy(() => import("./components/Administration"));` et entourer le rendu ligne 48 d'un `<Suspense fallback={null}>`.
- **Référence** : RGESN / CNUMR BP : chargement différé des composants non essentiels au premier affichage

### 76. 🟡 [MINEURE] Enregistrement de tous les composants Chart.js pour un seul graphique en barres

- **Emplacement** : `src/components/Graphique.jsx:7`

- **Extrait** : `Chart.register(...registerables);`
- **Problème** : `registerables` embarque tous les contrôleurs, échelles et éléments de Chart.js alors que ce fichier n'affiche qu'un graphique `Bar` ; le tree-shaking de la bibliothèque est perdu et le bundle servi à chaque visiteur de la page statistiques est plus lourd que nécessaire.
- **Correction** : Importer et enregistrer uniquement ce qui est utilisé : `import { Chart, BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend } from "chart.js";` puis `Chart.register(BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend);`
- **Référence** : RGESN 4.x / CNUMR BP (bibliothèque chargée pour un usage minime, tree-shaking)

### 77. 🟡 [MINEURE] Clé de liste basée sur l'index d'une liste filtrée et triée

- **Emplacement** : `src/components/ListeEvenements.jsx:28`

- **Extrait** : `<article key={index} className="carte-evenement">`
- **Problème** : La liste visible change selon la catégorie et l'ordre de date ; avec key={index}, React réutilise à tort les nœuds DOM des cartes et refait des rendus inutiles.
- **Correction** : &lt;article key={evenement.id} className="carte-evenement"&gt;
- **Référence** : RGESN / CNUMR BP : limiter les rendus inutiles

### 78. 🟡 [MINEURE] Feuille Bootstrap complète importée sur tout le site

- **Emplacement** : `src/main.jsx:3`

- **Extrait** : `import "bootstrap/dist/css/bootstrap.css";`
- **Problème** : L'import par effet de bord charge l'intégralité de Bootstrap CSS dans le point d'entrée, donc sur chaque page, alors que seules quelques classes sont probablement utilisées. Le navigateur télécharge et analyse une feuille de style entière pour un usage partiel.
- **Correction** : Importer seulement les composants utilisés, par exemple via une feuille Sass personnalisée (`@import "bootstrap/scss/grid";`, `@import "bootstrap/scss/buttons";`) ou un outil de purge CSS (PurgeCSS) dans le build Vite.
- **Référence** : RGESN – CNUMR BP : limiter le CSS chargé au strict nécessaire

### 79. 🟡 [MINEURE] JavaScript complet de Bootstrap (et Popper) chargé au démarrage

- **Emplacement** : `src/main.jsx:4`

- **Extrait** : `import "bootstrap";`
- **Problème** : Cet import par effet de bord embarque tout le bundle JavaScript de Bootstrap, y compris Popper, dans le chargement initial de chaque page. Si aucun composant JS de Bootstrap (modale, dropdown, collapse, tooltip) n'est utilisé dans le code de l'application, ce téléchargement et cette exécution sont inutiles.
- **Correction** : Supprimer la ligne si aucun composant JS n'est utilisé ; sinon n'importer que le composant réellement employé, par exemple `import { Modal } from "bootstrap";` puis l'initialiser seulement dans la vue qui l'affiche.
- **Référence** : RGESN – CNUMR BP : éviter les bibliothèques chargées pour un usage minime

### 80. 🟡 [MINEURE] Feuille Font Awesome complète (toutes familles) importée au démarrage

- **Emplacement** : `src/main.jsx:5`

- **Extrait** : `import "@fortawesome/fontawesome-free/css/all.css";`
- **Problème** : Le fichier all.css déclare l'ensemble des styles des familles solid, regular et brands pour toute l'application, alors que quelques icônes suffisent probablement. La feuille complète est donc chargée et analysée sur chaque page pour un petit nombre d'icônes.
- **Correction** : Importer uniquement les familles utilisées, par exemple `import "@fortawesome/fontawesome-free/css/fontawesome.css";` et `import "@fortawesome/fontawesome-free/css/solid.css";`, ou utiliser un import SVG/JS limité aux icônes employées.
- **Référence** : RGESN – CNUMR BP : limiter les bibliothèques d'icônes à celles utilisées

### 81. 🟡 [MINEURE] Troisième famille de police web pour un seul texte décoratif

- **Emplacement** : `src/styles/app.css:69`

- **Extrait** : `font-family: "Caveat", cursive;`
- **Problème** : La police « Caveat » est déclarée uniquement pour `.bandeau-texte`, alors que le fichier utilise déjà « Poppins » (ligne 7) et « Merriweather » (ligne 11). Cette famille supplémentaire ajoute un fichier de police à télécharger pour un seul libellé décoratif.
- **Correction** : Supprimer la famille « Caveat » et utiliser `font-family: "Merriweather", serif;` (déjà chargée) pour `.bandeau-texte`, ou ne charger la graisse de « Caveat » que si elle est réellement affichée.
- **Référence** : RGESN 4.x / CNUMR BP (polices web : limiter le nombre de familles et de graisses)

### 82. 🟡 [MINEURE] Animation infinie permanente sur l'icône de bouton

- **Emplacement** : `src/styles/app.css:115`

- **Extrait** : `animation: pulsation 1.5s infinite;`
- **Problème** : La classe `.bouton-icone` lance en boucle infinie l'animation `pulsation` (transform sur 1,5 s), qui force un recalcul de rendu en continu tant que l'élément est affiché. Le gain énergétique est faible, mais l'animation n'a pas de fonction utilisateur démontrée dans ce fichier.
- **Correction** : Limiter l'animation à un état utile, par exemple `animation: pulsation 1.5s 3;` (trois itérations), ou la déclencher seulement sur un état actif via une classe dédiée, et la couper avec `@media (prefers-reduced-motion: reduce) { .bouton-icone { animation: none; } }`.
- **Référence** : RGESN 4.x / CNUMR BP (animations CSS et consommation du processeur)

### 83. 🟡 [MINEURE] Seuil d'alerte de taille des chunks relevé à 5000 Ko, masquant le bundle trop lourd

- **Emplacement** : `vite.config.js:12`

- **Extrait** : `chunkSizeWarningLimit: 5000,`
- **Problème** : Le seuil par défaut de Vite (500 Ko) est remonté à 5000 Ko, ce qui supprime l'avertissement de build sur le bundle JavaScript unique de l'application, pourtant chargé en entier à chaque visite. Le signal qui devrait pousser à découper le code (chargement différé des vues agenda, statistiques et administration) est ainsi désactivé.
- **Correction** : Supprimer la ligne 12 (retour au seuil par défaut) et charger les vues lourdes à la demande : `const Statistiques = React.lazy(() => import("./pages/Statistiques.jsx"));`
- **Référence** : RGESN 4.x / CNUMR BP (allègement du JavaScript chargé à chaque page)

## Méthode et sobriété

- Fichiers inventoriés : 39 ; lus ligne à ligne par les agents : 19 ; exclus (binaires, générés, lockfiles) : 20.
- Modèles : détection `haiku`, cartographe `haiku`, vérification `sonnet` (via Claude Code headless).
- Prompts : versionnés dans le dossier `prompts/` du dépôt de l'agent (cartographe ; détection = règles communes et pièges + checklist de l'axe ; structure ; vérificateur).
- Appels au modèle : 68 (+ 0 servis par le cache), tokens : [masqué] en entrée / 130412 en sortie, coût estimé : 0.4324 $.
- Durée totale : 214.3 s.
- Doublons inter-fichiers fusionnés par le code (même défaut vu depuis un asset et depuis la ligne qui le cite, ou depuis le manifeste et l'import d'une dépendance) : 4.
- Constats candidats écartés par le vérificateur (faux positifs probables, doublons) : 8.
- Dépendances : npm audit --package-lock-only (base GitHub Advisory) sur `package.json` (lockfile résolu pour l'audit) : 4 dépendance(s) directe(s) vulnérable(s), 0 dépréciée(s), en 4.0 s.

<details><summary>Fichiers non lus ligne à ligne</summary>

- `README.md` (408 o) : documentation
- `dist/assets/fa-brands-400-C99Yv4gD.woff2` (114.6 Ko) : artefact de build commité (dossier dist/)
- `dist/assets/fa-brands-400-DtZKBM2a.ttf` (203.1 Ko) : artefact de build commité (dossier dist/)
- `dist/assets/fa-regular-400-BMFokQJ2.ttf` (66.4 Ko) : artefact de build commité (dossier dist/)
- `dist/assets/fa-regular-400-OOsPf1xj.woff2` (24.9 Ko) : artefact de build commité (dossier dist/)
- `dist/assets/fa-solid-900-DAI24fNt.woff2` (152.8 Ko) : artefact de build commité (dossier dist/)
- `dist/assets/fa-solid-900-DM0teJdg.ttf` (409.9 Ko) : artefact de build commité (dossier dist/)
- `dist/assets/fa-v4compatibility-F0dlVTLQ.ttf` (10.6 Ko) : artefact de build commité (dossier dist/)
- `dist/assets/fa-v4compatibility-aR9vOKaP.woff2` (4.7 Ko) : artefact de build commité (dossier dist/)
- `dist/assets/index-B_TXm7Th.js` (949.9 Ko) : fichier texte trop volumineux (probablement généré)
- `dist/assets/index-B_TXm7Th.js.map` (3.8 Mo) : fichier texte trop volumineux (probablement généré)
- `dist/assets/index-DgmLivYl.css` (335.1 Ko) : fichier texte trop volumineux (probablement généré)
- `dist/img/bandeau-1.png` (3.1 Mo) : artefact de build commité (dossier dist/)
- `dist/img/bandeau-2.png` (3.8 Mo) : artefact de build commité (dossier dist/)
- `dist/img/bandeau-3.png` (3.8 Mo) : artefact de build commité (dossier dist/)
- `dist/img/logo.svg` (271 o) : artefact de build commité (dossier dist/)
- `dist/index.html` (829 o) : artefact de build commité (dossier dist/)
- `public/img/bandeau-1.png` (3.1 Mo) : binaire (image) : seuls poids et dimensions sont analysés
- `public/img/bandeau-2.png` (3.8 Mo) : binaire (image) : seuls poids et dimensions sont analysés
- `public/img/bandeau-3.png` (3.8 Mo) : binaire (image) : seuls poids et dimensions sont analysés

</details>

## Limites

Audit statique automatisé : les contrastes sont estimés depuis le code, sans rendu ; les vulnérabilités des dépendances npm viennent de `npm audit` (base GitHub Advisory) quand il est disponible, sinon des connaissances du modèle ; sans lockfile dans le dépôt, les dépendances transitives sont résolues le jour de l'audit ; le comportement à l'exécution n'est pas testé. Les constats sont à valider par un humain avant correction.
