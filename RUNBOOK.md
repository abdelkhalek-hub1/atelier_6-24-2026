# BPMN Process Analyser & Optimizer — Runbook

> **Version** : 1.0.0 | **Date** : 2026-06-24 | **Référentiel** : https://github.com/abdelkhalek-hub1/atelier_6-24-2026

---

## Table des matières

1. [Vue d'ensemble](#1-vue-densemble)
2. [Architecture du pipeline](#2-architecture-du-pipeline)
3. [Prérequis et démarrage](#3-prérequis-et-démarrage)
4. [Gestion des incidents](#4-gestion-des-incidents)
5. [Kill-Switch d'urgence](#5-kill-switch-durgence)
6. [Procédure de rollback](#6-procédure-de-rollback)
7. [Surveillance et métriques](#7-surveillance-et-métriques)
8. [FAQ opérationnelle](#8-faq-opérationnelle)

---

## 1. Vue d'ensemble

L'agent **BPMN Process Analyser & Optimizer** est un pipeline Langflow (v1.7.0) qui :

1. **Ingère** des documents de processus métier (PDF, DOCX, TXT)
2. **Modélise** le processus en diagramme Mermaid/BPMN via Groq LLM + Python REPL
3. **Analyse** le diagramme pour identifier goulots d'étranglement et étapes redondantes
4. **Livre** le rapport en français par Gmail et Google Docs (via Composio + Agent Gemini)

| Composant | Technologie | Version |
|-----------|------------|---------|
| Plateforme | Langflow | 1.7.0 |
| LLM 1 (extraction) | Groq llama-3.1-8b-instant | — |
| LLM 2 (analyse) | Groq llama-3.3-70b-versatile | — |
| Agent final | Gemini Flash Latest (Google AI) | — |
| Intégrations | Composio (Gmail + Google Docs) | — |

---

## 2. Architecture du pipeline

```
┌─────────────────────────────────────────────────────────────────────┐
│  ENTRÉES : File-CcQZL (document) + File-QsFHQ (planification)       │
│            File-eJrpx (processus brut)                              │
└───────────────────────┬─────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────────────┐
│  ÉTAPE 1 – Extraction BPMN                                          │
│  Prompt Template-v1KIi → GroqModel-CsiY2 (llama-3.1-8b-instant)   │
│  → SaveToFile-Jjdty (sauvegarde brute)                             │
└───────────────────────┬─────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────────────┐
│  ÉTAPE 2 – Génération diagramme Mermaid                             │
│  Prompt Template-ewfw6 → PythonREPL-OdRRf (génère .mmd)           │
│  → ParserComponent-xA6hX → Prompt Template-oung8                   │
│  → PythonREPL-FkIHQ (encode base64) → TypeConverter               │
│  Sortie : URL mermaid.ink                                           │
└───────────────────────┬─────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────────────┐
│  ÉTAPE 3 – Analyse BPM                                              │
│  Prompt Template-A6dKT → GroqModel-77PXd (llama-3.3-70b, T=0.1)  │
│  Sortie : rapport structuré (goulots + 5 recommandations)          │
└───────────────────────┬─────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────────────┐
│  ÉTAPE 4 – Livraison du rapport                                     │
│  Prompt Template-UVt7O → Agent-lFt3Q (Gemini flash-latest)        │
│  Outils : ComposioGmail + ComposioGoogleDocs                       │
│  Sorties : Email envoyé + Google Doc créé                           │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 3. Prérequis et démarrage

### Variables d'environnement requises

| Variable | Rôle | Où la configurer |
|----------|------|-----------------|
| `GROQ_API_KEY` | Accès aux modèles Groq (llama-3.1 et llama-3.3) | Dashboard Groq Console |
| `GOOGLE_API_KEY` | Accès à Gemini Flash (agent final) | Google Cloud Console |
| `COMPOSIO_API_KEY` | OAuth2 Gmail + Google Docs | Dashboard Composio |

### Démarrage normal

```bash
# Cloner le dépôt
git clone https://github.com/abdelkhalek-hub1/atelier_6-24-2026.git
cd atelier_6-24-2026

# Vérifier la version en production
git tag  # doit afficher v1.0.0

# Lancer Langflow
langflow run --host 0.0.0.0 --port 7860

# Importer le flow
# Interface Langflow > Import > mermaid (4).json
```

### Vérification de santé

Avant toute exécution :
- [ ] Clés API actives et non expirées
- [ ] Connexion Composio Gmail/Google Docs fonctionnelle
- [ ] Langflow v1.7.0 opérationnel
- [ ] Fichiers d'entrée disponibles (document + planification + processus brut)

---

## 4. Gestion des incidents

### Classification des incidents

| Sévérité | Critères | Temps de réponse | Escalade |
|----------|----------|-----------------|----------|
| P1 – Critique | Agent bloqué, données perdues, fuite API key | < 15 min | Immédiate |
| P2 – Majeur | LLM timeout, rapport non livré, Composio KO | < 1 heure | Si non résolu en 2h |
| P3 – Mineur | Diagramme mal formaté, erreur JSON partielle | < 4 heures | Si récurrent |
| P4 – Cosmétique | Mise en forme du rapport, lien BPMN cassé | < 24 heures | Non requise |

---

### Scénario 1 — Erreur JSON lors de l'extraction BPMN

**Symptôme** : `PythonREPLComponent-OdRRf` renvoie `Erreur JSON : <message>` / `steps = []`

**Cause probable** : Le LLM Groq n'a pas renvoyé un JSON valide (hallucination de format).

**Résolution** :
```
1. Vérifier le prompt dans Prompt Template-ewfw6
2. Augmenter la rigueur du prompt : ajouter "Réponds UNIQUEMENT avec du JSON valide, sans texte avant ni après."
3. Relancer le flow
4. Si persistant : basculer le modèle vers llama-3.3-70b-versatile (plus fiable sur le format JSON)
```

---

### Scénario 2 — Timeout Groq API

**Symptôme** : Le nœud GroqModel ne répond pas / erreur 429 (rate limit) ou 504 (timeout)

**Résolution** :
```
1. Vérifier le statut de l'API Groq : https://status.groq.com
2. Attendre 60 secondes avant de relancer
3. Si erreur 429 : réduire la fréquence des exécutions (quota quotidien épuisé)
4. Fallback : utiliser le modèle alternatif disponible dans le dropdown
   - llama-3.1-8b-instant ↔ llama-3.3-70b-versatile
```

---

### Scénario 3 — Échec de livraison Composio (Gmail/Google Docs)

**Symptôme** : L'agent `Agent-lFt3Q` échoue sur les outils Composio, erreur 401 ou 403

**Résolution** :
```
1. Se connecter au dashboard Composio : https://app.composio.dev
2. Vérifier que l'intégration Gmail est active et le token non expiré
3. Reconnecter le compte Google si nécessaire (ré-OAuth2)
4. Vérifier les scopes : gmail.send + documents requis
5. Tester en mode dégradé : désactiver Google Docs, livrer uniquement par Gmail
6. Si bloqué : télécharger le rapport manuellement depuis SaveToFile-Jjdty
```

---

### Scénario 4 — URL mermaid.ink invalide

**Symptôme** : L'URL générée renvoie une erreur d'image ou est vide

**Cause probable** : Le code Mermaid généré contient des caractères invalides ou le diagramme est trop complexe.

**Résolution** :
```
1. Extraire le code Mermaid depuis /tmp/diagram.mmd (sortie PythonREPL)
2. Tester manuellement sur https://mermaid.live
3. Corriger la syntaxe (caractères spéciaux dans les labels de nœuds)
4. Relancer uniquement le segment Mermaid en injectant le JSON corrigé
```

---

### Scénario 5 — Clé API compromise ou expirée

**Symptôme** : Erreurs 401 sur Groq, Google ou Composio

**Résolution** :
```
URGENT — voir Section 5 Kill-Switch
1. Révoquer immédiatement la clé compromise
2. Générer une nouvelle clé
3. Mettre à jour la configuration dans Langflow (champ api_key du composant concerné)
4. Ne PAS commiter les clés dans Git (utiliser des variables d'environnement)
```

---

## 5. Kill-Switch d'urgence

> [!CAUTION]
> Le kill-switch stoppe **immédiatement** l'agent. Toute exécution en cours sera interrompue et les données non sauvegardées seront perdues.

### Niveau 1 — Arrêt du flow (Langflow UI)

```
Interface Langflow > Ouvrir le flow "BPMN Process Analyser" 
> Cliquer sur le bouton ■ Stop (coin supérieur droit)
```

**Effet** : Interrompt l'exécution courante. L'agent peut être relancé.

---

### Niveau 2 — Désactivation des API

**Groq (arrêt LLM)** :
```
1. https://console.groq.com/keys
2. Sélectionner la clé → Désactiver ou Supprimer
3. Les nœuds GroqModel retourneront des erreurs 401
```

**Google AI (arrêt Agent Gemini)** :
```
1. https://console.cloud.google.com/apis/credentials
2. Sélectionner la clé API → Désactiver
```

**Composio (arrêt Gmail + Google Docs)** :
```
1. https://app.composio.dev/settings/api-keys
2. Révoquer la clé API Composio
```

---

### Niveau 3 — Arrêt complet de l'infrastructure

```bash
# Stopper le service Langflow
pkill -f "langflow run"

# Ou si déployé en Docker
docker stop <nom_conteneur_langflow>

# Vérification
ps aux | grep langflow
```

---

### Matrice de décision Kill-Switch

| Situation | Action recommandée |
|-----------|-------------------|
| Comportement inattendu de l'agent | Niveau 1 (Stop UI) |
| Envoi d'emails non autorisés | Niveaux 1 + 2 (Composio) |
| Suspicion de fuite de données | Niveaux 1 + 2 + 3 |
| Clé API compromise | Niveau 2 immédiat + rotation de clé |
| Dépassement de quota critique | Niveau 2 (API concernée) |

---

## 6. Procédure de rollback

### Rollback vers v1.0.0 (version stable)

```bash
# Vérifier l'historique des tags
git log --oneline --tags

# Revenir sur le tag v1.0.0
git checkout v1.0.0

# Vérifier les fichiers de la version stable
git show v1.0.0 --stat
```

### Rollback du flow Langflow

```bash
# Le flow versionné est dans mermaid (4).json
# Pour restaurer la version 1.0.0 du flow :
git show v1.0.0:"mermaid (4).json" > flow_restore.json

# Puis dans l'interface Langflow :
# Supprimer le flow actuel > Import > flow_restore.json
```

### Rollback des prompts

Les prompts critiques sont versionnés dans `prompts/` :

```bash
# Restaurer le prompt d'extraction BPMN (v1.0.0)
git show v1.0.0:prompts/extraction_bpmn.txt

# Restaurer le prompt d'analyse BPM
git show v1.0.0:prompts/analyse_bpm.txt

# Restaurer le prompt système agent
git show v1.0.0:prompts/system_agent.txt
```

### Rollback de configuration

```bash
# Restaurer la configuration
git show v1.0.0:config.json > config_restore.json

# Comparer la configuration actuelle vs v1.0.0
git diff v1.0.0 config.json
```

### Procédure complète de rollback (incident P1)

```
1. [ ] STOP — Activer le kill-switch Niveau 1
2. [ ] NOTIFIER l'équipe de l'incident
3. [ ] IDENTIFIER le commit fautif : git log --oneline -10
4. [ ] REVERTIR vers v1.0.0 : git checkout v1.0.0
5. [ ] IMPORTER le flow restauré dans Langflow
6. [ ] VALIDER les prompts et configurations
7. [ ] TESTER sur un document de test avant remise en production
8. [ ] DOCUMENTER l'incident et les actions correctives
9. [ ] REPRENDRE la production après validation
```

### Test de validation post-rollback

```
Document test : utiliser un processus simple de 3-5 étapes
Critères de succès :
  ✓ JSON d'extraction valide et parseable
  ✓ Diagramme Mermaid généré sans erreur
  ✓ URL mermaid.ink accessible
  ✓ Rapport BPM contenant les 5 rubriques attendues
  ✓ Email Gmail envoyé correctement
  ✓ Google Doc créé avec le contenu du rapport
```

---

## 7. Surveillance et métriques

### Indicateurs clés à surveiller

| Métrique | Seuil d'alerte | Action |
|----------|---------------|--------|
| Taux d'erreur JSON extraction | > 20% | Revoir le prompt d'extraction |
| Latence Groq API | > 30 secondes | Vérifier statut Groq, réduire complexité |
| Taux d'échec livraison Composio | > 10% | Renouveler tokens OAuth2 |
| Taux de succès global pipeline | < 80% | Escalade P2 |
| Quota API Groq restant | < 20% | Réduire fréquence d'exécution |

### Logs à conserver

```
Langflow trace logs → lfx/log/
Groq API response times → Dashboard Groq Console
Composio delivery logs → Dashboard Composio > Activity
```

---

## 8. FAQ opérationnelle

**Q : Le diagramme BPMN est vide ou ne contient qu'un nœud. Pourquoi ?**
> R : Le JSON retourné par Groq est malformé ou ne contient pas le champ `steps`. Vérifier la sortie raw de `GroqModel-CsiY2` et ajuster le prompt pour forcer le format JSON avec les champs `id`, `step`, `type`.

**Q : Le rapport en français mentionne des éléments incorrects du processus.**
> R : Le contexte BPMN passé au second Groq est tronqué. Vérifier la longueur du diagramme Mermaid et la capacité du contexte de `llama-3.3-70b-versatile` (128k tokens).

**Q : L'agent Gemini boucle à l'infini (max_iterations = 15).**
> R : La limite de 15 itérations est configurée dans `Agent-lFt3Q`. Si l'agent atteint cette limite, il s'arrête automatiquement. Vérifier le system_prompt et les outils Composio disponibles.

**Q : Comment changer le destinataire de l'email ?**
> R : Le destinataire est configuré dans le system_prompt du nœud `Prompt Template-UVt7O`. Modifier le champ `rapport` avant d'exécuter le flow.

**Q : Peut-on exécuter le pipeline sans Composio (mode dégradé) ?**
> R : Oui. Déconnecter `ComposioGmailAPIComponent-eK7Cs` et `ComposioGoogleDocsAPIComponent-Nrr39` de l'Agent. Le rapport sera disponible uniquement via `SaveToFile-Jjdty` (fichier local).

---

*Runbook maintenu par l'équipe ATELIER 6-24-2026 — Dernière mise à jour : 2026-06-24*
