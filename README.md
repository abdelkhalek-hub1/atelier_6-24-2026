# BPMN Process Analyser & Optimizer

> Agent Langflow automatisant l'analyse et l'optimisation de processus métier BPMN.

## Description

Ce pipeline Langflow ingère des documents de processus métier, génère automatiquement un diagramme BPMN au format Mermaid, produit un rapport d'analyse structuré avec 5 recommandations actionnables, et livre le tout par Gmail et Google Docs.

## Architecture

```
Document + Planification
        ↓
Groq llama-3.1-8b-instant (Extraction BPMN → JSON)
        ↓
Python REPL (JSON → Mermaid flowchart)
        ↓
Python REPL (Mermaid → URL base64 mermaid.ink)
        ↓
Groq llama-3.3-70b-versatile (Analyse BPM → Rapport FR)
        ↓
Agent Gemini Flash (Livraison Gmail + Google Docs)
```

## Prérequis

- Langflow v1.7.0
- Clé API Groq (`GROQ_API_KEY`)
- Clé API Google (`GOOGLE_API_KEY`)
- Compte Composio avec accès Gmail + Google Docs

## Démarrage rapide

```bash
# Cloner le dépôt
git clone https://github.com/abdelkhalek-hub1/atelier_6-24-2026.git
cd atelier_6-24-2026

# Lancer Langflow
langflow run

# Importer le flow
# Langflow UI > Import > "mermaid (4).json"
```

## Fichiers importants

| Fichier | Description |
|---------|-------------|
| `mermaid (4).json` | Flow Langflow complet (source de vérité) |
| `agent_card.md` | Fiche d'Identité Technique de l'Agent |
| `config.json` | Configuration des modèles et paramètres |
| `RUNBOOK.md` | Procédures opérationnelles, kill-switch, rollback |
| `prompts/` | Prompts versionnés séparément |

## Versioning

- **v1.0.0** : Version initiale stable (2026-06-24)

## Documentation

Voir [RUNBOOK.md](RUNBOOK.md) pour la gestion des incidents et les procédures de rollback.

## Licence

MIT
