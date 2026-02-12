from fastapi import FastAPI
from app.api.routes.youtube import router as youtube_router
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s"
)
logger = logging.getLogger("youtube_rag")
logger.info("Starting YouTube RAG API...")

app = FastAPI(title="YouTube RAG API")

app.include_router(youtube_router)
