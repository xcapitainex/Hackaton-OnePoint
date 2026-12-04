"""Accès au modèle : Claude Code en mode headless (`claude -p`).

Chaque appel est une invocation isolée : prompt système dédié (aucun prompt
par défaut de Claude Code), aucun serveur MCP, aucune configuration
utilisateur, sortie JSON validée par un schéma. Par défaut aucun outil n'est
ouvert : l'orchestrateur fournit lui-même le contenu à analyser, ce qui
évite les allers-retours inutiles. Seul le cartographe reçoit des outils en
lecture seule (Read, Glob, Grep) pour explorer le dépôt.

Toutes les consommations (durée, tokens, coût, nombre d'appels) sont
comptabilisées pour le bilan de sobriété publié dans chaque rapport.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import threading
import time
from collections import defaultdict
from pathlib import Path

CLI = os.environ.get("AUDITEUR_CLAUDE_CLI", "claude")


class ErreurLLM(RuntimeError):
    pass


class Statistiques:
    def __init__(self) -> None:
        self._verrou = threading.Lock()
        self.appels = 0
        self.appels_caches = 0
        self.echecs = 0
        self.cout_usd = 0.0
        self.tokens_entree = 0
        self.tokens_sortie = 0
        self.duree_api_ms = 0
        self.par_etape: dict[str, dict] = defaultdict(lambda: {"appels": 0, "tokens_entree": 0, "tokens_sortie": 0,
                                                              "cout_usd": 0.0, "modele": set(), "modele_servi": set()})

    def ajouter(self, etape: str, modele: str, reponse: dict, depuis_cache: bool) -> None:
        u = reponse.get("usage") or {}
        entree = (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0)
        sortie = u.get("output_tokens") or 0
        with self._verrou:
            e = self.par_etape[etape]
            e["modele"].add(modele)
            e["modele_servi"].update(reponse.get("modelUsage") or {})  # identifiant exact (ex. claude-haiku-…)
            if depuis_cache:
                self.appels_caches += 1
                return
            self.appels += 1
            self.cout_usd += reponse.get("total_cost_usd") or 0.0
            self.tokens_entree += entree
            self.tokens_sortie += sortie
            self.duree_api_ms += reponse.get("duration_api_ms") or reponse.get("duration_ms") or 0
            e["appels"] += 1
            e["tokens_entree"] += entree
            e["tokens_sortie"] += sortie
            e["cout_usd"] += reponse.get("total_cost_usd") or 0.0

    def echec(self) -> None:
        with self._verrou:
            self.echecs += 1

    def en_dict(self) -> dict:
        return {
            "appels_modele": self.appels,
            "appels_servis_par_cache": self.appels_caches,
            "echecs": self.echecs,
            "tokens_entree": self.tokens_entree,
            "tokens_sortie": self.tokens_sortie,
            "cout_estime_usd": round(self.cout_usd, 4),
            "duree_cumulee_api_s": round(self.duree_api_ms / 1000, 1),
            "par_etape": {k: v | {"modele": sorted(v["modele"]), "modele_servi": sorted(v["modele_servi"]),
                                  "cout_usd": round(v["cout_usd"], 4)}
                          for k, v in self.par_etape.items()},
        }


class ClientClaude:
    def __init__(self, dossier_cache: Path | None, stats: Statistiques, delai_s: int = 600, budget_appel_usd: float = 1.0):
        if shutil.which(CLI) is None:
            raise ErreurLLM(f"CLI « {CLI} » introuvable : installez Claude Code (https://claude.com/claude-code).")
        self.cache = dossier_cache
        if self.cache:
            self.cache.mkdir(parents=True, exist_ok=True)
        self.stats = stats
        self.delai_s = delai_s
        self.budget_appel_usd = budget_appel_usd

    def appeler(self, *, etape: str, modele: str, systeme: str, message: str, schema: dict,
                outils: list[str] | None = None, cwd: Path | None = None, effort: str | None = None) -> dict:
        """Renvoie la sortie structurée (dict conforme à `schema`)."""
        cle = hashlib.sha256(json.dumps([modele, systeme, message, schema, outils, effort, str(cwd or "")],
                                        ensure_ascii=False).encode()).hexdigest()[:24]
        fichier_cache = self.cache / f"{etape}-{cle}.json" if self.cache else None
        if fichier_cache and fichier_cache.exists():
            reponse = json.loads(fichier_cache.read_text())
            self.stats.ajouter(etape, modele, reponse, depuis_cache=True)
            return reponse["structured_output"]

        cmd = [CLI, "-p", "--model", modele, "--system-prompt", systeme,
               "--output-format", "json", "--json-schema", json.dumps(schema, ensure_ascii=False),
               "--no-session-persistence", "--strict-mcp-config", "--setting-sources", "",
               "--disable-slash-commands", "--max-budget-usd", str(self.budget_appel_usd)]
        if effort:
            cmd += ["--effort", effort]
        if outils:
            cmd += ["--tools", ",".join(outils), "--allowedTools", ",".join(outils)]
        else:
            cmd += ["--tools", ""]

        derniere_erreur = ""
        for tentative in range(2):
            try:
                proc = subprocess.run(cmd, input=message, capture_output=True, text=True,
                                      timeout=self.delai_s, cwd=str(cwd) if cwd else None)
            except subprocess.TimeoutExpired:
                derniere_erreur = f"délai de {self.delai_s} s dépassé"
                continue
            try:
                reponse = json.loads(proc.stdout)
            except json.JSONDecodeError:
                derniere_erreur = (proc.stderr or proc.stdout)[-500:]
                time.sleep(2 + 3 * tentative)
                continue
            sortie = reponse.get("structured_output")
            if reponse.get("is_error") or sortie is None:
                # Dernier recours : le texte de la réponse est parfois le JSON attendu.
                try:
                    sortie = json.loads(reponse.get("result") or "")
                    reponse["structured_output"] = sortie
                except (json.JSONDecodeError, TypeError):
                    self.stats.ajouter(etape, modele, reponse, depuis_cache=False)
                    derniere_erreur = str(reponse.get("result") or reponse.get("subtype"))[:500]
                    time.sleep(2 + 3 * tentative)
                    continue
            self.stats.ajouter(etape, modele, reponse, depuis_cache=False)
            if fichier_cache:
                fichier_cache.write_text(json.dumps(reponse, ensure_ascii=False))
            return sortie
        self.stats.echec()
        raise ErreurLLM(f"[{etape}] échec de l'appel au modèle : {derniere_erreur}")
