# Ranking Search Engine

A TF–IDF document search engine implemented in Python, supporting multi-word queries, 
optional stemming and stopword removal, and FastAPI deployment for interactive searching.

## Features

- TF–IDF ranking (as defined in the assignment)
- Multi-word query (OR semantics)
- Optional stemming and stopword removal via NLTK
- FastAPI-based REST API (`/health`, `/search`)
- Docker container support
- CLI mode for building and querying
- Memory-based index (no external DB)

##  Requirements

Python 3.9+

Install dependencies:

```bash
pip install -r requirements.txt

```

## Dataset


## 📂 Dataset

This project uses the **[20 Newsgroups dataset](http://qwone.com/~jason/20Newsgroups/)**  
Download and extract the dataset into:
data/20news-bydate-train

##  Ranking Formula

Documents are ranked according to the **TF·IDF** measure:

![formula](https://latex.codecogs.com/png.image?\dpi{120}Score(d,q)=\sum_{t\in q}TF(t,d)\times IDF(t))

where:
- **TF(t, d)** = frequency of term *t* in document *d* divided by the total number of terms in *d*  
- **IDF(t)** = 1 / (number of documents containing *t*)  
- For multi-term queries, scores are **summed** across all terms.

---

##  Installation

1. Clone the repository:
   bash
   git clone https://github.com/IvanIvica/ranking-search-engine.git
   cd ranking-search-engine
2. (Optional but recommended) Create a virtual environment:
    python -m venv venv
    source venv/bin/activate        # Linux/macOS
    venv\Scripts\activate           # Windows
3. Install dependencies:
    pip install -r requirements.txt
4. (Optional) Download NLTK data if you use stemming/stopword removal:
    python -m nltk.downloader stopwords

## Usage

### Command-Line Mode

Build the index and run a simple query:
    python search_engine.py --build-dir data/20news-bydate-train --query "space shuttle launch"

Save the built index:
    python search_engine.py --build-dir data/20news-bydate-train --save-index index.json

### API Mode

Start the FastAPI server:
    python search_engine.py --build-dir data/20news-bydate-train --api

Server starts on: http://127.0.0.1:8000

Endpoints

GET     /health     Returns status and document count
POST    /search     Searches and returns ranked documents

Example request (via Postman or curl):
    curl -X POST "http://127.0.0.1:8000/search" \
     -H "Content-Type: application/json" \
     -d '{"q": "space shuttle launch", "top_k": 5}'

Expected Output:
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

