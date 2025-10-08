# --- Base image ---
FROM python:3.11-slim

# --- Set work directory inside container ---
WORKDIR /app

# --- Copy project files into container ---
COPY search_engine.py ./
COPY requirements.txt ./
COPY data ./data

# --- Install dependencies ---
RUN pip install --no-cache-dir -r requirements.txt

# --- Expose port for FastAPI ---
EXPOSE 8000

# --- Download minimal NLTK data  ---
RUN python -m nltk.downloader punkt stopwords

# --- Default command: start FastAPI server ---
CMD ["python", "search_engine.py", "--build-dir", "data/20news-bydate-train", "--api"]