# Trace Archive MVP

MySQL-only MVP for SWE Agent experience library with tag-first retrieval and MCP-style tool endpoints.

## 1. Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
```

## 2. Init DB

```bash
mysql -uroot -proot < scripts/init_db.sql
```

## 3. Run service

```bash
uvicorn app.main:app --reload --port 8000
```

## 4. APIs

All APIs require header `x-api-token: dev-token`.

- `POST /api/experiences`
- `GET /api/experiences/{id}`
- `POST /api/search`
- `GET /api/tags`

## 5. MCP tool endpoints

- `POST /mcp/experience.upsert`
- `POST /mcp/experience.search`
- `GET /mcp/experience.get/{experience_id}`
- `GET /mcp/tag.list`

## 6. Retrieval flow

1. Query candidate chunks by tags from MySQL.
2. Compute query embedding in app.
3. Score cosine similarity in app.
4. Return top-k chunks with experience metadata.
