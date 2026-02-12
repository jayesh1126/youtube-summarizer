from app.services.embedding_service import embed_texts
from app.services.vector_service import retrieve_similar
from openai import OpenAI
import os
import logging

logger = logging.getLogger("youtube_rag")

client = OpenAI(
    base_url="https://models.github.ai/inference",
    api_key=os.getenv("GITHUB_API_KEY"),
)

def summarize(video_id: str):
    """Summarize a YouTube video using embeddings and RAG."""

    logger.info(f"[{video_id}] Creating query embedding for summarization...")
    query_embedding = embed_texts(["Summarize this video"])[0]
    logger.info(f"[{video_id}] Embedding length: {len(query_embedding)}")

    logger.info(f"[{video_id}] Retrieving similar chunks...")
    chunks = retrieve_similar(video_id, query_embedding)
    logger.info(f"[{video_id}] Retrieved {len(chunks)} chunks")

    context = "\n\n".join(chunks)
    logger.info(f"[{video_id}] Context length: {len(context)}")

    prompt = f"""
    You are summarizing a YouTube video.

    Use ONLY the content below.

    Content:
    {context}

    Return:
    - Bullet summary
    - Key takeaways
    """

    try:
        logger.info(f"[{video_id}] Calling LLM for summary...")
        response = client.chat.completions.create(
            model="openai/gpt-4o",
            messages=[{"role": "user", "content": prompt}],
        )
        logger.info(f"[{video_id}] LLM responded successfully")
        
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"[{video_id}] LLM call failed: {e}")
        raise

def answer_question(prompt: str):
    """Answer a user question using the RAG pipeline."""
    logger.info("Answering user question via LLM...")
    try:
        response = client.chat.completions.create(
            model="openai/gpt-4o",
            messages=[{"role": "user", "content": prompt}],
        )
        logger.info("LLM responded successfully to question")
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"LLM call for question failed: {e}", exc_info=True)
        raise
