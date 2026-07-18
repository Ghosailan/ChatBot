# ZERO FAQ Knowledge Base — Data Guide

## Which file to replace

**`backend/data/knowledge_base/zero_faq_ar.json`**

This is the single source file the entire RAG pipeline reads from
(`app/ingestion/faq_loader.py` → `DEFAULT_FAQ_PATH`). Replace its contents
with the real ZERO company Q&A data, **keeping the same file name and path**,
and no other file needs to change.

If you'd prefer to keep the sample data around for reference, save the real
data under a different file name (e.g. `zero_faq_ar_official.json`) and pass
it explicitly when ingesting:
```bash
python -m scripts.ingest_faq --file data/knowledge_base/zero_faq_ar_official.json
```
Note: the loader itself still defaults to `zero_faq_ar.json`, so if you use a
different file name you must always pass `--file` explicitly, both now and
in any future automation (CI/CD, scheduled re-ingestion, etc.).

## Required JSON structure

The file is a JSON **array** of FAQ entry objects. Each object:

```json
{
  "id": "faq_001",
  "category": "services",
  "question_ar": "ما هي الخدمات التي تقدمها ZERO؟",
  "answer_ar": "تقدم ZERO مجموعة متكاملة من الخدمات تشمل ...",
  "question_en": null,
  "answer_en": null,
  "tags": ["خدمات", "تنظيم فعاليات"]
}
```

### Field reference

| Field | Required | Type | Notes |
|---|---|---|---|
| `id` | **Yes** | string | Must be **unique** across the whole file. Used to generate the vector's storage ID, and returned to the frontend as a `source` reference. Suggested convention: `faq_001`, `faq_002`, ... (zero-padded, sequential). Changing an existing entry's `id` will create a *new* vector rather than updating the old one — see "Re-ingesting" below. |
| `category` | **Yes** | string | Free-text, but for consistency (and future analytics/filtering) please reuse one of the existing categories unless a new one is genuinely needed: `about`, `services`, `locations`, `contact`, `careers`, `training`, `events`. |
| `question_ar` | **Yes** | string | The Arabic question. This is the primary language — every entry must have this filled in. |
| `answer_ar` | **Yes** | string | The Arabic answer. Keep it self-contained (a customer should get a complete answer without needing outside context) but concise. |
| `question_en` | No | string or `null` | English translation of the question. Leave `null`/omit if not yet translated — the pipeline handles this automatically (see below). |
| `answer_en` | No | string or `null` | English translation of the answer. Must be provided together with `question_en` — providing only one of the pair is ignored by the loader. |
| `tags` | No | array of strings | Free-text keywords for the entry. Not currently used for filtering, but stored as metadata for future search/analytics features. Safe to leave as `[]`. |

### English content

You do **not** need to translate everything before replacing the file.
`FAQLoader` checks each entry individually: if `question_en` **and**
`answer_en` are both present, it automatically indexes an English version
of that entry alongside the Arabic one. Entries without English fields are
simply Arabic-only — no errors, no code changes needed. This means you can
ship the Arabic FAQ now and backfill English translations entry-by-entry
over time.

## Content-writing guidelines (important for answer quality)

Because the chatbot answers **only** from what's in this file, the quality
of retrieval and generation is entirely bounded by how these entries are
written:

- **Make each answer self-contained.** Don't write "as mentioned above" or
  rely on context from other entries — each Q&A pair is retrieved and used
  independently.
- **One topic per entry.** If a real FAQ document has one question covering
  three unrelated topics, split it into three entries. This significantly
  improves retrieval precision.
- **Avoid duplicate/near-duplicate questions** across different `id`s with
  conflicting answers — this confuses retrieval and can cause the bot to
  surface an outdated answer.
- **Write questions the way a real customer would ask them**, not how an
  internal document phrases them. Retrieval matches on question phrasing.

## Validating before ingestion

Before running the ingestion script against real data, validate the file
structurally:

```bash
cd backend
python -m scripts.validate_faq --file data/knowledge_base/zero_faq_ar.json
```

This checks: valid JSON, every entry matches the schema, no duplicate
`id`s, no empty required fields, and prints a summary by category. It does
**not** call OpenAI or Qdrant — it's a pure offline structural check. See
`scripts/validate_faq.py`.

## Re-ingesting after replacing the file

Once the file is validated, re-run ingestion so Qdrant reflects the new
content:

```bash
python -m scripts.ingest_faq
```

**Important — full replacement vs. partial update:**

- If you keep the **same `id`s** for entries you're editing, ingestion
  correctly **overwrites** the existing vector for that entry (the vector
  store ID is deterministically derived from the FAQ `id`).
- If you **remove** entries or change their `id`s, the *old* vectors are
  **not** automatically deleted — they'll remain in Qdrant as orphaned,
  stale points that could still be retrieved.

Since this is a full swap of sample data for real data, the safe approach
is to clear the collection before ingesting, so nothing from the sample
FAQ lingers:

```bash
python -c "
from app.rag.vector_store import get_vector_store
vs = get_vector_store()
vs._client.delete_collection(vs._collection_name)
vs.ensure_collection()
print('Collection reset — ready for fresh ingestion.')
"
python -m scripts.ingest_faq
```

(This uses the existing `VectorStore`/`ensure_collection` methods as-is —
no pipeline code was changed to support this; it's just an operational
sequence.)

## Quick checklist

1. Write the real FAQ content into `backend/data/knowledge_base/zero_faq_ar.json` following the schema above.
2. Run `python -m scripts.validate_faq` — fix any errors reported.
3. Reset the Qdrant collection (snippet above) if this is a full data replacement.
4. Run `python -m scripts.ingest_faq`.
5. Test a few real questions against `POST /api/v1/chat/message` to confirm retrieval quality before moving to the frontend.
