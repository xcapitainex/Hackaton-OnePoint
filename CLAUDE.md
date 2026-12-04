# Auditeur de code : accessibilité, sécurité, green IT

Workflow agentique qui audite un dépôt de code et produit `rapports/<dépôt>/rapport.{md,json}`. Fonctionnement, choix et limites : [`README.md`](README.md) et [`docs/choix-et-demarche.md`](docs/choix-et-demarche.md).

## Organisation du code

- `auditer.sh`, `auditer-tout.sh` : points d'entrée en ligne de commande.
- `auditeur/` : orchestration en Python (inventaire, appels au modèle via `claude -p`, ancrage des lignes, vérification, fusion des doublons, rendu du rapport).
- `prompts/` : tous les prompts, versionnés (règles communes, une checklist par axe, cartographe, structure, vérificateur).
- `rapports/` : rapports produits par l'agent.
- `work/` : clones des dépôts audités, cache et journaux ; ignoré par git.

## Règles

1. Les rapports sont **produits par l'agent**, jamais écrits ni retouchés à la main : pour changer un rapport, on modifie les prompts ou le code, puis on relance avec `--sans-cache`.
2. Chaque constat cite un emplacement exact `chemin/relatif:ligne`.
3. Les prompts ne contiennent que des règles générales : aucun nom de fichier ni aucune valeur propre à un dépôt audité.
4. Aucun secret commité : pas de `.env`, pas de clone de dépôt audité hors de `work/`. Les valeurs secrètes vues dans un dépôt audité sont masquées dans les rapports.
5. Ne pas modifier les prompts pendant un audit en cours : ils sont relus à chaque appel.
6. Chaque rapport publie le modèle, le nombre d'appels, les tokens, le coût et la durée de l'audit.
