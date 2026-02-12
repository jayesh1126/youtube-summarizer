from fastapi import APIRouter
from pydantic import BaseModel
from app.services.transcript_service import extract_video_id, get_transcript
from app.services.chunking_service import chunk_text
from app.services.embedding_service import embed_texts
from app.services.vector_service import store_chunks, retrieve_similar
from app.services.rag_service import summarize, answer_question
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.db.models import VideoChunk
import logging

logger = logging.getLogger("youtube_rag")
router = APIRouter(prefix="/youtube", tags=["youtube"])

class YoutubeRequest(BaseModel):
    url: str
class YoutubeChatRequest(BaseModel):
    url: str
    question: str

@router.post("/summarize")
def summarize_video(req: YoutubeRequest):
    video_id = extract_video_id(req.url)
    logger.info(f"[{video_id}] /summarize endpoint called")

    transcript = get_transcript(video_id)
    logger.info(f"[{video_id}] Transcript fetched ({len(transcript)} characters)")

    chunks = chunk_text(transcript)
    logger.info(f"[{video_id}] Transcript split into {len(chunks)} chunks")

    embeddings = embed_texts(chunks)
    store_chunks(video_id, chunks, embeddings)

    summary = summarize(video_id)
    logger.info(f"[{video_id}] Summarization complete")

    return {"summary": summary}

@router.post("/chat")
def chat_video(req: YoutubeChatRequest):
    video_id = extract_video_id(req.url)
    logger.info(f"[{video_id}] /chat endpoint called with question: {req.question}")

    db: Session = SessionLocal()
    existing = db.query(VideoChunk).filter(VideoChunk.video_id == video_id).first()
    db.close()

    if existing:
        logger.info(f"[{video_id}] Video already in DB, retrieving relevant chunks")
        chunks = retrieve_similar(video_id, embed_texts([req.question])[0])
    else:
        logger.info(f"[{video_id}] Video not in DB, fetching transcript and storing embeddings")
        transcript = get_transcript(video_id)
        chunks_text = chunk_text(transcript)
        embeddings = embed_texts(chunks_text)
        store_chunks(video_id, chunks_text, embeddings)
        chunks = retrieve_similar(video_id, embed_texts([req.question])[0])

    context = "\n\n".join(chunks)

    prompt = f"""
    You are answering a question about a YouTube video.

    Question: {req.question}

    Use ONLY the content below from the video:

    Content:
    {context}
    """

    answer = answer_question(prompt)
    logger.info(f"[{video_id}] Answer generated successfully")
    return {"answer": answer}