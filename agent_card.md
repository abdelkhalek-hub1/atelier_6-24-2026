# Fiche d'Identité de l'Agent (Agent Card)
## BPMN Process Analyser & Optimizer v1.0.0

Cette fiche d'identité documente de manière exhaustive l'architecture, la configuration et le pipeline de traitement de l'agent Langflow **BPMN Process Analyser & Optimizer**. Cet agent automatise l'ingestion de documents de processus métier, en extrait les étapes sous forme de diagramme BPMN/Mermaid, l'analyse pour proposer des optimisations, puis livre le rapport final par email (Gmail) et via un document partagé (Google Docs).

---

## 📋 Informations Générales

| Métadonnée | Valeur |
| :--- | :--- |
| **Nom de l'Agent** | BPMN Process Analyser & Optimizer |
| **Version** | `1.0.0` |
| **Description** | Ingestion de documents, modélisation BPMN, génération de diagrammes Mermaid (via python), analyse d'optimisation BPM (goulots, étapes inutiles, 5 recommandations) et livraison automatisée Gmail/Google Docs. |
| **Dépôt Git** | https://github.com/abdelkhalek-hub1/atelier_6-24-2026 |
| **Langflow Flow ID** | `0c6bdf59-f933-4464-a554-f9c84deb6678` |
| **Version de Langflow** | `1.7.0` |
| **Licence** | MIT |
| **Auteur/Référent** | Abdelkhalek |

---

## 🛠️ Architecture du Workflow Langflow (Mermaid)

Voici le schéma complet des nœuds et des connexions au sein du workflow Langflow :

```mermaid
flowchart TD
    subgraph Ingestion & Evaluation
        F_CcQZL["Read File: Document<br>(File-CcQZL)"]
        F_QsFHQ["Read File: Planification<br>(File-QsFHQ)"]
        PT_v1KIi["Prompt Template: Evaluation<br>(Prompt Template-v1KIi)"]
        GM_CsiY2["GroqModel: Telemetry<br>(llama-3.1-8b-instant)"]
    end

    subgraph Extraction du Processus
        F_eJrpx["Read File: Process Doc<br>(File-eJrpx)"]
        GM_W7Bee["GroqModel: Extract Steps JSON<br>(llama-3.1-8b-instant)"]
        S_Jjdty["Save To File (Local TXT)<br>(SaveToFile-Jjdty)"]
    end

    subgraph Generation Diagramme BPMN
        PT_ewfw6["Prompt Template: Convert to Script<br>(Prompt Template-ewfw6)"]
        PI_OdRRf["Python Interpreter: Run Generator<br>(PythonREPLComponent-OdRRf)"]
        P_xA6hX["Parser<br>(ParserComponent-xA6hX)"]
        PT_oung8["Prompt Template: Base64 Script<br>(Prompt Template-oung8)"]
        PI_FkIHQ["Python Interpreter: Run Encoder<br>(PythonREPLComponent-FkIHQ)"]
        TC_bTUdc["Type Converter: Message<br>(TypeConverterComponent-bTUdc)"]
    end

    subgraph Analyse Métier (BPM)
        PT_A6dKT["Prompt Template: Combine Report<br>(Prompt Template-A6dKT)"]
        GM_77PXd["GroqModel: BPM Analysis<br>(llama-3.3-70b-versatile)"]
    end

    subgraph Livraison Automatisée
        PT_UVt7O["Prompt Template: Delivery System<br>(Prompt Template-UVt7O)"]
        A_lFt3Q["Agent: Delivery Orchestrator<br>(gemini-flash-latest)"]
        TC_eK7Cs["Composio: Gmail Tool<br>(ComposioGmailAPIComponent-eK7Cs)"]
        TC_Nrr39["Composio: Google Docs Tool<br>(ComposioGoogleDocsAPIComponent-Nrr39)"]
    end

    %% Ingestion & Evaluation
    F_CcQZL -->|document_content| PT_v1KIi
    F_QsFHQ -->|planification| PT_v1KIi
    PT_v1KIi -->|prompt| GM_CsiY2

    %% Extraction
    F_eJrpx -->|message| GM_W7Bee
    GM_W7Bee -->|text_output| S_Jjdty
    GM_W7Bee -->|text_output| PT_ewfw6

    %% Mermaid Pipeline
    PT_ewfw6 -->|prompt| PI_OdRRf
    PI_OdRRf -->|results| P_xA6hX
    P_xA6hX -->|parsed_text| PT_oung8
    P_xA6hX -->|parsed_text| PT_A6dKT

    %% Base64 & URL
    PT_oung8 -->|prompt| PI_FkIHQ
    PI_FkIHQ -->|results| TC_bTUdc
    TC_bTUdc -->|message_output| PT_A6dKT

    %% Analyse & Rapport
    PT_A6dKT -->|prompt| GM_77PXd
    GM_77PXd -->|text_output| PT_UVt7O

    %% Livraison
    PT_UVt7O -->|prompt| A_lFt3Q
    TC_eK7Cs -->|component_as_tool| A_lFt3Q
    TC_Nrr39 -->|component_as_tool| A_lFt3Q
```

