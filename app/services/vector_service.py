from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.db.models import VideoChunk
from sqlalchemy import text
import logging

logger = logging.getLogger("youtube_rag")


def store_chunks(video_id: str, chunks: list[str], embeddings: list[list[float]]):
    """Store video chunks and embeddings in Postgres."""
    logger.info(f"[{video_id}] Storing {len(chunks)} chunks in the database...")
    db: Session = SessionLocal()

    try:
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            db.add(
                VideoChunk(
                    video_id=video_id,
                    chunk_index=i,
                    content=chunk,
                    embedding=embedding
                )
            )
        db.commit()
        logger.info(f"[{video_id}] Successfully stored chunks")
    except Exception as e:
        db.rollback()
        logger.error(f"[{video_id}] Failed to store chunks: {e}", exc_info=True)
        raise
    finally:
        db.close()


def retrieve_similar(video_id: str, query_embedding: list[float], k=8) -> list[str]:
    """Retrieve top-k similar chunks for a video from Postgres."""
    logger.info(f"[{video_id}] Retrieving top-{k} similar chunks from database...")
    db = SessionLocal()
    try:
        embedding_str = ",".join(map(str, query_embedding))
        sql = """
            SELECT content
            FROM video_chunks
            WHERE video_id = :video_id
            ORDER BY embedding <-> '[{embedding}]'::vector
            LIMIT :k
        """.format(embedding=embedding_str)

        result = db.execute(text(sql), {"video_id": video_id, "k": k})
        rows = result.fetchall()
        logger.info(f"[{video_id}] Retrieved {len(rows)} chunks")
        return [row[0] for row in rows]
    except Exception as e:
        logger.error(f"[{video_id}] Failed to retrieve similar chunks: {e}", exc_info=True)
        raise
    finally:
        db.close()
