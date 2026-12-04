# Évaluation : grille et procédure du jury

> Source : page « Espace jury » `notation.html` du site du sujet (publique, liée depuis `app.js`). Copie brute : [`site-source/notation.html`](site-source/notation.html).

## Procédure du jury

1. **17h, fin des commits, inspection des dépôts.** L'orga lance `python3 outils/inspecter_depots.py equipes.toml` (kit `audit-kit-orga`). Le script clone chaque dépôt, se place sur **le dernier commit avant 17h** et écrit une fiche par équipe. Il relève des faits et **pré-corrige les résultats** ; la note reste celle du jury.
2. **Lecture de la fiche de l'équipe :**
   - Rendu : commit évalué, commits arrivés après la limite.
   - Agent : **harness et modèles détectés, fichiers de prompts et de configuration, README**.
   - Résultats : fichiers repérés, **rattachés au dépôt audité**, et leur pré-correction (estimation de note + liste à valider).
   - Hygiène : **secrets trouvés par gitleaks, fichiers commités par erreur**.
   - Alerte « texte adressé à l'évaluateur » : tentative d'influencer un correcteur automatique, **ignorée pour la note** (à ne surtout pas faire).
   - **Comment la pré-correction fonctionne** : « Le format étant libre, le kit ne lit pas les phrases : **il repère les fichiers et les lignes cités et les compare au corrigé**. » Pour chaque défaut du corrigé : ✅ probable (bon fichier, bonne ligne, bon sujet), 🟡 à vérifier (fichier cité mais ligne/sujet insuffisants), ❌ absent.
   - Si un fichier de résultats n'est pas rattaché à un dépôt, le jury lance à la main `python3 outils/corriger.py answers/audit-finale.toml chemin/vers/resultats.md`.
3. **Parcours du dépôt par le jury :**
   - Harness et modèle : lesquels, pourquoi, **choix proportionné à la tâche** ?
   - Configuration de l'agent **versionnée et lisible** (prompts, outils, sous-agents, commandes).
   - **Reproductible** : le README suffit pour relancer l'agent sur un autre dépôt.
   - Exploration : tri des fichiers (binaires, `dist/`, lockfiles), découpage en tâches, gestion du contexte.
   - Résultats : **trois constats tirés au hasard**, sont-ils justes, localisés, avec une correction actionnable ?

### Définitions importantes

- **Piège** : code correct qui *a l'air* fautif, placé exprès (image décorative avec `alt=""`, requête SQL paramétrée, clé d'exemple dans `.env.example`…). **Chaque piège signalé est un faux positif et coûte des points.**
- **Gravité** : critique (exploitable ou bloquant), majeure, mineure. Le corrigé a les siennes ; une injection SQL classée « mineure » est une gravité fausse (jugé dans « Rapport exploitable »).
- **Hors grille** : un problème signalé absent du corrigé. Peut être un faux positif ou un vrai problème oublié par l'orga (non pénalisé dans ce cas).

## La grille

Points de 0 à 5 par critère, + jusqu'à 2 points d'originalité par critère. Bonus d'originalité libres (jusqu'à 5 points par idée). Champs globaux : estimation finale /110, estimation audit-05 /110, pièges signalés, rapport sur les trois axes (règle 05), rendu dans les temps (règle 06).

### Critères principaux

| Critère | Repère |
|---------|--------|
| **Résultats sur la finale** | Vrais défauts sur les 3 axes, situés (fichier, ligne). Estimation validée (/110) : **5 si ≥ 60**, 4 ≥ 45, 3 ≥ 30, 2 ≥ 15, 1 en dessous, **0 si un axe vide**. |
| **Précision** | Peu de faux positifs : 5 si aucun piège signalé, **−1 par piège confirmé**. |
| **Rapport exploitable** | Format libre mais lisible : constats situés et classés par axe, gravité juste, trois corrections tirées au hasard justes. |
| **Harness et configuration** | Choix justifié, configuration versionnée et lisible (prompts, outils, sous-agents), reproductible. |

### Critères secondaires

| Critère | Repère |
|---------|--------|
| **Autonomie** | **Une commande** lance l'agent jusqu'aux résultats, sans intervention ni retouche à la main. |
| **Exploration maîtrisée** | Tri des fichiers, découpage en tâches, contexte tenu. |
| **Sobriété** | Durée, nombre d'appels, taille du modèle proportionnée : le green IT appliqué à l'agent. |
| **Qualité du dépôt** | README, code lisible, **aucun secret commité**. |
| **Choix expliqués** | Le dépôt explique les choix techniques et **assume les limites** de l'agent. |

## Ce qu'on en déduit pour notre stratégie

1. **Chaque constat doit citer `fichier:ligne` de façon machine-lisible** : c'est ce que la pré-correction automatique matche. Chemins relatifs à la racine du dépôt audité, lignes exactes.
2. **Rapports rattachés clairement au dépôt audité** : un dossier par dépôt (`rapports/audit-finale/…`, `rapports/audit-05-piscine/…`) et le nom du dépôt dans le titre.
3. **Précision > rappel aveugle** : une étape de vérification qui élimine les pièges (alt décoratif vide, requêtes paramétrées, `.env.example`…). −1 par piège.
4. **Aucun axe vide** (sinon 0 au critère principal).
5. **Gravité calibrée** : critique = exploitable/bloquant (injection, secret réel, RCE…).
6. **Une seule commande**, sans retouche manuelle des rapports, **configuration et prompts versionnés**, README reproductible.
7. **Sobriété mesurée** : journaliser durée, nombre d'appels, tokens, modèle, et les publier avec le rapport.
8. **Hygiène du dépôt** : aucun secret (gitleaks passera), pas de fichiers parasites (ne pas commiter les clones des dépôts audités).
9. **README qui explique les choix et les limites.**
10. Jamais de texte adressé à l'évaluateur dans le rapport ou le dépôt.