---

## ⚙️ Configuration Détaillée des Nœuds du Workflow

### 1. Ingestion & Évaluation Télémétrique

Ce sous-système évalue la conformité des planifications générées par rapport au document de référence originel.

#### Nœud : `Prompt Template-v1KIi`
* **Type** : `Prompt Template`
* **Template** :
  ```text
  PDF (DOCUMENT DE RÉFÉRENCE) :
  {document_content}

  PLANIFICATION (STEPS BPMN GÉNÉRÉS) :
  {planification}
  ```

#### Nœud : `GroqModel-CsiY2`
* **Type** : `GroqModel`
* **Modèle** : `llama-3.1-8b-instant`
* **Température** : `0.1`
* **Prompt Système** :
  ```text
  Tu es un évaluateur expert. Tu reçois un document PDF de référence et une planification (steps BPMN) générée par un LLM à partir de ce document.

  Calcule une télémétrie selon 3 critères, chacun noté de 0 à 10 :

  - exactitude : la planification correspond-elle correctement au contenu du PDF (bon contenu, bon typage start/task/gateway/end) ?
  - fidelite : la planification couvre-t-elle l'ensemble du processus sans étape manquante ni inventée ?
  - latence : la planification est-elle concise et bien structurée, sans redondance ?

  Réponds UNIQUEMENT avec un JSON valide, format exact :
  {
    "exactitude": 0,
    "fidelite": 0,
    "latence": 0
  }

  Aucun texte avant ou après le JSON.
  ```

---

### 2. Extraction du Processus

Ce bloc ingère le document brut du processus et en extrait les étapes séquentielles sous une forme hautement structurée.

