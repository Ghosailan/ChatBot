# ZERO AI Customer Support Chatbot

An AI-powered customer support chatbot for ZERO, a company specialized in event and conference management. Built with a Retrieval-Augmented Generation (RAG) architecture to answer customer questions accurately using ZERO's own verified knowledge base — never fabricating information.

## Features

- RAG-based Q&A — retrieves relevant company information before generating any answer, preventing hallucinations
- Arabic-first, English-supported — automatic language detection and response matching
- Embeddable chat widget — a self-contained, production-ready React component
- Structured actions — renders phone numbers and links as tappable buttons directly from verified data
- Session-based conversation memory with browser-side persistence
- Graceful error handling — friendly fallback messages for network, timeout, and server errors

## Tech Stack

**Backend:** FastAPI (Python), OpenAI API (GPT-4o-mini + text-embedding-3-small), Qdrant vector database, Pydantic

**Frontend:** Next.js 14 (App Router), TypeScript, Tailwind CSS, Framer Motion, lucide-react

## Architecture

User sends a message → message is embedded and matched against ZERO's knowledge base in Qdrant → if a confident match is found, the retrieved context is passed to GPT-4o-mini to generate a grounded answer → if no confident match exists, a safe fallback response is returned instead of guessing.

---

## Prerequisites — accounts you need before touching any code

You need **your own** accounts for these two services. Do not ask a teammate for their API key — usage is billed to whoever's key it is, so everyone needs their own.

1. **OpenAI API key**
   - Go to https://platform.openai.com/api-keys → create a new key
   - Requires billing to be set up on the account (pay-as-you-go). Running this whole project end-to-end costs well under $1 in OpenAI usage for testing.
   - Copy the key somewhere safe — OpenAI only shows it to you once.

2. **Qdrant Cloud account (free)**
   - Go to https://cloud.qdrant.io → sign up
   - Click **Create Cluster**
   - ⚠️ Make sure you select the **Free** tier, not "Dedicated Cluster" (Dedicated costs ~$29/month — Free is $0 and is more than enough for this project's 20 FAQ entries)
   - Once created, open the cluster and copy its **Cluster URL** (looks like `https://xxxxxxxx.region.cloud.qdrant.io:6333`)
   - Go to the cluster's **API Keys** tab and create one — copy it

3. **Software installed locally**
   - Python 3.11 or newer
   - Node.js 18 or newer
   - Git

---

## Backend Setup

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment:
```bash
# Windows (PowerShell or CMD):
.venv\Scripts\activate

# Mac/Linux:
source .venv/bin/activate
```
You'll know it worked when you see `(.venv)` at the start of your terminal prompt.

Install dependencies (this takes a minute or two):
```bash
pip install -r requirements.txt
```

**Create your real environment file — this step trips people up, read carefully:**
```bash
# Windows:
copy .env.example .env

# Mac/Linux:
cp .env.example .env
```
> ⚠️ `.env.example` is just a template — the app never reads it. You must create an actual `.env` file (the command above does this) and put your real keys in **that** file. Open `.env` (not `.env.example`) with a text editor and fill in:
> ```
> OPENAI_API_KEY=sk-...your real key...
> QDRANT_URL=https://xxxxxxxx.region.cloud.qdrant.io:6333
> QDRANT_API_KEY=...your real Qdrant API key...
> ```

Validate the FAQ data (should report 0 errors):
```bash
python -m scripts.validate_faq
```

Load the FAQ data into Qdrant (this calls OpenAI to generate embeddings — costs a fraction of a cent):
```bash
python -m scripts.ingest_faq
```
You should see a log line at the end confirming 20 points were uploaded.

Start the backend:
```bash
uvicorn app.main:app --reload --port 8000
```
Open **http://localhost:8000/docs** in a browser — if you see the API documentation page, the backend is running correctly. **Leave this terminal open.**

---

## Frontend Setup

Open a **new terminal** (leave the backend one running):

```bash
cd frontend
npm install
```

```bash
# Windows:
copy .env.local.example .env.local

# Mac/Linux:
cp .env.local.example .env.local
```
Open `.env.local` and confirm it points to your backend:
```
NEXT_PUBLIC_ZERO_CHAT_API_URL=http://localhost:8000
```

```bash
npm run dev
```
Open **http://localhost:3000** — you'll see a floating chat button bottom-right. Click it and try asking: *"خدمات زيرو"* or *"كيف أتواصل مع الموارد البشرية؟"*

---

## Troubleshooting — real issues we've actually hit

**`.venv\Scripts\activate` → "The system cannot find the path specified"**
The virtual environment wasn't created yet. Run `python -m venv .venv` first (see Backend Setup above), then try activating again.

**`ResponseHandlingException: ... handshake operation timed out`** when running `ingest_faq`
This is usually a temporary network hiccup, not a real config problem. Just run `python -m scripts.ingest_faq` again. If it keeps failing every time, check that your Qdrant cluster status shows "Healthy" in the Qdrant Cloud dashboard, and temporarily disable antivirus/firewall HTTPS scanning if you have one — some antivirus software (Kaspersky, ESET, etc.) intercepts HTTPS and breaks Python's SSL connections even though the browser works fine.

**`Qdrant search failed: Unexpected Response: 400 (Bad Request)` / `"Index required but not found for 'language'"`**
This was a real bug in an earlier version of `vector_store.py` — it's fixed now (the collection setup automatically creates the required index). If you still hit this, make sure you're on the latest version of this repo, then delete and let the collection recreate itself:
```bash
python -c "from app.rag.vector_store import get_vector_store; vs = get_vector_store(); vs._client.delete_collection(vs._collection_name); vs.ensure_collection(); print('done')"
python -m scripts.ingest_faq
```

**Chatbot replies "عذرًا، لا تتوفر لدي هذه المعلومة" to every question**
The ingestion step didn't complete successfully. Go back and re-run `python -m scripts.ingest_faq` and read its output for errors.

**Frontend can't reach the backend / CORS errors in browser console**
Check `backend/.env` has `CORS_ORIGINS=http://localhost:3000` and that the backend terminal is still running.

---

## API Reference

**POST** `/api/v1/chat/message`

Request body: `message` (string, required), `session_id` (string, optional — omit on the first message)

Response body: `session_id`, `answer`, `language` (`ar`/`en`), `sources`, `actions` (array of `{type, label, value/url}`), `answered` (boolean — `false` when the fallback message was used)

## Project Structure

```
zero-chatbot/
├── backend/          # FastAPI + RAG pipeline
│   ├── app/
│   │   ├── api/       # Route handlers
│   │   ├── rag/        # Embeddings, retrieval, generation, prompts
│   │   ├── schemas/     # Pydantic models
│   │   └── services/     # Business logic
│   ├── data/            # Knowledge base (FAQ dataset)
│   └── scripts/          # Ingestion & validation scripts
└── frontend/          # Next.js chat widget
    ├── components/chat/  # UI components
    ├── hooks/              # useChat, useAutoScroll, useAutoFocus
    ├── services/            # API client
    └── types/                # Shared TypeScript types
```

## License

Private project — internal use for ZERO.
