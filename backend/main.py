from __future__ import annotations

import logging
import os
import tempfile
import threading
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, Field

from .agent import (
    get_agent_response,
    process_catalog_image_query,
    process_image_query,
    process_multimodal_query,
)
from .config import get_settings
from .dialogue import reset_memory as clear_session
from .embeddings import ensure_indexes_loaded, warmup_retrieval_resources

settings = get_settings()
logger = logging.getLogger(__name__)
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("TRANSFORMERS_NO_ADVISORY_WARNINGS", "1")
if settings.hf_token:
    os.environ.setdefault("HF_TOKEN", settings.hf_token)


def configure_logging() -> None:
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
    third_party_level = getattr(logging, settings.third_party_log_level.upper(), logging.WARNING)
    for logger_name in [
        "httpx",
        "httpx2",
        "httpcore",
        "openai",
        "huggingface_hub",
        "transformers",
        "transformers.modeling_utils",
        "transformers.tokenization_utils_base",
        "faiss",
    ]:
        logging.getLogger(logger_name).setLevel(third_party_level)


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    if settings.enable_background_warmup:
        threading.Thread(
            target=warmup_retrieval_resources,
            name="retrieval-warmup",
            daemon=True,
        ).start()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.mount("/images", StaticFiles(directory=str(settings.images_dir)), name="images")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.normalized_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=[settings.session_header_key],
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    expected_turn: int | None = Field(default=None, ge=0, strict=True)


class SimilarProductRequest(BaseModel):
    product_id: str = Field(min_length=1, max_length=128)


@app.middleware("http")
async def assign_session(request: Request, call_next):
    # Independent clients can share an IP (NAT, localhost, reverse proxies).
    session_id = request.headers.get(settings.session_header_key, "").strip()
    request.state.session_id = session_id or uuid4().hex
    response = await call_next(request)
    response.headers[settings.session_header_key] = request.state.session_id
    return response


@contextmanager
def temporary_image(file: UploadFile):
    data = file.file.read(settings.max_upload_bytes + 1)
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail="Image too large.")
    with tempfile.TemporaryDirectory() as directory:
        # Never use the client-supplied filename for a server-side path.
        path = Path(directory) / "image"
        path.write_bytes(data)
        try:
            with Image.open(path) as image:
                if image.format not in {"PNG", "JPEG", "WEBP"}:
                    raise HTTPException(status_code=415, detail="Choose a JPEG, PNG or WebP image.")
                if image.width * image.height > 25_000_000:
                    raise HTTPException(status_code=413, detail="Image dimensions too large.")
                extension = image.format.lower()
                image.verify()
        except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError) as exc:
            raise HTTPException(status_code=422, detail="Invalid image.") from exc
        yield str(path.rename(path.with_suffix("." + extension)))


@app.get("/healthz")
async def healthz():
    return {"status": "ok", "service": settings.app_name}


@app.get("/readyz")
def readyz():
    try:
        ensure_indexes_loaded(force_rebuild=False)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Retrieval is unavailable.") from exc
    return {"status": "ready"}


# Sync handlers run on FastAPI's worker pool rather than blocking its event loop.
@app.post("/chat")
def chat(request_data: ChatRequest, request: Request):
    return get_agent_response(
        request_data.message, request.state.session_id, expected_turn=request_data.expected_turn
    )


@app.post("/search-image")
def search_image(file: UploadFile, request: Request):
    with temporary_image(file) as path:
        return process_image_query(path, request.state.session_id)


@app.post("/search-similar-product")
def search_similar_product(request_data: SimilarProductRequest, request: Request):
    return process_catalog_image_query(request_data.product_id, request.state.session_id)


@app.post("/chat-multimodal")
def chat_multimodal(
    request: Request,
    message: Annotated[str, Form(max_length=4000)] = "",
    expected_turn: Annotated[int | None, Form(ge=0)] = None,
    file: Annotated[UploadFile | None, File()] = None,
):
    if file is None:
        return get_agent_response(message, request.state.session_id, expected_turn=expected_turn)
    with temporary_image(file) as path:
        return process_multimodal_query(message, path, request.state.session_id)


@app.post("/reset-memory")
def reset_memory(request: Request):
    clear_session(request.state.session_id)
    return {"type": "chat", "response": "Conversation and saved preferences cleared.", "products": []}
