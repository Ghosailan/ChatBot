\# ZERO AI Customer Support Chatbot



An AI-powered customer support chatbot for ZERO, a company specialized in event and conference management. Built with a Retrieval-Augmented Generation (RAG) architecture to answer customer questions accurately using ZERO's own verified knowledge base — never fabricating information.



\## Features



\- RAG-based Q\&A — retrieves relevant company information before generating any answer, preventing hallucinations

\- Arabic-first, English-supported — automatic language detection and response matching

\- Embeddable chat widget — a self-contained, production-ready React component

\- Structured actions — renders phone numbers and links as tappable buttons directly from verified data

\- Session-based conversation memory with browser-side persistence

\- Graceful error handling — friendly fallback messages for network, timeout, and server errors



\## Tech Stack



Backend: FastAPI (Python), OpenAI API (GPT-4o-mini + text-embedding-3-small), Qdrant vector database, Pydantic



Frontend: Next.js 14 (App Router), TypeScript, Tailwind CSS, Framer Motion, lucide-react



\## Architecture



User sends a message. The message is embedded and matched against ZERO's knowledge base in Qdrant. If a confident match is found, the retrieved context is passed to GPT-4o-mini to generate a grounded answer. If no confident match exists, a safe fallback response is returned instead of guessing.



\## Getting Started



Backend setup:

cd backend

python -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env

python -m scripts.validate\_faq

python -m scripts.ingest\_faq

uvicorn app.main:app --reload --port 8000



Frontend setup:

cd frontend

npm install

cp .env.local.example .env.local

npm run dev



Then visit http://localhost:3000 to see the widget in action.



\## API



POST /api/v1/chat/message



Request body: message (string), session\_id (optional string)



Response body: session\_id, answer, language, sources, actions, answered



\## License



Private project — internal use for ZERO.

