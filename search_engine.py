# Project: Ranking Search Engine (20 Newsgroups)
# File: search_engine.py

from typing import List, Dict, Tuple, Iterable, Optional
from collections import defaultdict, Counter
import re
import os
import json
import argparse
from pathlib import Path

# --- Optional dependency for better tokenization/stemming ---
try:
    from nltk.stem import PorterStemmer
    from nltk.corpus import stopwords
    NLTK_AVAILABLE = True
except Exception:
    NLTK_AVAILABLE = False

TOKEN_RE = re.compile(r"\w+")


# --- Document representation ---
class Document:
    def __init__(self, doc_id: int, text: str, path: Optional[str] = None):
        self.id = doc_id
        self.text = text  #raw text   
        self.path = path  #store file path
        self.terms: List[str] = [] #tokenized terms
        self.term_counts: Counter = Counter()   #term frequencies
        self.length: int = 0    #number of terms after tokenization

    # Converts raw text to tokens, applies optional lowercasing, stemming, and stopword removal
    def tokenize(self, lower=True, stemmer=None, stopset: Optional[set] = None):
        raw = self.text
        if lower:   
            raw = raw.lower() # convert to lowercase
        tokens = TOKEN_RE.findall(raw)
        processed = []
        self.positions = defaultdict(list)  # term -> list of positions

        for i, t in enumerate(tokens):
            if stopset and t in stopset:
                continue    # skip stopwords
            if stemmer:
                t = stemmer.stem(t) # apply stemming if provided
            processed.append(t)
            self.positions[t].append(i) # reocord term positions for phrase queries

        self.terms = processed  # store processed tokens
        self.term_counts = Counter(processed)   # term frequencies
        self.length = len(processed) # document lenght


