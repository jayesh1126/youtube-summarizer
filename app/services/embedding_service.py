import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url="https://models.github.ai/inference",
    api_key=os.getenv("GITHUB_API_KEY"),
)

def embed_texts(texts: list[str]):
    response = client.embeddings.create(
        model="openai/text-embedding-3-small",
        input=texts,
    )
    return [d.embedding for d in response.data]
