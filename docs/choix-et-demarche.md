# Choix techniques et démarche

Ce document explique **pourquoi** l'agent est construit ainsi, ce qui a été écarté, et comment ses prompts ont été mis au point. Le fonctionnement est décrit dans le [README](../README.md).

## 1. Décisions

| # | Question | Choix retenu | Écarté | Pourquoi |
|---|---|---|---|---|
| 1 | Harness | **Claude Code en mode headless** (`claude -p`), un appel isolé par tâche : prompt système dédié, aucun MCP ni réglage utilisateur, sortie validée par un JSON Schema | API Anthropic directe ; un seul agent Claude Code qui explore et rédige tout | Pas de clé d'API à gérer ni à commiter. Sortie structurée garantie. Surcoût mesuré : environ 1 650 tokens par appel. Un agent unique perd le fil sur un gros dépôt et cite des lignes approximatives. |
| 2 | Découpage | **1 tâche = 1 fichier (tranches de 250 lignes) × 1 axe × une checklist courte**, en parallèle | « Audite ce dépôt » en un prompt | Constats précis et localisés, contexte maîtrisé, appels parallélisables. |
| 3 | Vision d'ensemble | **Cartographe** en lecture seule (Read, Glob, Grep) avant la détection : rôle de chaque fichier, flux transverses | Aucune vue globale | Certains défauts traversent plusieurs fichiers : une valeur d'`<option>` exécutée par `eval` côté serveur, une route appelée mais jamais déclarée, un fichier jamais chargé. |
| 4 | Faits | **Le code d'abord** : inventaire, poids et dimensions des images, `npm audit`, indices regex, secrets recopiés dans `dist/`, ancrage de la ligne par l'extrait cité | Laisser le modèle tout deviner | Le modèle ne lit ni binaires, ni bundles, ni lockfiles. Il n'invente pas de CVE et ne cite pas de mauvaise ligne. Le jeton d'administration recopié dans le bundle d'`audit-04` n'est trouvé, à la ligne exacte, que par ce moyen. |
| 5 | Précision | **Vérificateur** : un appel par fichier, qui relit le code et rejette pièges et doublons | Publier la détection brute | Chaque faux positif coûte. Sur les runs de rendu, le vérificateur écarte de 0 à 15 constats par dépôt. |
| 6 | Modèles | **Haiku** pour le volume (cartographe, détection, structure), **Sonnet** pour la vérification seulement | Sonnet partout ; un modèle plus gros | Mesure en section 3 : Haiku trouve au moins autant pour un coût 2,7 fois plus bas. Un modèle plus gros n'apporte rien que le vérificateur ne fasse déjà, et la taille du modèle doit rester proportionnée. |
| 7 | Couverture | **Aucun axe vide** : si un axe n'a plus aucun constat après la vérification, jusqu'à 3 candidats écartés pour *faible impact* sont repris en mineure | Accepter un axe vide | Un axe vide rend le rapport inexploitable. Le filet ne reprend jamais un constat écarté comme piège, erreur ou doublon. |
| 8 | Hygiène | **Secrets masqués partout** : les valeurs vues dans le dépôt audité sont mémorisées puis effacées, même dans une phrase | Masquer seulement les motifs connus | Un agent recopie parfois un mot de passe dans une explication. Les clones audités restent dans `work/`, ignoré par git. |
| 9 | Généralité | **Règles génériques uniquement** dans les prompts : aucun nom de fichier ni aucune valeur propre à un dépôt | Ajuster les prompts aux dépôts d'entraînement | L'agent doit valoir sur un dépôt inconnu. |

## 2. Démarche : comment les prompts ont été mis au point

Boucle suivie sur les 6 dépôts : lancer l'agent, comparer son rapport à deux audits indépendants, vérifier chaque écart dans le code, transformer l'écart en règle générique, relancer.

- **Audit de référence par un modèle plus gros**, indépendant de l'agent. Dans une session Claude Code interactive séparée, un modèle plus gros que ceux de l'agent lit tout le code de chaque dépôt, sans contrainte de coût. Il dresse un corrigé : défauts réels (`fichier:ligne`, axe, sévérité) et pièges. Chaque désaccord entre ce corrigé et l'agent est tranché en relisant le code, et le corrigé est corrigé quand c'est lui qui se trompe. Un script compare ensuite chaque rapport au corrigé : même fichier, ligne à ±1, même axe. Ce corrigé sert seulement à mesurer : il n'est ni donné à l'agent ni commité.
- **Pourquoi pas ce gros modèle dans l'agent ?** Pour vérifier une fois, la lecture exhaustive par un gros modèle vaut son coût ; à chaque audit, elle serait disproportionnée. L'agent obtient l'essentiel du résultat avec Haiku et Sonnet, en petites tâches.
- **Audit externe par un autre modèle** (GPT) sur 5 dépôts, comparé constat par constat. Sur `audit-05-piscine`, 20 de ses 34 constats sont faux (bugs fonctionnels hors des trois axes, ou pièges). Sur ce dépôt, la difficulté principale est d'éviter les faux positifs.

