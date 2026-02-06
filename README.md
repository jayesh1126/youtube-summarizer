A FastAPI service that takes a YouTube URL, fetches its transcript, chunks and embeds it into Postgres (pgvector), then runs a RAG pipeline to generate a summary.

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