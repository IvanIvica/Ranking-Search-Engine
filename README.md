# Ranking Search Engine Prototype

**A TF–IDF document search engine implemented in Python, supporting multi-word queries, optional stemming and stopword removal, and FastAPI deployment for interactive searching.**

---

## Table of Contents

- [Overview](#overview)  
- [Features](#features)   
- [Setup](#setup)  
- [Usage](#usage)  
  - [Building the Index](#building-the-index)  
  - [Querying via CLI](#querying-via-cli)  
  - [Running the API](#running-the-api)  
  - [Adding Documents via API](#adding-documents-via-api)  
- [Data](#data)  
- [Docker Usage](#docker-usage)  
- [License](#license)  
- [Author](#author)
  
---

## Overview

This project implements a simple text search engine in Python. It uses **TF·IDF ranking** to rank documents for queries, supports **phrase search**, and provides a **FastAPI REST API** for dynamic indexing and querying.  
Repository: [https://github.com/IvanIvica/Ranking-Search-Engine](https://github.com/IvanIvica/Ranking-Search-Engine)

---

## Features

- Build inverted index from a directory of text documents  
- TF·IDF-based document ranking  
- Exact **phrase search** support  
- Optional **stopword removal** and **stemming** using NLTK  
- Save/load index to/from JSON for persistence  
- FastAPI API with endpoints to query and add documents dynamically  
- Dockerized for easy deployment  

---


## Setup

1. Clone the repository:

```bash
git clone https://github.com/IvanIvica/Ranking-Search-Engine
cd Ranking-Search-Engine
```

2. Create and activate a Python virtual environment:
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```
If using NLTK for stemming or stopwords, download the stopwords corpus:
```bash
import nltk
nltk.download('stopwords')
```

## Usage
### Building the Index
```bash
python search_engine.py --build-dir data/20news-bydate-train --save-index saved_index.json
```
### Querying via CLI
Regular query
```bash
python search_engine.py --load-index saved_index.json --query "space shuttle launch"
```
Phrase query (exact match):
```bash
python search_engine.py --load-index saved_index.json --query '"space shuttle launch"'
```
### Running the API
```bash
python search_engine.py --load-index saved_index.json --api
```
API runs at: http://127.0.0.1:8000
Health check:
```bash
GET /health
```
### Adding Documents via API

**Endpoint:**  
`POST /add`  

**Payload (JSON):**
```json
{
  "text": "Your document text here.",
  "path": "optional/path/to/file.txt",
  "save_index": true
}
```
- `text` – content of the new document
- `path` – optional custom path/filename for storage
- `save_index` – if true, the document will also be saved as a separate file on disk

**Example using `curl` :**
```bash
curl -X POST "http://127.0.0.1:8000/add" -H "Content-Type: application/json" \
-d '{"text": "This is a test document", "save_index": true}'
```

---

## Data
- `data/20news-bydate-train` – training corpus
- `data/20news-bydate-test` – test corpus
- Additional documents added via API are saved in data/added_docs by default.

## Docker Usage
You can run the search engine in a Docker container:
1. Build the Docker image:
```bash
docker build -t search-engine .
```
2. Run the container, mounting your local `data` folder:
```bash
docker run -p 8000:8000 -v ${PWD}/data:/app/data search-engine
```
3. Access the API at `http://127.0.0.1:8000`.
4. Added documents will be stored inside the container under `/app/data/added_docs`. To persist them, mount a volume to `data/added_docs`.
**Example for background mode:**
```bash
docker run -d -p 8000:8000 -v ${PWD}/data:/app/data --name search-engine search-engine
```
**Stopping the container**
```bash
docker stop search-engine
docker rm search-engine
```
---
# License
MIT License - free to use, modify and distribute.

---
# Author
Ivan Ivica
[GitHub](https://github.com/IvanIvica) | [Email](ivan.ivica95@gmail.com)


