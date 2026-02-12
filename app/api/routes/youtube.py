from fastapi import APIRouter
from pydantic import BaseModel
from app.services.transcript_service import extract_video_id, get_transcript
from app.services.chunking_service import chunk_text
from app.services.embedding_service import embed_texts
from app.services.vector_service import store_chunks
from app.services.rag_service import summarize

router = APIRouter(prefix="/youtube", tags=["youtube"])

class YoutubeRequest(BaseModel):
    url: str

@router.post("/summarize")
def summarize_video(req: YoutubeRequest):

    video_id = extract_video_id(req.url)

    transcript = get_transcript(video_id)
    chunks = chunk_text(transcript)
    embeddings = embed_texts(chunks)

    store_chunks(video_id, chunks, embeddings)

    summary = summarize(video_id)

    return {"summary": summary}
