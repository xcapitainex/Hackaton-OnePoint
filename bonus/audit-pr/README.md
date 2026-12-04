# Bonus : auditer une pull request

**Prototype**, hors du rendu principal. L'agent audite aujourd'hui un dépôt entier. Ici, on l'applique à une pull request, pour ne juger que **ce qu'elle introduit**, au moment de la revue de code.

## L'idée

- **Seulement ce qui change.** La détection ne lit que les fichiers modifiés, et seulement les tranches qui contiennent une ligne modifiée. Le reste du dépôt ne coûte aucun appel.
- **Seulement les nouveaux défauts.** Un constat n'est gardé que s'il porte sur une ligne ajoutée ou modifiée. La PR n'est pas noyée sous la dette existante, et une PR qui corrige un défaut n'est pas signalée pour ce défaut.
- **Dans la revue de code.** Le rapport SARIF, téléversé par la CI, place chaque constat en annotation sur la ligne concernée de la PR.
- **Ne bloquer que l'essentiel.** Le code de sortie vaut 1 si la PR introduit un constat critique : c'est le statut bloquant de la CI. Les majeures et mineures restent informatives.

Le prototype réutilise le moteur de l'agent sans le modifier ([`auditer_pr.py`](auditer_pr.py), environ 100 lignes). Il désactive ce qui regarde tout le dépôt : le cartographe, la tâche structure et le filet « aucun axe vide », puisqu'une PR qui ne touche qu'un axe n'a rien à signaler sur les autres.

## La démonstration

[`demo.patch`](demo.patch) est une PR fictive sur `audit-00-echauffement`. Elle ajoute une section « avis des clients » et corrige l'`alt` manquant du logo. Pour la rejouer :

```bash
bonus/audit-pr/demo.sh --sans-cache
```

Résultat ([`exemple/rapport.md`](exemple/rapport.md), produit par le prototype sans retouche) :

| Ce que fait la PR | Ce que signale l'audit |
|---|---|
| Ajoute une image sans `alt` | ✅ signalée, `index.html:56` |
| Ajoute un champ sans label | ✅ signalé, `index.html:58` |
| Ajoute un faux bouton (`div onclick`) | ✅ signalé en critique, `index.html:59` |
| Insère le texte saisi en HTML brut | ✅ XSS signalée, `script.js:66` et `script.js:71` |
| Relance une requête toutes les secondes | ✅ signalée en green IT, `script.js:69` |
| Corrige l'`alt` du logo | ✅ rien de signalé |
| Ne touche pas aux 10 défauts déjà présents | ✅ ignorés, hors du diff |

**Coût : 8 appels, 0,07 $, 36 secondes**, contre 15 appels et 69 secondes pour l'audit complet du même dépôt. Code de sortie : 1, car la PR introduit deux critiques.

## En CI

[`exemple-workflow.yml`](exemple-workflow.yml) montre le branchement sur GitHub Actions. Il n'est pas activé dans ce dépôt, et nous ne l'avons pas exécuté. Trois choix de sécurité :

- **`pull_request`, jamais `pull_request_target`**, pour que le code d'une PR externe ne s'exécute jamais avec les secrets du dépôt. C'est la faille que l'agent relève dans `audit-04`.
- **Les PR venues d'un fork sont sautées**, puisqu'elles n'ont pas accès à la clé d'API.
- **Permissions minimales** : lecture du code et écriture des seules annotations.

## Limites du prototype

- **Pas encore de fichiers liés.** Si une PR modifie une CSS qui casse le contraste d'une page HTML, seule la CSS est lue.
- **Pas de contexte du cartographe.** En production, la carte serait calculée une fois sur la branche principale, puis réutilisée à chaque PR.
- **Une seule démonstration.** Il faudrait rejouer un historique de vraies PR, avec des défauts introduits et corrigés, pour mesurer le rappel et le bruit.
- **La variabilité.** Une même PR relancée peut donner des constats mineurs différents.
