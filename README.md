# QA Interview Coach — a simple RAG assistant

🎥 **Demo video:** <PASTE_VIDEO_LINK_HERE>

## 1. Main idea

An AI assistant for junior QA engineers. It answers questions about:
- QA theory for job interviews (test design, bugs, API, SQL, Agile, automation);
- internal QA rules of **JamiPay** — a fictional company invented for this project.

A normal LLM does not know JamiPay rules. With RAG, the assistant first finds the right
text in my own database and then answers based on it, with links to sources like [1], [2].

## 2. How it works

```
User question
   → turned into a vector (embedding)
   → vector search in PostgreSQL + pgvector (top 4 similar text chunks)
   → question + found chunks are sent to the LLM in one prompt
   → answer with sources is shown in the web UI
```

**Key concepts**
- **Chunk** — a small piece of a document (one section).
- **Embedding** — a list of 1536 numbers that describes the meaning of a text.
  Similar texts have similar numbers, so we can search by meaning, not by exact words.
- **Vector search** — the database finds chunks whose embeddings are closest to the question.

## 3. Dataset

- 10 Markdown documents in `data/raw/` (~50 chunks).
- 9 documents about QA theory (written with LLM help and checked by me).
- 1 document with internal rules of JamiPay (fictional) — to show what RAG adds.
- Each document has metadata at the top: `doc_id`, `title`, `topic`, `level`, `tags`, `source`.
- `data/eval_questions.jsonl` — 16 test questions to check search quality.

## 4. Technologies

| Part | What I used |
|---|---|
| Language | Python |
| Database | PostgreSQL + pgvector in Docker (`docker-compose.yml`) |
| Embeddings | Gemini `gemini-embedding-001`, 1536 dimensions |
| LLM | Configurable in `.env`: Ollama (local), Groq, Gemini, GitHub Models, OpenAI or EPAM DIAL |
| UI | Streamlit web chat (`app.py`) and console version (`cli.py`) |

## 5. Project files

| File | Task step | What it does |
|---|---|---|
| `README.md` | 1, 9 | This description |
| `data/raw/*.md` | 2 | Dataset |
| `docker-compose.yml` | 3 | Starts the database |
| `src/embeddings.py` | 4 | Turns text into vectors |
| `src/ingest.py` | 5 | Loads the dataset into the database |
| `src/llm.py` | 6 | Sends a question to the LLM and gets an answer |
| `app.py` | 7 | Web interface |
| `src/rag.py` | 8 | Connects everything: search → prompt → answer |
| `src/db.py`, `src/chunking.py`, `src/config.py`, `src/openai_client.py` | helpers | Database, splitting documents, settings, API connection |
| `src/evaluate.py` | extra | Checks search quality (Hit@4, MRR) |

## 6. Requirements

- The user asks a question and gets an answer based on the dataset.
- The answer shows which documents were used.
- RAG can be switched off in the UI to compare with a plain LLM.
- Everything runs locally with Docker and Python.

## 7. Limitations

- Small dataset (10 documents), so some questions have no answer in it.
- JamiPay is not a real company.
- Free API tiers can be slow or busy (errors 429 / 503).
- If the embedding model is changed, the data must be loaded again (`--reset`).

## 8. How to run

```bash
python -m venv .venv
.venv\Scripts\activate              # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env              # then add your API key and choose a provider

docker compose up -d                # start the database
python -m src.ingest --reset        # load the dataset
python -m src.evaluate              # (optional) check search quality
streamlit run app.py                # open the chat at http://localhost:8501
```

**Try these questions:**
- What severity does JamiPay give when a payment fails for 5% of users?
- What is the JamiPay Definition of Done?
- Explain boundary value analysis with an example.
