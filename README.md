# AI Symptom Checker

An AI-powered symptom checker chatbot. Users describe their symptoms in natural language,
and the app uses retrieval-augmented generation (RAG) to look up relevant conditions from a
medical knowledge base, then asks the Groq LLM to assess possible conditions, risk level, and
a recommendation.

> **Disclaimer:** This tool provides general informational guidance only. It is not a
> substitute for professional medical advice, diagnosis, or treatment. Always consult a
> qualified healthcare provider for any medical concerns.

## How it works

1. The user chats with the bot through the web UI.
2. `services/symptom_extractor.py` scans the conversation for known symptom keywords
   (matched against `services/symptom_dictionary.py`, built from `dataset/dataset.csv`).
3. `rag/rag_service.py` embeds the extracted symptoms and retrieves the most relevant
   disease documents from a ChromaDB vector store (`chroma_db/`).
4. `services/groq_service.py` sends the conversation plus the retrieved medical context to
   the Groq LLM API, which returns a structured JSON response: a conversational reply,
   a risk level, possible conditions, and a recommendation.
5. The frontend displays the chat plus a live-updating side panel with risk level, possible
   conditions, and recommendation.

## Project structure

```
app.py                     Flask app / routes
services/
  groq_service.py          Builds prompt, calls Groq API, parses structured response
  session_manager.py       In-memory per-session chat history
  symptom_extractor.py     Extracts known symptom keywords from chat history
  symptom_dictionary.py    Builds the symptom vocabulary from dataset.csv
rag/
  build_vector_db.py       Builds the Chroma vector DB from knowledge_merged.json
  rag_service.py           Embeds queries and retrieves matching disease documents
  check_db.py               Utility to inspect the vector DB contents
prompts/
  system_prompt.py         Base system prompt (safety rules, risk classification)
dataset/                   Source CSVs (symptoms, descriptions, precautions per disease)
knowledge/                 Per-disease .txt knowledge files
knowledge_merged.json      Combined knowledge file (built by merge_knowledge.py)
merge_knowledge.py         Merges knowledge/*.txt into knowledge_merged.json
prepare_knowledge_base.py  Generates knowledge/*.txt from the dataset CSVs
templates/index.html       Frontend markup
static/style.css           Frontend styling
static/script.js           Frontend chat logic
chroma_db/                 Persisted vector database (generated, not hand-edited)
```

## Setup

### 1. Clone and enter the project

```bash
git clone https://github.com/meenakshiks247/AI-Symptom-Checker-Bot.git
cd AI-Symptom-Checker-Bot
```

### 2. Create a virtual environment and install dependencies

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
```

### 3. Configure your API key

Copy `.env.example` to `.env` and add your own Groq API key:

```bash
copy .env.example .env        # Windows
# cp .env.example .env        # macOS/Linux
```

```
GROQ_API_KEY=your_groq_api_key_here
```

Get a key from the [Groq Console](https://console.groq.com/keys). Never commit your real
`.env` file — it's already excluded via `.gitignore`.

### 4. Build the knowledge base and vector DB

If `knowledge_merged.json` or `chroma_db/` aren't already present (or you want to rebuild
them from the source data):

```bash
python prepare_knowledge_base.py   # dataset CSVs -> knowledge/*.txt
python merge_knowledge.py          # knowledge/*.txt -> knowledge_merged.json
python rag/build_vector_db.py      # knowledge_merged.json -> chroma_db/
```

### 5. Run the app

```bash
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## Tech stack

- **Backend:** Flask
- **LLM:** Groq API (via the `groq` Python SDK)
- **Retrieval:** ChromaDB + `sentence-transformers` (`all-MiniLM-L6-v2` embeddings)
- **Data processing:** pandas
- **Frontend:** vanilla HTML/CSS/JS

## Notes

- Chat history is stored in memory per session (`services/session_manager.py`) and will
  reset when the server restarts.
- This is a development setup (Flask's built-in server). Do not deploy this as-is to
  production — use a production WSGI server (e.g. Gunicorn, Waitress) instead.