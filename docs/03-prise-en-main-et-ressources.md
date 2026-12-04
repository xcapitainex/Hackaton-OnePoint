# Prise en main (stack locale proposée) et ressources

> Source : pages `prise-en-main` et `ressources` du site du sujet. Copies brutes dans [`site-source/`](site-source/).

## Stack locale proposée : Ollama + qwen3.5:4b + OpenCode

Facultative (l'outil d'IA est libre). Modèle de 4,7 Go en mémoire, tourne sur un portable courant, GPU non obligatoire.

1. **Ollama** : https://ollama.com/download (Linux : `curl -fsSL https://ollama.com/install.sh | sh`), vérifier avec `ollama --version`.
2. **Modèle** : `ollama pull qwen3.5:4b` puis `ollama run qwen3.5:4b` (`/bye` pour sortir). `ollama ps` montre ~4,7 Go.
3. **Contexte** : 64 000 tokens, cache KV compressé q8_0 :
   ```bash
   export OLLAMA_CONTEXT_LENGTH=65536
   export OLLAMA_KV_CACHE_TYPE=q8_0
   export OLLAMA_FLASH_ATTENTION=1
   ollama serve
   ```
   (Windows : `setx …` ; macOS : `launchctl setenv …`, puis relancer Ollama.)
4. **Harness OpenCode** : `curl -fsSL https://opencode.ai/v2/install | bash` (Windows : `npm install -g @opencode/cli`). Créer à la racine du projet un `opencode.json` :
   ```json
   {
     "$schema": "https://opencode.ai/config.json",
     "providers": {
       "ollama": {
         "settings": {
           "baseURL": "http://127.0.0.1:11434/v1",
           "headerTimeout": false,
           "chunkTimeout": false
         },
         "models": {
           "qwen3.5:4b": { "name": "qwen3.5:4b", "body": { "reasoning_effort": "none" } }
         }
       }
     }
   }
   ```
   Sans ce fichier, OpenCode abandonne au bout de 5 minutes (« Timed out waiting for response headers »). La première réponse peut prendre plus de 5 minutes sans GPU (OpenCode envoie plus de 10 000 tokens d'instructions).
5. **Premier essai** : `cd mon-petit-projet && opencode`, puis le prompt « Fais l'inventaire des fichiers de ce dépôt, puis liste trois problèmes d'accessibilité dans les pages HTML. »

Dépannage : « model not found » → relancer `ollama pull` ; modèle lent → fermer le navigateur ; OpenCode abandonne → `opencode.json` manquant.

## Référentiels

**Accessibilité**
- [RGAA](https://accessibilite.numerique.gouv.fr/) : référentiel français, 106 critères testables
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) : standard international du W3C
- [MDN Accessibilité](https://developer.mozilla.org/fr/docs/Web/Accessibility)

**Sécurité**
- [OWASP Top 10](https://owasp.org/Top10/)
- [OWASP Cheat Sheets](https://cheatsheetseries.owasp.org/)
- [gitleaks](https://github.com/gitleaks/gitleaks) : secrets commités
- [Semgrep](https://semgrep.dev/docs/) : analyse statique open source

**Green IT**
- [RGESN](https://ecoresponsable.numerique.gouv.fr/publications/referentiel-general-ecoconception/) : référentiel d'écoconception français
- [Les 115 bonnes pratiques](https://github.com/cnumr/best-practices) (CNUMR)
- [EcoIndex](https://www.ecoindex.fr/)

**Outils** : [Ollama](https://github.com/ollama/ollama) · [OpenCode docs](https://opencode.ai/docs) · [bibliothèque de modèles Ollama](https://ollama.com/search)