# --- Inverted Index ---
class InvertedIndex:
    def __init__(self):
        # Main inverted index: term -> {doc_id -> {"count": term frequency, "positions": [positions]}}
        self.index: Dict[str, Dict[int, int]] = defaultdict(dict)
        # Document lengths: doc_id -> number of tokens
        self.doc_lengths: Dict[int, int] = {}
        # Store Document objects: doc_id -> Document
        self.documents: Dict[int, Document] = {}
        # Total number of documents in the index
        self.N = 0

    def add_document(self, doc: Document):
        """Add a tokenized document to the inverted index."""
        self.documents[doc.id] = doc
        self.doc_lengths[doc.id] = doc.length   # store document length
        self.N = len(self.documents)    # update total document count
        # Populate the index: for each term, store term frequency and positions in this document
        for term, cnt in doc.term_counts.items():
            self.index[term][doc.id] = {
                "count": cnt,   # term frequency in this document
                "positions": doc.positions[term]    # positions for phrase queries
            }

    def idf(self, term: str) -> Optional[float]:
        """Compute Inverse Document Frequency (IDF) for a term."""
        posting = self.index.get(term)# Retrieve the posting list for this term:
        # a dict mapping doc_id → {"count": term_frequency, "positions": [word_positions]}.
        # Returns None if the term is not found in the index.
        if not posting:
            return None
        df = len(posting) # document frequency
        return 1.0 / df if df > 0 else None  # IDF = 1 / df

    def tf(self, term: str, doc_id: int) -> float:
        """Return normalized term frequency (TF) for a term in a document."""
        if doc_id not in self.doc_lengths:
            return 0.0
        
        posting_for_term = self.index.get(term, {})
        # Retrieve the posting list (dictionary) for this term:
        # maps each doc_id → {"count": term_frequency, "positions": [word_positions]}.
        # Returns an empty dict if the term does not exist in the index.
        entry = posting_for_term.get(doc_id)
        # Retrieve the specific entry for this document.
        # If the document does not contain the term, entry will be None.
        # Example: {"count": 3, "positions": [5, 12, 17]} means the term appears 3 times at those positions.
        if entry is None:
            return 0.0

        # Extract term count from the entry
        if isinstance(entry, dict):
            term_count = entry.get("count", 0) or entry.get("tf", 0)
        else:
            term_count = entry

        denom = self.doc_lengths.get(doc_id, 0)
        if denom == 0:
            return 0.0
        return term_count / denom  # TF = (term count in doc) / (total terms in doc)

    def score_query(self, query_terms: Iterable[str]) -> List[Tuple[int, float]]:
        """Compute TF-IDF-like scores for all documents given a list of query terms."""
        scores: Dict[int, float] = defaultdict(float) # doc_id -> score
        for term in query_terms: 
            idf_val = self.idf(term)  #compute IDF for the term  
            if idf_val is None:
                continue   # skip terms not in index
            posting = self.index.get(term, {})  # get posting list for the term
            for doc_id, entry in posting.items():
                # entry can be either an int (count) or a dict like {"count":..., "positions":[...]}
                if isinstance(entry, dict):
                    term_count = entry.get("count", 0) or entry.get("tf", 0)
                else:
                    term_count = entry

                denom = self.doc_lengths.get(doc_id, 0) # total terms in the document
                tf_val = term_count / denom if denom > 0 else 0.0
                scores[doc_id] += tf_val * idf_val  # accumulate TF-IDF score
        # Return documents sorted by descending score
        ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
        return ranked
    
    def phrase_search(self, phrase_terms: List[str]) -> List[int]:
        """Return doc_ids that contain the exact phrase."""
        if not phrase_terms:
            return []

        first_term = phrase_terms[0]
        if first_term not in self.index:
            return []
        # Start with documents containing the first term
        candidate_docs = set(self.index[first_term].keys())

        # Intersect docs that contain all terms
        for term in phrase_terms[1:]:
            if term not in self.index:
                return []
            candidate_docs &= set(self.index[term].keys())

        matching_docs = []
        # Check adjacency in each candidate document
        for doc_id in candidate_docs:
            positions_list = [self.index[t][doc_id]["positions"] for t in phrase_terms]
            for pos in positions_list[0]:
                if all((pos + i) in positions_list[i] for i in range(1, len(phrase_terms))):
                    matching_docs.append(doc_id)
                    break # found a match, no need to check further
        return matching_docs    # return list of doc_ids containing the phrase
    
    def save(self, path: str):
        """Save the index to disk as JSON."""
        data = {
            'index': self.index,
            'doc_lengths': self.doc_lengths,
            'documents': {did: {'path': doc.path} for did, doc in self.documents.items()},
            'N': self.N,
        }
        with open(path, 'w', encoding='utf8') as f:
            json.dump(data, f)
        print(f"[INFO] Index saved to {path} ({self.N} documents)")

    @classmethod
    def load(cls, path: str):
        """Load the index from a JSON file, previously saved on disk."""
        with open(path, 'r', encoding='utf8') as f:
            data = json.load(f)
        idx = cls() # create new empty index
        # Restore index structure
        idx.index = {t: {int(k): v for k, v in posting.items()} for t, posting in data['index'].items()}
        idx.doc_lengths = {int(k): v for k, v in data['doc_lengths'].items()}
        idx.N = data['N']
        # Re-create empty Document objects with stored paths
        for did, meta in data['documents'].items():
            did = int(did)
            doc = Document(did, text="", path=meta.get("path"))
            idx.documents[did] = doc
        print(f"[INFO] Index loaded from {path} ({idx.N} documents)")
        return idx

