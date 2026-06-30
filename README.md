# Chatbot RAG - Dakar Institute of Technology (DIT)

Chatbot intelligent basé sur la technique **RAG (Retrieval-Augmented Generation)** permettant de répondre à des questions sur le programme de la Licence Big Data du Dakar Institute of Technology (DIT). Il combine une API REST FastAPI, un pipeline LangChain, les embeddings et le LLM Google Gemini, ainsi qu'un index vectoriel FAISS.

---

## Table des matières

- [Architecture](#architecture)
- [Technologies utilisées](#technologies-utilisées)
- [Prérequis](#prérequis)
- [Installation](#installation)
- [Configuration](#configuration)
- [Lancer l'application](#lancer-lapplication)
- [Utilisation de l'API](#utilisation-de-lapi)
- [Déploiement avec Docker](#déploiement-avec-docker)
- [Structure du projet](#structure-du-projet)
- [Sécurité](#sécurité)
- [Limitations connues](#limitations-connues)

---

## Architecture

```
Requête utilisateur (question)
        │
        ▼
  [API FastAPI /chat]
        │
        ▼
  [LangChain RetrievalQA]
     ┌──┴──────────────────┐
     ▼                     ▼
[FAISS Vector Store]   [Google Gemini LLM]
(Extraits du PDF)      (gemini-flash-latest)
     │                     │
     └──────────┬──────────┘
                ▼
         Réponse en français
```

**Fonctionnement RAG :**
1. Le PDF `Licence-Big-Data-DIT.pdf` est chargé et découpé en chunks au démarrage du serveur.
2. Chaque chunk est transformé en vecteur via `text-embedding-004` (Google) et stocké dans FAISS.
3. Lors d'une question, les chunks les plus pertinents sont récupérés depuis FAISS.
4. Ces chunks + la question sont envoyés au LLM Gemini qui génère la réponse finale.

---

## Technologies utilisées

| Composant | Technologie |
|---|---|
| Backend API | [FastAPI](https://fastapi.tiangolo.com/) |
| Serveur ASGI | [Uvicorn](https://www.uvicorn.org/) |
| Pipeline LLM | [LangChain](https://python.langchain.com/) |
| LLM | [Google Gemini Flash](https://ai.google.dev/) (`gemini-flash-latest`) |
| Embeddings | Google `text-embedding-004` |
| Base vectorielle | [FAISS](https://faiss.ai/) (CPU) |
| Chargement PDF | `PyPDFLoader` (LangChain Community) |
| Validation données | [Pydantic](https://docs.pydantic.dev/) |
| Conteneurisation | [Docker](https://www.docker.com/) |
| Langage | Python 3.11 |

---

## Prérequis

- Python **3.11+**
- Une clé API Google Generative AI (obtenue sur [Google AI Studio](https://aistudio.google.com/))
- Docker (optionnel, pour le déploiement conteneurisé)
- Le fichier `Licence-Big-Data-DIT.pdf` présent à la racine du projet

---

## Installation

### 1. Cloner / récupérer le projet

```bash
git clone <url-du-repo>
cd chatbot2
```

### 2. Créer un environnement virtuel

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Configuration

### Clé API Google (obligatoire)

La clé API Google doit être définie en variable d'environnement **avant** de lancer l'application.

**Windows (PowerShell) :**
```powershell
$env:GOOGLE_API_KEY = "votre-cle-api-google"
```

**Linux / macOS :**
```bash
export GOOGLE_API_KEY="votre-cle-api-google"
```

**Fichier `.env` (recommandé) :**

Créez un fichier `.env` à la racine du projet :
```env
GOOGLE_API_KEY=votre-cle-api-google
```

> **Important :** Ne commitez jamais votre clé API dans le dépôt Git. Le fichier `.env` est déjà inclus dans `.dockerignore`. Ajoutez-le également à votre `.gitignore`.

---

## Lancer l'application

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

L'API est accessible sur : `http://localhost:8000`

La documentation interactive Swagger est disponible sur : `http://localhost:8000/docs`

---

## Utilisation de l'API

### Endpoint `POST /chat`

Envoie une question au chatbot et reçoit une réponse basée sur le contenu du document DIT.

**URL :** `http://localhost:8000/chat`

**Méthode :** `POST`

**Corps de la requête (JSON) :**
```json
{
  "message": "Quels sont les modules enseignés en Licence Big Data ?"
}
```

**Réponse en cas de succès :**
```json
{
  "response": "La Licence Big Data du DIT comprend les modules suivants : ..."
}
```

**Réponse en cas d'erreur :**
```json
{
  "error": "Description de l'erreur"
}
```

### Exemple avec `curl`

```bash
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"message": "Quelle est la durée de la licence Big Data au DIT ?"}'
```

### Exemple avec Python (`requests`)

```python
import requests

response = requests.post(
    "http://localhost:8000/chat",
    json={"message": "Quels sont les prérequis pour intégrer la licence Big Data ?"}
)
print(response.json())
```

---

## Déploiement avec Docker

### 1. Construire l'image

```bash
docker build -t chatbot-dit .
```

### 2. Lancer le conteneur

```bash
docker run -d \
  -p 8000:8000 \
  -e GOOGLE_API_KEY="votre-cle-api-google" \
  --name chatbot-dit \
  chatbot-dit
```

### 3. Vérifier que le conteneur tourne

```bash
docker ps
docker logs chatbot-dit
```

### 4. Arrêter le conteneur

```bash
docker stop chatbot-dit
docker rm chatbot-dit
```

> **Note :** Le Dockerfile utilise `python:3.11-slim` et n'installe que les dépendances essentielles pour minimiser la taille de l'image.

---

## Structure du projet

```
chatbot2/
├── main.py                    # Application principale FastAPI + pipeline RAG
├── requirements.txt           # Dépendances Python
├── Dockerfile                 # Configuration Docker
├── .dockerignore              # Fichiers exclus du build Docker
├── Licence-Big-Data-DIT.pdf   # Document source utilisé par le RAG
└── README.md                  # Ce fichier
```

---

## Sécurité

### Clé API exposée dans le code

Le fichier `main.py` contient actuellement la clé API en dur :

```python
# A NE PAS FAIRE en production
os.environ["GOOGLE_API_KEY"] = "AIzaSy..."
```

**Correction recommandée** — remplacez cette ligne par :

```python
import os
# La clé est lue depuis les variables d'environnement, jamais codée en dur
# Assurez-vous de définir GOOGLE_API_KEY avant de lancer l'application
```

Et utilisez un fichier `.env` avec la bibliothèque `python-dotenv` :

```python
from dotenv import load_dotenv
load_dotenv()
# os.environ["GOOGLE_API_KEY"] est maintenant chargé automatiquement
```

Ajoutez `python-dotenv` à `requirements.txt` :
```
python-dotenv
```

---

## Limitations connues

- **Démarrage lent :** L'index FAISS est reconstruit à chaque démarrage du serveur (chargement + embedding du PDF). Pour une production, il est conseillé de persister l'index FAISS sur disque.
- **Document unique :** Le chatbot ne répond qu'à partir du PDF `Licence-Big-Data-DIT.pdf`. Pour élargir la base de connaissances, il faudrait ajouter d'autres documents.
- **Quota API Gemini :** En cas d'utilisation intensive, des erreurs `429 (Too Many Requests)` peuvent survenir selon votre quota Google AI.
- **Pas d'historique de conversation :** Chaque requête est indépendante, le chatbot n'a pas de mémoire des échanges précédents.
- **Correction Dockerfile :** La commande `CMD` du Dockerfile référence `test:app` au lieu de `main:app`. Corriger en : `CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]`.
