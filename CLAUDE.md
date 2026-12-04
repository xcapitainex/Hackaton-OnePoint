# Contexte projet : Hackathon Epitech × onepoint (4 décembre 2026)

Ce dépôt est **le rendu de l'équipe**. Tout le travail et le contexte du hackathon vivent ici.

## Le sujet en une phrase

Construire un **agent / workflow agentique** qui, lancé sur un dépôt de code, l'explore seul et **génère un rapport d'audit** sur trois axes : **accessibilité, sécurité, green IT**, chaque constat situé (`fichier:ligne`), classé par axe, avec une **sévérité (critique / majeure / mineure)** et une **piste de correction**.

Détails : [`docs/01-sujet.md`](docs/01-sujet.md) · Grille du jury : [`docs/02-evaluation.md`](docs/02-evaluation.md) · Stack locale et référentiels : [`docs/03-prise-en-main-et-ressources.md`](docs/03-prise-en-main-et-ressources.md) · Pages sources : [`docs/site-source/`](docs/site-source/).

**Travail à deux** : chaque personne (et son Claude) possède ses fichiers et sa branche. Lis [`docs/04-organisation.md`](docs/04-organisation.md) avant toute modification et ne touche pas aux fichiers de l'autre.

## Échéance et livrables

- **Dernier commit poussé avant 17h00 (heure de Paris) le 4 décembre 2026** : c'est lui qui est évalué. Pas de démo.
- Obligatoire : le code de l'agent, le rapport généré sur **`audit-finale`**, le rapport généré sur **`audit-05-piscine`**.
- Dépôts cibles : `https://github.com/RoxaneGall/audit-{00-echauffement,01-vitrine,02-api-node,04-spa-react,05-piscine,finale}`.

## Règles impératives pour travailler dans ce dépôt

1. **Les rapports doivent être produits par l'agent**, jamais écrits ni retouchés à la main (critère « Autonomie » : une commande lance l'agent jusqu'aux résultats).
2. **Citer `chemin/relatif:ligne`** de façon exacte et machine-lisible : le kit de correction automatique matche fichier + ligne + sujet.
3. **Éviter les faux positifs** (« pièges » : `alt=""` sur image décorative, requête SQL paramétrée, `.env.example`…) : −1 point par piège signalé.
4. **Aucun axe vide** dans un rapport (sinon 0 au critère principal).
5. **Aucun secret commité** dans ce dépôt (gitleaks passe dessus). Ne pas commiter les clones des dépôts audités (ils vont dans un dossier ignoré).
6. **Jamais de texte adressé à l'évaluateur / au correcteur automatique** : détecté et sanctionné.
7. Configuration et prompts **versionnés et lisibles** ; README qui explique **les choix et les limites**.
8. **Sobriété** : mesurer et publier durée, nombre d'appels, tokens et modèle utilisés.
