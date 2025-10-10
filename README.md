# Ranking Search Engine

**A TF–IDF document search engine implemented in Python, supporting multi-word queries, optional stemming and stopword removal, and FastAPI deployment for interactive searching.**

---

## Table of Contents

- [Overview](#overview)
- [What Is an Index?](#what-is-an-index)
- [Features](#features)   
- [Setup](#setup)  
- [Usage](#usage)  
  - [Building the Index](#building-the-index)  
  - [Querying via CLI](#querying-via-cli)  
  - [Running the API](#running-the-api)  
  - [Adding Documents via API](#adding-documents-via-api)
  - [Example API Requests & Responses](#example-api-requests--responses)
  - [Using NLTK Options](#using-nltk-options)
- [Data](#data)  
- [Docker Usage](#docker-usage)  
- [License](#license)  
- [Author](#author)
  
---

## Overview

This project implements a simple text search engine in Python. It uses **TF·IDF ranking** to rank documents for queries, supports **phrase search**, and provides a **FastAPI REST API** for dynamic indexing and querying.  
Repository: [https://github.com/IvanIvica/Ranking-Search-Engine](https://github.com/IvanIvica/Ranking-Search-Engine)

---

## What is an Index?

In this project, an index, more precisely an inverted index, is a data structure that enables fast text search across a collection of documents.
Instead of storing documents as a list of words, the inverted index flips the relationship and maps each word to the list of documents that contain it.

**Example**

| Document ID | Text                        |
| ----------- | --------------------------- |
| 0           | "space shuttle launch"      |
| 1           | "shuttle mission complete"  |
| 2           | "space exploration mission" |

The inverted index for these three documents would look like:
```css
{
  "space": {0: {...}, 2: {...}},
  "shuttle": {0: {...}, 1: {...}},
  "launch": {0: {...}},
  "mission": {1: {...}, 2: {...}},
  "complete": {1: {...}},
  "exploration": {2: {...}}
}
```
Each term points to one or more documents (called a posting list), and may include:
- Term frequency (TF): how many times the word appears in that document
- Positions: exact word positions for supporting phrase queries (e.g., "space shuttle")

This structure allows the search engine to:
- Instantly find which documents contain a term
- Rank results efficiently using TF–IDF
- Support multi-word and phrase queries

In the code, this index is represented by:
```Python
self.index: Dict[str, Dict[int, int]] = defaultdict(dict)
```
where
- `str` → the word (term)
- `int` → the document ID
- the inner dictionary stores metadata like counts and positions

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
Regular query, searching for multiple words at once and calculating the score additively.
```bash
python search_engine.py --load-index saved_index.json --query "space shuttle launch"
```
Phrase query (exact match), searching for the exact phrase formation.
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

### Example API Requests & Responses

**Search query**

**Endpoint:**
`POST /search`

**Payload (JSON):**  
```JSON
{  
    "q": "space shuttle launch",  
    "top_k": 5  
}  
```

**Response (JSON):**  
```JSON
{  
    "results": [  
        {  
            "doc_id": 8375,  
            "score": 0.00042086460947189294,  
            "path": "data/20news-bydate-train/sci.space/60859"  
        },  
        {  
            "doc_id": 8370,  
            "score": 0.00039928019461368233,  
            "path": "data/20news-bydate-train/sci.space/60854"  
        },  
        {  
            "doc_id": 8666,  
            "score": 0.0003135451505016722,  
            "path": "data/20news-bydate-train/sci.space/61151"  
        },  
        {  
            "doc_id": 8729,  
            "score": 0.0003039283551094575,  
            "path": "data/20news-bydate-train/sci.space/61214"  
        },  
        {  
            "doc_id": 8714,  
            "score": 0.0002904374580774924,  
            "path": "data/20news-bydate-train/sci.space/61199"  
        }  
    ]  
}  
```

---

**Adding a Documnet**

**Endpoint:**
`POST /add`

**Payload (JSON):**  
```JSON
{  
    "text": "This is a test document",  
    "save_index": true  
}  
```

**Response (JSON):**  
```JSON
{  
    "status": "ok",  
    "doc_id": 11314,  
    "total_docs": 11316  
}  

```

---

### Using NLTK Options

The search engine supports stemming and stopword removal using the NLTK library, which makes queries more flexible and the index more compact.  
When enabled it does:
- **Stopword removal** removes common words like “the”, “is”, “and”
- **Stemming** reduces words to their root form:  
  - “running” → “run”  
  - “launches” → “launch”  
  - “studies” → “study”

This helps match related words and reduces redundancy in the index.  
To build an index with NLTK features enabled:
```bash
python search_engine.py --build-dir data/20news-bydate-train --save-index saved_index_nltk.json --stem --stopword-removal
```
This:
- Enables NLTK processing
- Uses the Porter Stemmer
- Removes English stopwords
- Saves the new index to `saved_index_nltk.json`

You can then query your new index normally:
```bash
python search_engine.py --load-index saved_index_nltk.json --query "launching missions"
```
Even though the query uses “launching”, it will match documents containing “launch”.  

If NLTK haven’t been used before, you must download the stopwords corpus once:
```bash
import nltk
nltk.download('stopwords')
```

---

## Data

20-newsgroups dataset: http://qwone.com/~jason/20Newsgroups/  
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

Example for background mode:
```bash
docker run -d -p 8000:8000 -v ${PWD}/data:/app/data --name search-engine search-engine
```
Stopping the container:
```bash
docker stop search-engine
docker rm search-engine
```
---
## License
MIT License - free to use, modify and distribute.

---
## Author
Ivan Ivica  
[GitHub](https://github.com/IvanIvica)


