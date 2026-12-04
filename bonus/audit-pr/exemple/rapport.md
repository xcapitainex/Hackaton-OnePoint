# Rapport d'audit : `demo-pr`

Dépôt audité : demo-pr · commit `606e7fa` · généré le 04/12/2026 15:54 (heure de Paris) par le workflow agentique de ce dépôt, sans retouche manuelle.

## Synthèse

| Axe | 🔴 Critique | 🟠 Majeure | 🟡 Mineure | Total |
|---|---|---|---|---|
| Accessibilité | 1 | 2 | 0 | **3** |
| Sécurité | 1 | 1 | 1 | **3** |
| Green IT | 0 | 1 | 0 | **1** |
| **Total** | 2 | 4 | 1 | **7** |

## Index des constats

| # | Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|---|
| 1 | Accessibilité | 🔴 critique | `index.html:59` | Bouton « Envoyer » de l'avis non accessible au clavier |
| 2 | Accessibilité | 🟠 majeure | `index.html:56` | Photo de la devanture sans attribut alt |
| 3 | Accessibilité | 🟠 majeure | `index.html:58` | Champ de saisie de l'avis sans étiquette |
| 4 | Sécurité | 🔴 critique | `script.js:71` | XSS stockée : avis relus depuis l'API et injectés en HTML |
| 5 | Sécurité | 🟠 majeure | `script.js:66` | XSS : texte d'avis saisi inséré en HTML brut |
| 6 | Sécurité | 🟡 mineure | `script.js:65` | Texte d'avis concaténé dans l'URL sans encodage |
| 7 | Green IT | 🟠 majeure | `script.js:69` | Liste des avis retéléchargée et réécrite toutes les secondes |

## Accessibilité

### 1. 🔴 [CRITIQUE] Bouton « Envoyer » de l'avis non accessible au clavier

- **Emplacement** : `index.html:59`

- **Extrait** : `<div class="bouton" onclick="envoyerAvis()">Envoyer</div>`
- **Problème** : L'envoi de l'avis repose sur un div cliquable sans rôle ni focus clavier : il est impossible à atteindre et à activer au clavier ou au lecteur d'écran, ce qui bloque la soumission du formulaire.
- **Correction** : &lt;button type="button" class="bouton" onclick="envoyerAvis()"&gt;Envoyer&lt;/button&gt;
- **Référence** : RGAA 7.1 / WCAG 2.1.1 Clavier

### 2. 🟠 [MAJEURE] Photo de la devanture sans attribut alt

- **Emplacement** : `index.html:56`

- **Extrait** : `<img src="img/devanture.png" class="photo-avis">`
- **Problème** : Cette image porte une information (photo de la boutique dans la section avis) mais n'a aucun attribut alt : les lecteurs d'écran annoncent le nom du fichier ou rien du tout.
- **Correction** : &lt;img src="img/devanture.png" class="photo-avis" alt="Devanture de la boulangerie Au Fournil des Lilas"&gt;
- **Référence** : RGAA 1.1 / WCAG 1.1.1 Contenu non textuel

### 3. 🟠 [MAJEURE] Champ de saisie de l'avis sans étiquette

- **Emplacement** : `index.html:58`

- **Extrait** : `<input type="text" name="avis" placeholder="Votre avis">`
- **Problème** : Le champ « Votre avis » n'a qu'un placeholder et aucun label, aria-label ni aria-labelledby : il n'a pas de nom accessible et disparaît dès la première frappe.
- **Correction** : &lt;input type="text" name="avis" placeholder="Votre avis" aria-label="Votre avis"&gt;
- **Référence** : RGAA 11.1 / WCAG 3.3.2 Étiquettes ou instructions


## Sécurité

### 4. 🔴 [CRITIQUE] XSS stockée : avis relus depuis l'API et injectés en HTML

- **Emplacement** : `script.js:71`

- **Extrait** : `document.getElementById("liste-avis").innerHTML = html;`
- **Problème** : Toutes les 1 s, la réponse de `/api/avis` est injectée telle quelle via `innerHTML`. Un avis malveillant enregistré par un visiteur (ligne 65) s'exécute chez chaque personne qui consulte la page, car le client fait confiance au HTML renvoyé.
- **Correction** : Faire renvoyer du JSON par /api/avis, puis construire les nœuds avec textContent : fetch("/api/avis").then(r =&gt; r.json()).then(avis =&gt; { const liste = document.getElementById("liste-avis"); liste.textContent = ""; avis.forEach(a =&gt; { const p = document.createElement("p"); p.textContent = a.texte; liste.appendChild(p); }); });
- **Référence** : OWASP A03:2021 Injection (XSS stockée) / OWASP XSS Prevention Cheat Sheet

