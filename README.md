# YouTube Summarizer with RAG & pgvector

A **FastAPI service** that takes a YouTube URL, fetches its transcript, chunks it, embeds it into PostgreSQL using **pgvector**, and generates a summary via a **RAG pipeline**.

---

## Workflow

```text
YouTube URL
   ↓
Transcript fetch
   ↓
Normalize text
   ↓
Chunk transcript
   ↓
Embed chunks
   ↓
Store in Postgres (pgvector)
   ↓
Retrieve relevant chunks
   ↓
LLM summary (RAG)
   ↓
Return structured summary
```

---

## Database Schema

The project stores chunks and embeddings in **PostgreSQL with pgvector**:

```sql
CREATE TABLE video_chunks (
  id uuid PRIMARY KEY,
  video_id text,
  chunk_index int,
  content text,
  embedding vector(1536)
);

-- Optional: for faster vector similarity search
CREATE INDEX ON video_chunks USING ivfflat (embedding vector_cosine_ops);
```

### Viewing Data with pgAdmin

You can use **pgAdmin** to browse and manage your Postgres database:

1. Install **pgAdmin**: [https://www.pgadmin.org/](https://www.pgadmin.org/)
2. Connect to your Postgres database using host, port, database, username, and password.
3. Browse the `video_chunks` table:

   * View embeddings stored in the `embedding` column.
   * Run SQL queries to test similarity searches.

---

## Running the Service

### 1. Clone the repo

```bash
git clone <repo-url>
cd youtube-summarizer
```

### 2. Create & activate a virtual environment

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# Linux/macOS
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set environment variables

```powershell
# Windows PowerShell
$Env:GITHUB_API_KEY="<your-github-token>"
$Env:DATABASE_URL="postgresql://user:password@localhost:5432/yourdb"
```

### 5. Run the FastAPI service

```bash
uvicorn app.main:app --reload
```

### 6. Test the API

Send a POST request to `/youtube/summarize` with a JSON body:

```json
{
  "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}
```

The service will return a **bullet summary and key takeaways**.

---

## Notes

* Ensure your GitHub token has `models:read` permissions.
* `pgvector` allows vector similarity search directly in PostgreSQL.
* You can use **pgAdmin** to visualize embeddings, inspect stored chunks, and run test queries.
* The RAG pipeline ensures the LLM only sees relevant context from the video transcript.