# --- Search Engine ---
class SearchEngine:
    def __init__(self, use_nltk=False, stopword_removal=False, stem=False):
        self.index = InvertedIndex() # Create an empty inverted index to store documents
        self.use_nltk = use_nltk and NLTK_AVAILABLE # Use NLTK if available and requested
        self.stopword_removal = stopword_removal    # Enable stopword removal if requested
        self.stem = stem    # Enable stemming if requested
        self.stemmer = PorterStemmer() if (self.use_nltk and self.stem) else None   # Initialize stemmer if needed
        self.stopset = set(stopwords.words('english')) if (self.use_nltk and self.stopword_removal) else None   # Load NLTK stopwords if needed

    # Recursively collect all document file paths in the given directory
    def load_corpus_from_dir(self, directory: str, file_ext: Optional[str] = None):
        doc_paths = []
        for root, _, files in os.walk(directory):
            for fname in files:
                if file_ext and not fname.endswith(file_ext):
                    continue
                path = os.path.join(root, fname)
                doc_paths.append(path)

        # Ensure deterministic ordering across systems
        doc_paths.sort()

        # Load each document, tokenize it, and add it to the inverted index
        doc_id = 0
        for path in doc_paths:
            try:
                with open(path, 'r', encoding='latin1') as f:
                    text = f.read()
            except Exception:
                with open(path, 'rb') as f:
                    raw = f.read()
                    text = raw.decode('utf8', errors='ignore')

            doc = Document(doc_id, text, path=path) # create Document object for each file
            doc.tokenize(stemmer=self.stemmer, stopset=self.stopset)
            self.index.add_document(doc)   # add tokenized document to the index
            doc_id += 1 # assign next document ID

        print(f'Loaded {doc_id} documents from: {directory}')
        return doc_id
    
    # Save or load serialized inverted index to/from disk
    def save_index(self, path: str):
        self.index.save(path)

    def load_index(self, path: str):
        self.index = InvertedIndex.load(path)
    
    # Build an inverted index directly from a list of text strings, for testing or dynamic document addition
    def build_from_texts(self, texts: List[str]):
        for i, t in enumerate(texts):
            doc = Document(i, t)
            doc.tokenize(stemmer=self.stemmer, stopset=self.stopset)
            self.index.add_document(doc)

    # Query the index with a text string, returning ranked list of (doc_id, score) tuples
    def query(self, query_text: str, top_k: Optional[int] = 50) -> List[Tuple[int, float]]:
        q = query_text.lower().strip()

        # --- Detect phrase query ---
        if q.startswith('"') and q.endswith('"'): # phrase query
            phrase = q.strip('"')
            phrase_terms = TOKEN_RE.findall(phrase)
            # Apply stopword removal and stemming if enabled
            if self.stopset:
                phrase_terms = [t for t in phrase_terms if t not in self.stopset]
            if self.stemmer:
                phrase_terms = [self.stemmer.stem(t) for t in phrase_terms]

            doc_ids = self.index.phrase_search(phrase_terms) # get doc_ids containing the exact phrase
            # Assign simple TF-IDF-like score to each doc (just use summed TF-IDF for each term)
            results = [(did, sum(self.index.tf(t, did) * (self.index.idf(t) or 0) for t in phrase_terms))
                   for did in doc_ids]
            return sorted(results, key=lambda kv: kv[1], reverse=True) # sort by descending score

        # --- Regular multi-term query ---
        q_terms = TOKEN_RE.findall(q) # tokenize query into individual terms
        # Apply stopword removal and stemming if enabled
        if self.stopset:
            q_terms = [t for t in q_terms if t not in self.stopset]
        if self.stemmer:
            q_terms = [self.stemmer.stem(t) for t in q_terms]
        ranked = self.index.score_query(q_terms)  # get ranked (doc_id, score) list
        if top_k:
            return ranked[:top_k]   # return only top_k results if specified
        return ranked
    