### 5. 🟠 [MAJEURE] XSS : texte d'avis saisi inséré en HTML brut

- **Emplacement** : `script.js:66`

- **Extrait** : `document.getElementById("liste-avis").innerHTML += "<p>" + avis + "</p>";`
- **Problème** : Le texte saisi dans le formulaire d'avis (`avis`) est concaténé dans une balise `<p>` puis ajouté via `innerHTML`. Un texte contenant du HTML ou du JavaScript s'exécute dans la page, et le même contenu est aussi envoyé au serveur à la ligne 65.
- **Correction** : const p = document.createElement("p"); p.textContent = avis; document.getElementById("liste-avis").appendChild(p);
- **Référence** : OWASP A03:2021 Injection (XSS) / OWASP XSS Prevention Cheat Sheet

### 6. 🟡 [MINEURE] Texte d'avis concaténé dans l'URL sans encodage

- **Emplacement** : `script.js:65`

- **Extrait** : `fetch("/api/avis?texte=" + avis);`
- **Problème** : La valeur saisie est ajoutée à l'URL sans `encodeURIComponent` : un `&` ou un `#` coupe le paramètre et permet d'ajouter d'autres paramètres à la requête, et le texte apparaît dans les journaux du serveur et des proxies.
- **Correction** : fetch("/api/avis?texte=" + encodeURIComponent(avis));
- **Référence** : OWASP A03:2021 Injection (paramètres d'URL) / OWASP Input Validation Cheat Sheet


## Green IT

### 7. 🟠 [MAJEURE] Liste des avis retéléchargée et réécrite toutes les secondes

- **Emplacement** : `script.js:69`

- **Extrait** : `setInterval(function () {`
- **Problème** : Le bloc relance chaque seconde un fetch de /api/avis puis remplace tout le contenu de #liste-avis, ce qui retransfère la liste complète et reconstruit le DOM en permanence, même sans nouvel avis.
- **Correction** : Charger les avis une fois au chargement puis après chaque envoi : remplacer le setInterval par un appel unique, par exemple setInterval(chargerAvis, 60000) avec function chargerAvis() { fetch("/api/avis").then(r =&gt; r.text()).then(html =&gt; { document.getElementById("liste-avis").innerHTML = html; }); }
- **Référence** : RGESN / CNUMR : limiter les requêtes réseau inutiles et le polling

## Méthode et sobriété

- Fichiers inventoriés : 8 ; lus ligne à ligne par les agents : 5 ; exclus (binaires, générés, lockfiles) : 3.
- Modèles : détection `haiku`, cartographe `haiku`, vérification `sonnet` (via Claude Code headless).
- Appels au modèle : 8 (+ 0 servis par le cache), tokens : 72190 en entrée / 22171 en sortie, coût estimé : 0.0674 $.
- Durée totale : 35.7 s.
- Doublons inter-fichiers fusionnés par le code (même défaut vu depuis un asset et depuis la ligne qui le cite, ou depuis le manifeste et l'import d'une dépendance) : 0.
- Constats candidats écartés par le vérificateur (faux positifs probables, doublons) : 1.
- Dépendances : npm audit : sans manifeste npm.

<details><summary>Fichiers non lus ligne à ligne</summary>

- `README.md` (267 o) : documentation
- `img/devanture.png` (3.8 Mo) : binaire (image) : seuls poids et dimensions sont analysés
- `img/logo.png` (775.2 Ko) : binaire (image) : seuls poids et dimensions sont analysés

</details>

## Limites

Audit statique automatisé : les contrastes sont estimés depuis le code, sans rendu ; les vulnérabilités des dépendances npm viennent de `npm audit` (base GitHub Advisory) quand il est disponible, sinon des connaissances du modèle ; sans lockfile dans le dépôt, les dépendances transitives sont résolues le jour de l'audit ; le comportement à l'exécution n'est pas testé. Les constats sont à valider par un humain avant correction.