#### Nœud : `GroqModel-W7Bee`
* **Type** : `GroqModel`
* **Modèle** : `llama-3.1-8b-instant`
* **Température** : `0.1`
* **Prompt Système** :
  ```text
  Tu es un expert en modélisation de processus métier (BPMN).

  Voici la description d'un processus médical extrait d'un document :

  {document_content}

  À partir de ce texte, identifie les étapes principales du processus et génère-les sous forme de JSON STRICT, sans aucun texte avant ou après, format exact :

  [
    {"id": 1, "step": "Nom de l'étape", "type": "start"},
    {"id": 2, "step": "Nom de l'étape", "type": "task"},
    {"id": 3, "step": "Nom de l'étape", "type": "gateway"},
    {"id": 4, "step": "Nom de l'étape", "type": "task"},
    {"id": 5, "step": "Nom de l'étape", "type": "end"}
  ]

  Règles :
  - "type" doit être uniquement : "start", "task", "gateway" ou "end"
  - Le premier élément doit être "start" et le dernier "end"
  - Chaque décision/condition du texte (ex: "Si... alors...") doit être représentée par un "gateway"
  - Garde des noms d'étapes courts et clairs (5-8 mots maximum)
  - Entre 8 et 14 étapes maximum
  - Réponds UNIQUEMENT avec le JSON, aucune explication, aucun ```json
  ```

#### Nœud : `SaveToFile-Jjdty`
* **Type** : `SaveToFile`
* **Fichier Cible** : `/tmp/newrapport77` (format local `txt`, mode d'écriture `append`)

---

### 3. Pipeline de Génération du Diagramme Mermaid

Ce pipeline convertit le JSON produit par le LLM en un script de flowchart Mermaid valide, l'exécute, l'encode en Base64, et crée un lien dynamique vers l'API `mermaid.ink`.

#### Nœud : `Prompt Template-ewfw6` (Générateur de code Python)
* **Type** : `Prompt Template`
* **Template** :
  ```python
  import json
  # Sortie dynamique du LLM "Process Designer"
  llm_output = """{result}"""
  try:
      steps = json.loads(llm_output)
  except Exception as e:
      print("Erreur JSON :", str(e))
      steps = []
  mermaid = "flowchart TD\n"
  for i, current in enumerate(steps):
      node_id = current["id"]
      label = current["step"]
      node_type = current["type"]
      if node_type in ("start", "end"):
          node_def = f'{node_id}(["{label}"])'
      elif node_type == "gateway":
          node_def = f'{node_id}{{{{"{label}"}}}}'
      else:
          node_def = f'{node_id}["{label}"]'
      mermaid += f"    {node_def}\n"
      if i < len(steps) - 1:
          next_id = steps[i + 1]["id"]
          mermaid += f"    {node_id} --> {next_id}\n"
  print(mermaid)
  with open("/tmp/diagram.mmd", "w") as f:
      f.write(mermaid)
  print("Diagramme Mermaid (BPMN) généré avec succès")
  ```

#### Nœud : `PythonREPLComponent-OdRRf` (Exécution de la génération Mermaid)
* **Type** : `PythonREPLComponent`
* **Imports globaux** : `json,pandas,math`
* **Entrée de code** : prend le prompt template évalué contenant le JSON dynamique pour le compiler en script flowchart Mermaid.

#### Nœud : `ParserComponent-xA6hX`
* **Type** : `ParserComponent`
* **Mode** : `Parser`
* **Template** : `{result}`

#### Nœud : `Prompt Template-oung8` (Encodeur Base64 pour Mermaid.ink)
* **Type** : `Prompt Template`
* **Template** :
  ```python
  import base64

  raw_input = """{result}"""

  # Enlever la dernière ligne parasite et nettoyer
  lines = raw_input.strip().split("\n")
  mermaid_code = "\n".join(lines[:-1]).strip()

  graphbytes = mermaid_code.encode("utf8")
  base64_bytes = base64.urlsafe_b64encode(graphbytes)
  base64_string = base64_bytes.decode("ascii")

  image_url = f"https://mermaid.ink/img/{base64_string}"

  print(image_url)
  ```

#### Nœud : `PythonREPLComponent-FkIHQ` (Exécution de l'encodeur Base64)
* **Type** : `PythonREPLComponent`
* **Imports globaux** : `base64`

---

### 4. Analyse Métier (BPM)

Ce module fusionne le code textuel du diagramme Mermaid et le lien de l'image pour produire l'analyse d'optimisation métier.

#### Nœud : `Prompt Template-A6dKT`
* **Type** : `Prompt Template`
* **Template** :
  ```text
  STRUCTURE BPMN :
  {resultBPMN}

  LIEN DU DIAGRAMME BPMN :
  {result}
  ```

#### Nœud : `GroqModel-77PXd` (Modèle d'analyse)
* **Type** : `GroqModel`
* **Modèle** : `llama-3.3-70b-versatile` (ou `llama-3.1-8b-instant` selon environnement de fallback)
* **Température** : `0.1`
* **Prompt Système** :
  ```text
  Tu es un Analyste Métier expert en optimisation de processus (Business Process Management).

  Tu reçois un document décrivant un processus, ainsi que sa structure modélisée en diagramme BPMN (format Mermaid flowchart).

  Ta mission :
  1. Identifie les goulots d'étranglement (étapes qui ralentissent le processus, créent des attentes, ou des risques d'erreur).
  2. Identifie les étapes inutiles ou redondantes qui pourraient être supprimées ou fusionnées.
  3. Propose EXACTEMENT 5 conseils concrets et actionnables pour améliorer ce processus.

  Format de réponse :

  GOULOTS D'ÉTRANGLEMENT IDENTIFIÉS :
  - [liste]

  ÉTAPES INUTILES OU REDONDANTES :
  - [liste]

  5 RECOMMANDATIONS CONCRÈTES :
  1. [recommandation 1]
  2. [recommandation 2]
  3. [recommandation 3]
  4. [recommandation 4]
  5. [recommandation 5]

  Réponds en français, de manière structurée et concise. envoyer aussi le lien de BPMN dans le rapport
  ```

---

### 5. Livraison Automatisée (Agent Gemini + Composio)

L'Agent final utilise des intégrations d'outils externes tierces via Composio pour envoyer l'analyse par Gmail et synchroniser le rapport dans Google Docs.

#### Nœud : `Prompt Template-UVt7O` (Instructions de livraison)
* **Type** : `Prompt Template`
* **Template** :
  ```text
  You are an assistant that sends email notifications with process analysis reports and saves them to Google Docs.

  When a process analysis report is provided:
  - extract the process name
  - extract the bottlenecks identified
  - extract the recommendations
  - use the Gmail tool to send a summary email
  - use the Google Docs tool to append/update the report content in the existing document

  recipient_email: HAFSSACHIHANI@GMAIL.COM
  google_doc_id: 1zAw-LixzmjgOLXX0j2-Dzpjvxz1Zq5ic8y-j2Ifti3k

  Email format:
  Subject: Rapport d'Analyse de Processus BPMN

  Body:
  Bonjour,

  Voici le rapport d'analyse du processus métier généré automatiquement.

  {rapport}

  Cordialement,
  Agent d'Analyse BPMN

  Google Docs action:
  - document_id: 1zAw-LixzmjgOLXX0j2-Dzpjvxz1Zq5ic8y-j2Ifti3k
  - content to insert: {rapport}
  ```

#### Nœud : `Agent-lFt3Q`
* **Type** : `Agent` (ReAct Framework)
* **LLM Core** : `gemini-flash-latest` (Google AI)
* **Température** : `0.1`
* **Limites d'exécution** : `max_iterations: 15`, `max_retries: 5`, `timeout: 700`
* **Outils connectés** :
  1. `ComposioGmailAPIComponent-eK7Cs` (Envoi Gmail via OAuth2)
  2. `ComposioGoogleDocsAPIComponent-Nrr39` (Modifications Google Docs via OAuth2)

---

## 🔑 Variables d'Environnement et Secrets Requis

Pour déployer et exécuter ce workflow Langflow localement ou en production, les variables d'environnement suivantes doivent être définies dans votre fichier `.env` :

```bash
# Clés API pour les Modèles LLM
GROQ_API_KEY="votre_cle_api_groq"
GOOGLE_API_KEY="votre_cle_api_google_generative_ai"

