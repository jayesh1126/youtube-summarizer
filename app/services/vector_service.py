from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.db.models import VideoChunk
from sqlalchemy import text

def store_chunks(video_id: str, chunks: list[str], embeddings: list[list[float]]):
    db: Session = SessionLocal()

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
    db.close()


def retrieve_similar(video_id: str, query_embedding: list[float], k=8):
    db = SessionLocal()

    # convert to comma-separated string
    embedding_str = ",".join(map(str, query_embedding))

    sql = f"""
        SELECT content
        FROM video_chunks
        WHERE video_id = :video_id
        ORDER BY embedding <-> '[{embedding_str}]'::vector
        LIMIT :k
    """

    result = db.execute(text(sql), {"video_id": video_id, "k": k})
    rows = result.fetchall()
    db.close()

    return [row[0] for row in rows]
