# NUST Help Bot

A local Streamlit chatbot for answering questions from NUST FAQs and academic handbooks. It uses Ollama for local language generation and embeddings, so documents remain on the local machine.

## Run on Windows

1. Install [Ollama](https://ollama.com/download) once.
2. Place the project folder on the computer, including the `data` folders.
3. Double-click `START_NUST_BOT.bat`.
4. The launcher prepares portable Python, installs `requirements.txt`, checks Ollama, downloads the required models, starts Streamlit, and opens `http://localhost:8501`.

Keep the `NUST Help Bot Server` window open while using the application. The first run can take several minutes because Python packages and Ollama models may need to download.

## What We Built

- **Multiple knowledge bases:** FAQ, UG, PG, and MBBS documents are stored in separate Chroma databases.
- **PDF filtering:** Handbook questions can be limited to selected files from the sidebar.
- **Hybrid retrieval:** semantic Chroma similarity search is combined with a lightweight BM25 keyword search. Results are normalized, weighted, reranked, and the best chunks are passed to the model.
- **Grounded answers:** prompts instruct the model to use only retrieved document context. Handbook answers also include document and page references.
- **Local AI:** `deepseek-r1:1.5b` generates answers and `nomic-embed-text` creates embeddings through Ollama.
- **Streamlit interface:** the app provides responsive chat, knowledge-base controls, category-specific handbook selections, and recoverable service errors.

## Project Layout

```text
app.py                  Streamlit interface
db_utils.py             Knowledge-base discovery and Chroma setup
hybrid_retrieval.py     Vector plus BM25 retrieval and reranking
query_data.py           Prompting and Ollama response generation
populate_database.py    PDF loading and document chunking
requirements.txt        Python dependencies installed by the launcher
START_NUST_BOT.bat      Windows setup and startup script
data/                   Source FAQ and handbook PDFs
chroma_FAQ/             FAQ vector database
chroma_UG/              UG vector database
```

## Manual Development Run

With Python 3.10 or newer and Ollama available:

```powershell
python -m pip install -r requirements.txt
ollama pull deepseek-r1:1.5b
ollama pull nomic-embed-text
streamlit run app.py
```

The app opens at `http://localhost:8501`. Existing Chroma databases are reused; missing category databases are built from the PDFs when first selected.

## Troubleshooting

- Check Ollama with `ollama list` and start it with `ollama serve` if needed.
- If the browser does not open, visit `http://localhost:8501` manually.
- If port 8501 is busy, stop the other Streamlit process before running the batch file.

Developed at HPC Lab, NUST-SEECS.
