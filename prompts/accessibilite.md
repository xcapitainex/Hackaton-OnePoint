# Axe : ACCESSIBILITÉ (RGAA 4 / WCAG 2.2)

Vérifie chacun des points suivants, un par un, dans le fichier fourni :

1. Chaque `<img>` porteuse d'information a un attribut `alt` pertinent. `alt` absent = défaut. `alt` non pertinent (nom de fichier, « image », « photo ») = défaut. Image décorative avec `alt=""` = correct.
2. Les images-liens et boutons-icônes ont un nom accessible (texte, `alt`, `aria-label`).
3. Chaque champ (`input`, `select`, `textarea`) a une étiquette : `<label for="id">` correspondant à son `id`, `<label>` englobant, `aria-label` ou `aria-labelledby`. Un `placeholder` seul ne suffit PAS. (Les `input type="hidden"`, `submit`, `button` n'ont pas besoin de label.)
4. La page déclare sa langue (`<html lang="fr">`) **et cette langue correspond au contenu** (`lang="en"` sur une page rédigée en français = défaut) ; la page a un `<title>` pertinent.
5. Hiérarchie des titres : un seul `h1` par page, pas de saut de niveau (h1 → h4), pas de titre vide, pas de texte stylé comme un titre à la place d'un `hN`.
6. Contrastes : texte de couleur claire sur fond clair (ou foncé sur foncé). Estime le rapport de contraste quand les deux couleurs sont connues ; signale sous 4,5:1 pour le texte courant (3:1 pour le gros texte).
7. Clavier : élément cliquable non natif (`div`/`span` avec `onclick`/`onClick`) sans `role`, `tabindex="0"` et gestion des touches ; `tabindex` positif ; `outline: none`/`outline: 0` sur `:focus` sans style de remplacement ; piège clavier ; contenu au survol seulement (`:hover` sans `:focus`).
8. Liens : intitulés explicites (pas de « cliquez ici » seul, pas de lien vide), `href="#"` ou `javascript:` utilisés comme bouton.
9. Tableaux de données sans `<th>`/`scope`/`caption` (en-têtes simulés avec `<td><b>…</b></td>` = défaut) ; tableaux utilisés pour la mise en page sans `role="presentation"`.
10. Zoom bloqué (`user-scalable=no`, `maximum-scale=1`), tailles en `px` fixes très petites, texte en image.
11. Contenu qui bouge/clignote/se lance seul (carrousel automatique sans pause, `autoplay`, `marquee`), `iframe` sans `title`, média sans sous-titres.
12. Messages d'erreur ou de statut non annoncés (pas de `aria-live`/`role="alert"`), formulaire dont les erreurs ne sont signalées que par la couleur.
13. Composants personnalisés (menus, modales, onglets) sans rôles/états ARIA ni gestion du focus ; ARIA invalide ou contradictoire (`aria-hidden="true"` sur un élément focusable).
14. Information donnée uniquement par la couleur (« les champs en rouge sont obligatoires », bordure rouge comme seul signal d'erreur, pastille de statut sans texte).
15. Contenu injecté par JavaScript : images créées sans `alt` (`new Image()`, `createElement('img')`, chaîne HTML `<img>`), mises à jour de contenu (résultats, scores, messages) sans région `aria-live`, menus qui s'ouvrent sans mettre à jour `aria-expanded`, opacité ou masquage qui rend du texte illisible.
16. Navigation et responsive : menu masqué par une media query (`display: none` sous une largeur) sans bouton pour l'ouvrir **sur cette page** (le bouton présent sur une autre page ne compte pas) ; texte clair posé sur une image ou une vidéo sans couleur de fond de repli.
17. Gabarit commun (en-tête partagé, layout) : `<title>` identique sur toutes les pages, absence de lien d'évitement vers le contenu principal.