# Configuration et Authentification Composio
COMPOSIO_API_KEY="votre_cle_api_composio"
# Note: Les connexions Gmail et Google Docs doivent être configurées et 
# associées à l'entité 'default' sur le portail Composio.
```

---

## 📦 Dépendances Python Requises

Les dépendances de la solution sont listées dans la configuration de l'environnement Langflow :

* `langchain_experimental` (v`0.3.4`)
* `langchain_core` (v`0.3.80`)
* `pydantic` (v`2.11.10`)
* `pandas` (v`2.2.3`)
* `orjson` (v`3.10.15`)
* `fastapi` (v`0.123.0`)
* `boto3` (v`1.40.61`)
* `google` (v`2.28.1`)
* `googleapiclient` (v`2.154.0`)
* `lfx` (Composants natifs de Langflow)

---

## 🚨 Mécanisme d'Arrêt d'Urgence (Kill-Switch)

1. **Niveau 1 : Arrêt du Pipeline** : Interrompre le flux en cours d'exécution directement depuis l'interface d'administration Langflow en cliquant sur le bouton d'arrêt rouge.
2. **Niveau 2 : Révocation des Accès LLM** : Désactiver/révoquer temporairement la clé `GROQ_API_KEY` ou `GOOGLE_API_KEY` sur leurs consoles respectives (Groq Console / Google Cloud Console).
3. **Niveau 3 : Révocation Composio** : Révoquer l'autorisation OAuth2 pour Gmail et Google Docs dans la console d'administration Composio afin de bloquer immédiatement toute tentative d'envoi d'email ou d'accès aux documents.