Exemples d'écarts devenus des règles :

| Écart observé | Règle ajoutée | Effet |
|---|---|---|
| Image sans `alt` et carrousel signalés dans une fonction jamais appelée | Piège : pas de défaut d'exécution dans du code mort ; seul le code mort lui-même est un constat green IT | 2 faux positifs supprimés sur `audit-01` |
| Limitation de débit déclarée « absente » sur la ligne `app.use("/api/auth", routeur)`, alors que le routeur l'applique | Piège : la protection peut être dans le routeur monté | Faux positif supprimé sur `audit-05` |
| Colonne de tri prise dans une liste blanche, signalée comme injection | Piège : `ORDER BY` alimenté par une liste blanche | Faux positif supprimé sur `audit-05` |
| Jeton d'administration présent dans `dist/…js:234`, non lu par les agents | Fait déterministe : un secret du code source recopié dans un fichier généré | Trouvé à la ligne exacte sur `audit-04` |
| Axe green IT vide sur `audit-05` : le vérificateur rejetait les défauts mineurs comme « négligeables » | Vérificateur : faible impact = mineure, pas rejet ; filet « aucun axe vide » | 3 axes remplis sur les 6 dépôts |
| Mêmes onglets inaccessibles au clavier fusionnés comme « doublons » | Moteur : un doublon proposé sur une ligne éloignée est gardé comme occurrence distincte | Occurrences retrouvées sur `audit-04` |

Rappel des rapports publiés, mesuré contre ces corrigés, sans aucun constat posé sur un piège identifié :

| Dépôt | Premier run complet | Rendu |
|---|---|---|
| `audit-finale` | 43/50 | 48/55 (87 %, corrigé élargi après relecture) |
| `audit-05-piscine` | 10/14, plusieurs faux positifs | 9/10 (90 %, corrigé resserré aux défauts certains) |
| `audit-00-echauffement` | 17/17 | 17/17 (100 %) |
| `audit-01-vitrine` | — | 40/44 (91 %) |
| `audit-02-api-node` | — | 39/41 (95 %) |
| `audit-04-spa-react` | — | 64/78 (82 %) |

**Essai non retenu : revue point par point imposée.** Le schéma de sortie obligeait la détection à donner un verdict sur chaque point de la checklist avant ses constats. Le run `--sans-cache` passe de 48/55 à 50/55 sur `audit-finale`, mais de 9/10 à 8/10 sur `audit-05-piscine`, avec 2 constats posés sur des pièges. Il coûte aussi 27 % de plus. Forcer la revue fait trouver plus, mais fait aussi signaler des défauts qui n'en sont pas : la version précédente est conservée.

## 3. Mesure : Haiku ou Sonnet pour la détection ?

Mesure sur `audit-04-spa-react`, avec les mêmes prompts et le même code, `--sans-cache`. Seul le modèle de détection change :

| Détection | Constats (a11y / sécu / green) | Écartés | Appels | Tokens (entrée / sortie) | Coût | Durée |
|---|---|---|---|---|---|---|
| **Haiku** (retenu) | 89 (24 / 36 / 29) | 13 | 69 | 457 k / 132 k | **0,46 $** | 205 s |
| Sonnet | 83 (23 / 32 / 28) | 16 | 69 | 470 k / 59 k | 1,26 $ | 142 s |

- **Même noyau** : 68 constats identiques (fichier, ligne, axe), dont tous les défauts majeurs du dépôt : jeton d'administration dans `src/config.js` et dans le bundle, `pull_request_target` qui exécute le code de la PR avec les secrets, dépendances vulnérables, images de plusieurs Mo, `dist/` versionné.
- **Haiku trouve plus** (CSP absente, traceurs tiers signalés un par un, `permissions` absentes en CI), mais il est plus redondant et classe plus volontiers en critique. Le vérificateur absorbe cette différence.
- **Sonnet est plus mesuré** et plus rapide, car il écrit 2,2 fois moins de tokens de sortie, mais il coûte 2,7 fois plus.
- **Choix : Haiku par défaut.** `--modele-detection sonnet` reste disponible pour un audit où la finesse de la sévérité prime sur le coût.
- Limite : un seul run par modèle, sur un seul dépôt, et les sorties varient d'un run à l'autre.

## 4. Ce qui n'a pas été fait

- **Modèle local** (Ollama, `qwen3.5:4b`) : non intégré, faute de temps pour mesurer sa qualité face aux pièges. Tout appel au modèle passe par `auditeur/llm.py`, seul fichier à adapter.
- **Exécution de l'application** (rendu des contrastes, tests dynamiques) : l'audit reste statique.
- **Bases de vulnérabilités hors npm** : pour Python ou PHP, les versions vulnérables viennent des connaissances du modèle.