# --- CLI Entrypoint ---
def main():
    parser = argparse.ArgumentParser(description='Ranking search engine prototype')
    parser.add_argument('--build-dir', help='Directory containing documents to index')
    parser.add_argument('--query', help='Query text to search immediately')
    parser.add_argument('--api', action='store_true', help='Run FastAPI server (requires fastapi and uvicorn)')
    parser.add_argument('--save-index', help='Save index to JSON file')
    parser.add_argument('--load-index', help='Load prebuilt index from JSON file')
    parser.add_argument('--no-nltk', action='store_true', help='Disable NLTK even if available')
    args = parser.parse_args() 

    default_path = Path(__file__).parent / "data" / "20news-bydate-train" 
    data_dir = Path(args.build_dir or os.getenv("DATA_DIR", default_path))

    # Load an existing index if specified
    if args.load_index:
        engine = SearchEngine()
        engine.load_index(args.load_index)
        print(f"Loaded index from {args.load_index}")
    # Otherwise, build a new index from the specified directory
    else:
        if not data_dir.exists():
            print(f"Data directory not found: {data_dir}")
            print("Please provide it via --build-dir or set DATA_DIR environment variable.")
            return
        # Initialize search engine with optional NLTK features
        engine = SearchEngine(use_nltk=(not args.no_nltk), stopword_removal=False, stem=False)
        # Load and tokenize all documents in the specified directory
        n = engine.load_corpus_from_dir(str(data_dir))
        print(f'Loaded {n} documents from: {data_dir}')

    # Optional immediate query execution
    if args.query:
        print(f'Querying for: "{args.query}"')
        results = engine.query(args.query, top_k=20)
        for did, score in results:
            doc = engine.index.documents[did]
            print(f'{did}\t{score:.6f}\t{doc.path}')

    # Save built index if requested to a JSON file
    if args.save_index:
        engine.index.save(args.save_index)
        print(f'Index saved to {args.save_index}')

    # Run FastAPI server if requested
    if args.api:
        try:
            from fastapi import FastAPI
            from pydantic import BaseModel
            import uvicorn
            from threading import Lock
        except Exception:
            print('FastAPI or uvicorn not installed. Install with: pip install fastapi uvicorn')
            return

        app = FastAPI(title="Ranking Search Engine")

        # --- Models ---
        class Query(BaseModel):
            q: str
            top_k: Optional[int] = 20

        class AddDocument(BaseModel):
            text: str
            path: Optional[str] = None # Optional path to save the document
            save_index: bool = False  # Optional flag to persist index after addition

        # --- Concurrency lock ---
        index_lock = Lock()

        @app.get('/health')
        def health():
            """Returns server status and current document count."""
            return {
                'status': 'ok',
                'documents': engine.index.N
            }

        @app.post('/search')
        def search(query: Query):
            """Perform a query and return ranked search results."""
            ranked = engine.query(query.q, top_k=query.top_k)
            return {
                'results': [
                    {
                        'doc_id': did,
                        'score': score,
                        'path': engine.index.documents[did].path
                    }
                    for did, score in ranked
                ]
            }
        @app.post('/add')
        def add_document(doc: AddDocument):
            """Add a new document to the in-memory index safely and optionally save it to disk."""
            with index_lock:
                new_id = engine.index.N  # Next doc ID
                file_path = doc.path or f'data/doc_{new_id}.txt'  # Default path in data folder

                # Create and tokenize the new document
                new_doc = Document(new_id, doc.text, path=file_path)
                new_doc.tokenize(stemmer=engine.stemmer, stopset=engine.stopset)

                # Add to inverted index and increment total count
                engine.index.add_document(new_doc)
                engine.index.N += 1

                # Save the text as a separate file
                save_dir = "data/added_docs"
                os.makedirs(save_dir, exist_ok=True)
                file_name = doc.path or f'doc_{new_id}.txt'
                file_path = os.path.join(save_dir, os.path.basename(file_name))

                with open(file_path, 'w', encoding='utf8') as f:
                    f.write(doc.text)

            return {'status': 'ok', 'doc_id': new_id, 'total_docs': engine.index.N}

        print('Starting API on http://127.0.0.1:8000')
        uvicorn.run(app, host='0.0.0.0', port=8000)

if __name__ == '__main__':
    main()