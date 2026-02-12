from app.services.embedding_service import embed_texts
from app.services.vector_service import retrieve_similar
from openai import OpenAI
import os

client = OpenAI(
    base_url="https://models.github.ai/inference",
    api_key=os.getenv("GITHUB_API_KEY"),
)

def summarize(video_id: str):
    print("STEP 1: Creating query embedding...")
    query_embedding = embed_texts(["Summarize this video"])[0]
    print("Embedding length:", len(query_embedding))

    print("STEP 2: Retrieving similar chunks...")
    chunks = retrieve_similar(video_id, query_embedding)
    print("Retrieved chunks:", len(chunks))

    context = "\n\n".join(chunks)
    print("Context length:", len(context))

    prompt = f"""
    You are summarizing a YouTube video.

    Use ONLY the content below.

    Content:
    {context}

    Return:
    - Bullet summary
    - Key takeaways
    """

    print("STEP 3: Calling LLM...")
    response = client.chat.completions.create(
        model="openai/gpt-4o",
        messages=[{"role": "user", "content": prompt}],
    )

    print("STEP 4: LLM responded")

    return response.choices[0].message.content
