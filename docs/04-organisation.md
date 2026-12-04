# Organisation de l'équipe (2 personnes, chacune avec son Claude)

Principe : **chacun possède ses fichiers**, pour que les deux sessions Claude ne se marchent jamais dessus. Si l'un a besoin d'un changement dans un fichier de l'autre, **il le lui demande** au lieu de le modifier.

## Qui possède quoi

| | **A : qualité des constats** | **B : moteur et rendu** |
|---|---|---|
| Objectif jury ([grille](02-evaluation.md)) | Résultats ≥ 60/110 sur la finale, zéro piège signalé, sévérités justes | Autonomie, exploration maîtrisée, sobriété, qualité du dépôt, choix expliqués |
| Fichiers possédés | `prompts/*.md`, `auditeur/indices.py` | `auditeur/pipeline.py`, `auditeur/inventaire.py`, `auditeur/rapport.py`, `auditeur/llm.py`, `auditeur/__main__.py`, `auditer.sh`, `README.md` |
| Branche | `a/prompts` | `b/moteur` |
| Dépôts d'entraînement | `audit-01-vitrine` (accessibilité), `audit-02-api-node` (sécurité serveur) | `audit-04-spa-react` (`dist/`, gros volumes), `audit-00-echauffement` (non-régression) |

### Tâches de A

1. Enrichir les checklists des trois axes (`prompts/accessibilite.md`, `securite.md`, `green-it.md`) en petites règles vérifiables.
2. Traquer les faux positifs : à chaque run, relire 5 constats au hasard et la liste `ecartes_par_le_verificateur` de `rapport.json`, en vérifiant dans le code (`work/depots/<dépôt>/`).
3. Compléter les pièges (`prompts/commun.md`, `prompts/verificateur.md`) et le barème de sévérité.
4. Ajouter des indices regex utiles dans `DETECTEURS` (`auditeur/indices.py`).

### Tâches de B

1. Dédoublonner les constats d'un même défaut vu depuis un asset et depuis le HTML qui le cite (ex. image lourde signalée deux fois dans le rapport d'essai `audit-00`).
2. Écrire `auditer-tout.sh`, qui lance l'agent sur les 6 dépôts du sujet.
3. Ajouter `npm audit --package-lock-only --json` (ou une base OSV) comme source de faits pour les dépendances vulnérables.
4. Comparer `--modele-detection haiku` et `sonnet` (constats, coût, durée) et documenter le choix dans le README.
5. Afficher la date du rapport à l'heure de Paris (aujourd'hui en UTC dans `auditeur/rapport.py`).
6. Tenir le README à jour : choix, limites, chiffres de sobriété des runs finaux.

## Git

- Chacun travaille sur sa branche et **fusionne dans `main` toutes les 45 min environ** (petites PR), puis récupère `main` : `git pull --rebase origin main`.
- **Personne ne commite dans `rapports/` avant le gel**, sauf pour des essais sur ses propres dépôts d'entraînement. Les rapports notés sont générés **une seule fois, par B**.
- Le cache (`work/`) est local et non partagé : c'est normal.

## Planning du 4 décembre

| Heure | A | B |
|---|---|---|
| → 12h30 | Prompts accessibilité et sécurité (sur 01 et 02) | Dédoublonnage + `auditer-tout.sh` (sur 04) |
| 13h30 → 15h00 | Pièges + vérificateur, green IT | `npm audit`, choix du modèle, README |
| **15h00** | **Gel : les deux branches sont fusionnées dans `main`** | |
| 15h00 → 15h45 | Relecture critique d'un run d'essai sur `audit-finale` (faux positifs, lignes, sévérités) → dernière correction de prompt | Lance les runs, mesure coût et durée |
| **16h00** | | **Runs finaux `--sans-cache`** sur `audit-finale` et `audit-05-piscine` (+ les autres si le temps le permet), commit, push sur `main` |
| 16h30 | Vérification sur GitHub : rapports présents, README à jour, aucun secret | |
| **17h00** | **Plus aucun commit** | |

## Prompts de démarrage

**Claude de A :**
> Lis `CLAUDE.md`, `docs/02-evaluation.md`, `docs/04-organisation.md` et `README.md`. Je suis A : je possède uniquement `prompts/*.md` et `auditeur/indices.py` ; ne modifie aucun autre fichier. Travaille sur la branche `a/prompts`. Objectif : maximiser les vrais défauts trouvés et éliminer les faux positifs (pièges). Boucle : `./auditer.sh https://github.com/RoxaneGall/audit-01-vitrine` puis `audit-02-api-node` ; relis les constats et `ecartes_par_le_verificateur` dans `rapport.json` ; vérifie chaque constat douteux dans le code (`work/depots/`) ; améliore checklists et pièges ; relance. Ne commite pas les rapports.

**Claude de B :**
> Lis `CLAUDE.md`, `docs/02-evaluation.md`, `docs/04-organisation.md` et `README.md`. Je suis B : je possède `auditeur/pipeline.py`, `inventaire.py`, `rapport.py`, `llm.py`, `__main__.py`, `auditer.sh` et `README.md` ; ne modifie pas `prompts/` ni `auditeur/indices.py`. Travaille sur la branche `b/moteur`. Fais les tâches de B dans l'ordre de `docs/04-organisation.md`. Teste sur `audit-04-spa-react` et `audit-00-echauffement`.
