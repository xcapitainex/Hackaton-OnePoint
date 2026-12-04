# Hackathon Epitech × onepoint — Le sujet

> Source : https://salmon-bush-09b4a7103.8.azurestaticapps.net/ (pages `index`, `sujet`), récupérée le 4 décembre 2026.
> Copie brute des pages HTML : [`site-source/`](site-source/).

**Vendredi 4 décembre · onepoint, 29 rue des Sablons, Paris · accueil dès 9h00**

## La mission

Construire, en équipe, **un agent ou un workflow agentique qui génère un rapport d'audit d'un dépôt de code** sur trois axes : **accessibilité, sécurité, green IT**.

Un ou plusieurs agents pilotent un modèle de langage à travers un **harness** (l'outil qui leur donne accès aux fichiers et au terminal). Les agents reçoivent un dépôt, l'explorent et produisent le rapport.
**Une fois lancés, les agents travaillent seuls : ce sont eux qui lisent les fichiers, pas vous.**

Trois étapes :

- **a. Explorer** : arborescence, pages, scripts, dépendances, configuration.
- **b. Détecter** : problèmes concrets sur les trois axes, **avec le fichier et la ligne** quand c'est possible.
- **c. Rapporter** : chaque mauvaise pratique, **classée par axe**, avec une **sévérité (critique, majeure, mineure)** et **une piste de correction**.

## Les dépôts à auditer

L'agent doit fonctionner sur **n'importe quel dépôt**. Dépôts préparés pour la journée (code réaliste, vrais problèmes sur les trois axes) :

| # | Dépôt | Description | Stack | Taille |
|---|-------|-------------|-------|--------|
| 00 | [audit-00-echauffement](https://github.com/RoxaneGall/audit-00-echauffement) | Une boulangerie en 3 fichiers, pour régler l'agent | HTML, CSS, JS | ≈ 2 k tokens |
| 01 | [audit-01-vitrine](https://github.com/RoxaneGall/audit-01-vitrine) | Site d'un club de sport, 5 pages, beaucoup à dire en accessibilité | HTML, CSS, jQuery, nginx | ≈ 8 k tokens |
| 02 | [audit-02-api-node](https://github.com/RoxaneGall/audit-02-api-node) | API de réservation de salles, sécurité serveur et requêtes coûteuses | Node.js, Express, SQLite, Docker | ≈ 5 k tokens |
| 04 | [audit-04-spa-react](https://github.com/RoxaneGall/audit-04-spa-react) | Agenda d'associations, CI + `dist/` commité, trop gros pour être lu d'un bloc | React, Vite, GitHub Actions | ≈ 5 k tokens + code généré |
| 05 ⭐ **Évalué** | [audit-05-piscine](https://github.com/RoxaneGall/audit-05-piscine) | Site d'une piscine municipale, front statique + petite API | Node.js, Express | ≈ 5 k tokens |
| ★ **Évalué** | [audit-finale](https://github.com/RoxaneGall/audit-finale) | Plateforme de covoiturage de campus, **dépôt de référence, lu en premier par le jury** | Node.js, Express, EJS | ≈ 4 k tokens |

« Commence par audit-00, garde du temps pour les deux dépôts évalués. »

## Les trois axes (pistes données par l'orga)

**Accessibilité**
- images sans attribut `alt`
- champs de formulaire sans label
- hiérarchie de titres incohérente
- contrastes insuffisants
- éléments inutilisables au clavier

**Sécurité**
- secrets et clés d'API commités
- dépendances vulnérables ou abandonnées
- entrées utilisateur non validées
- injections (SQL, commandes, XSS)
- configurations trop permissives

**Green IT**
- images et assets trop lourds
- dépendances obèses pour trois fonctions
- requêtes réseau inutiles ou répétées
- boucles et traitements coûteux
- polices et scripts tiers superflus

## Ce qu'on livre (obligatoire)

- [ ] Le code de l'agent / du workflow agentique, dans un dépôt GitHub
- [ ] Le rapport généré par les agents sur **audit-finale**, commité dans ce dépôt
- [ ] Le rapport généré par les agents sur **audit-05-piscine**, commité dans ce dépôt

Format du rapport **libre** (Markdown, tableau, JSON, HTML…). Rapports sur les autres dépôts facultatifs.
**Pas de démo ni de présentation** : le jury évalue le dépôt tel qu'il est au **dernier commit poussé avant 17h00**.

## Les règles

1. **L'outil d'IA est libre** : Codex, Claude, un modèle local…
2. **Stack locale offerte** : Ollama + `qwen3.5:4b` (seule stack dépannée sur place).
3. **Pas d'excuse de setup** : « j'ai plus de tokens » n'est pas accepté.
4. **Le harness est libre** : OpenCode, Hermes, ou tout autre.
5. **Les trois axes comptent** : le rapport couvre les trois.
6. **Le rendu** : dernier commit avant 17h00, code des agents + résultats des prompts.

## Déroulé

| Heure | Étape |
|-------|-------|
| 9h00 | Accueil & café |
| 9h30 | Briefing (sujet, règles, critères) |
| 10h00 | Formation des équipes |
| 10h30 | Développement : d'abord un agent qui lit le dépôt et sort quelque chose |
| 12h30 | Pause déjeuner |
| 13h30 | Développement, dernière ligne droite |
| **17h00** | **Fin des commits et rendu** |
| 17h30 | Résultats & clôture |

## Conseils de terrain (orga)

1. **Commence petit** : un axe, un dépôt minuscule, un rapport de trois lignes.
2. **Teste tôt, teste souvent** : un agent qui tourne à 11h vaut mieux qu'un agent parfait à 16h.
3. **Petit modèle, petites tâches** : une seule tâche courte à la fois (un fichier, un axe), le code enchaîne les étapes.
4. **Surveille la mémoire** (`ollama ps`).
5. Donne les règles aux agents **en petites listes vérifiables** : « Vérifie que chaque image a un attribut alt » marche mieux que « vérifie l'accessibilité ».
