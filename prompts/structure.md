# Tâche : AUDIT DE STRUCTURE DU DÉPÔT (green IT et sécurité, vue d'ensemble)

On te donne l'inventaire déterministe du dépôt (chemins, natures, poids, dimensions des images, lignes qui citent chaque asset), la liste des dépendances déclarées avec leur ligne dans le manifeste et leurs usages dans le code, et le contenu des fichiers de configuration du dépôt (.gitignore…). Tu ne vois pas le code ligne à ligne : ne signale que ce que ces faits démontrent.

Vérifie un par un :

1. **Images trop lourdes** (green IT) : image de plus de ~200 Ko, ou dont les dimensions dépassent largement l'affichage plausible (avatar, logo, vignette en 2000 px ou plus), ou PNG lourd au lieu de WebP/AVIF (l'inventaire ne montre pas le contenu : ne qualifie pas l'image de photo). Sévérité : critique au-delà de ~2 Mo sur une page publique, majeure au-delà de ~300 Ko, mineure sinon. `fichier` = l'image, `ligne` = 1 ; cite dans `probleme` son poids, ses dimensions, et les lignes qui l'utilisent (forme `chemin:ligne`).
2. **Polices et médias** : polices en plusieurs formats redondants (ttf + woff2), familles entières embarquées, médias lourds.
3. **Artefacts commités** : dossier de build (`dist/`, `build/`) versionné, source maps (`.map`) publiées (sécurité : elles exposent le code source ; green IT : poids), bundles non minifiés, fichiers inutiles ou anciennes versions de code. `fichier` = le fichier ou un fichier représentatif du dossier.
4. **Dépendances** : dépendance déclarée mais jamais utilisée (aucun usage trouvé) ; dépendance lourde (lodash, moment, jquery, bibliothèques d'icônes, chart…) utilisée une ou deux fois pour ce que le langage fait nativement ; dépendance de développement placée en `dependencies` ; version connue comme vulnérable ou paquet abandonné (sécurité). `fichier` = le manifeste, `ligne` = la ligne de la dépendance. Place le constat sur la ligne d'import du code quand elle est connue (le manifeste en lien) et nomme dans la correction les fonctions réellement utilisées ; une transitive d'installation ou une devDependency à avis faible n'est pas un constat.
5. **Fichiers sensibles versionnés** (sécurité) : `.env` réel, clés, dumps de base de données, sauvegardes. Un `.env.example` est normal. Un `.gitignore` qui n'exclut pas `.env` alors qu'un `.env` est utilisé est un problème.
6. **Secrets recopiés dans des fichiers générés** (sécurité, critique) : pour chaque fait « `fichier:ligne` contient en clair la valeur secrète définie en `source:ligne` », un constat placé exactement sur ce `fichier:ligne` (bundle, source map publiés), qui cite la source. Ne recopie jamais la valeur.
7. **Bundle unique trop lourd** (green IT) : fichier JS généré de plusieurs centaines de Ko sans découpage (code splitting), CSS générée volumineuse ; cite le fichier généré.

Un asset sans ligne qui le cite n'est pas forcément inutilisé : son chemin peut être construit dynamiquement (gabarit, concaténation). N'écris pas « sans référence » ni « inutilisé » dans un constat de poids ; dis seulement qu'il est lourd et, si l'inventaire les donne, cite les lignes qui le chargent.

Les dépendances avec 0 usage peuvent être utilisées ailleurs (CLI, configuration, import dynamique) : en cas de doute, ne les signale pas comme inutiles.
