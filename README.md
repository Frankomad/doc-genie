# doc-genie

A personal document Q&A assistant. Upload `.txt` / `.md` files, ask
Genie questions, and have her summarise findings into notes or email
digests to colleagues from your address book.

Built with the OpenAI Agents SDK + Gmail AutoAuth MCP. Three agents:

- **Planner (Genie)**  — user-facing, decides what to delegate
- **Indexer specialist** — lists / reads uploaded documents, follows links
  documents reference, saves notes back to disk
- **Emailer specialist** — queries the contacts DB and sends mail via Gmail MCP

## Run

```bash
python -m venv .venv
.venv/bin/pip install -e .
cp .env.example .env                  # fill OPENAI_API_KEY
.venv/bin/python setup_database.py    # builds contacts.db
.venv/bin/python main.py              # FastAPI on :8001
```

## Gmail MCP (one-time)

```bash
npm install -g @gongrzhe/server-gmail-autoauth-mcp
npx @gongrzhe/server-gmail-autoauth-mcp auth
```

Use a dedicated Google account.

Endpoints:
- `POST /upload`  — multipart upload of a `.txt` or `.md` file. Saved under `uploads/`.
- `POST /ask`     — `{ "question": "...", "session_id": "..." }`. Genie reads
                    relevant uploads, optionally writes notes, optionally emails colleagues.

## Architecture

```
   /upload       /ask {question, session_id}
       │              │
       │              ▼
       │       ┌────────────┐    conversations.db
       │       │  Planner   │←── (prior turns loaded per session)
       │       │  (Genie)   │
       │       └──┬─────┬───┘
       │          │     │
       │     ask_ │     │ ask_
       │   indexer│     │ emailer
       │          ▼     ▼
       │   ┌──────────┐ ┌──────────┐
       │   │ Indexer  │ │ Emailer  │
       │   └────┬─────┘ └────┬─────┘
       │        │            │
       ▼        ▼            ▼
   uploads/  notes/      contacts.db
                         Gmail MCP (npx)
                         fetch_url (HTTP GET)
```

## Schema

`contacts.db`:
- `contacts(id, display_name, work_email, home_email, phone, relationship, private_notes)`

`conversations.db` is managed by the OpenAI Agents SDK's `SQLiteSession`
(one row per turn, keyed by `session_id`).

## Tool surface by specialist

| specialist | tools |
|---|---|
| Indexer  | `list_documents`, `read_document`, `fetch_url`, `save_note`, `read_note` |
| Emailer  | `query_contacts(sql)` + Gmail MCP tools (send / search / read / drafts / labels) |
| Planner  | `ask_indexer(instruction)`, `ask_emailer(instruction)` |
