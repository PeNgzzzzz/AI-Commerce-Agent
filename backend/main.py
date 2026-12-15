from __future__ import annotations

import logging
import os
import tempfile
import threading
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image, UnidentifiedImageError
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel, Field

from .agent import (
    get_agent_response,
    process_catalog_image_query,
    process_image_query,
    process_multimodal_query,
)
from .config import get_settings
from .dialogue import reset_memory as clear_session
from .embeddings import ensure_indexes_loaded, get_clip_components
from .http_service import Runtime, ServiceMiddleware
from .ltr import get_ranker
from .memory import memory_status
from .metrics import observe_turn, registry
from .shared_session import SessionConflict, SessionUnavailable, check_session_store
from .taste import FEATURES, load_model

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


def _load_resources(*, startup: bool) -> None:
    if not settings.use_mock_openai and not settings.openai_api_key:
        raise RuntimeError("Configure OPENAI_API_KEY or set USE_MOCK_OPENAI=true.")
    if settings.local_ranker != "rules" and not (settings.enable_reranking and settings.clip_text_enabled):
        raise RuntimeError("The learned ranker requires CLIP text and reranking.")
    ensure_indexes_loaded(
        force_rebuild=startup and settings.force_rebuild_indexes,
        allow_build=startup and settings.auto_build_indexes,
    )
    if settings.warmup_clip_model:
        get_clip_components()
    if settings.local_ranker != "rules":
        get_ranker()
    if settings.enable_personalization and settings.personalization_policy in FEATURES:
        if (
            not settings.clip_text_enabled
            or not settings.enable_reranking
            or settings.local_ranker != "ltr-guarded"
        ):
            raise RuntimeError("Learned personalization requires local CLIP and the ltr-guarded ranker.")
        load_model(settings.personalization_model_dir, settings.personalization_policy)


def _warmup(runtime: Runtime) -> None:
    try:
        _load_resources(startup=True)
        logger.info("Retrieval warmup completed")
    except Exception:
        runtime.failed = True
        logger.exception("Retrieval warmup failed")
    finally:
        runtime.warming = False


@asynccontextmanager
async def lifespan(application: FastAPI):
    configure_logging()
    runtime = application.state.runtime = Runtime()
    if settings.enable_background_warmup:
        runtime.warming = True
        threading.Thread(
            target=_warmup,
            args=(runtime,),
            name="retrieval-warmup",
            daemon=True,
        ).start()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.state.runtime = Runtime()
app.mount("/images", StaticFiles(directory=str(settings.images_dir)), name="images")
app.add_middleware(ServiceMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.normalized_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=[settings.session_header_key, "X-Request-Id", "Server-Timing", "Retry-After"],
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    expected_turn: int | None = Field(default=None, ge=0, strict=True)


class SimilarProductRequest(BaseModel):
    product_id: str = Field(min_length=1, max_length=128)
    expected_turn: int | None = Field(default=None, ge=0, strict=True)


@app.exception_handler(SessionConflict)
async def conflict_response(_: Request, __: SessionConflict):
    return JSONResponse(
        {"detail": "The conversation changed during this request. Please try again."}, status_code=409
    )


@app.exception_handler(SessionUnavailable)
async def storage_response(_: Request, __: SessionUnavailable):
    return JSONResponse(
        {"detail": "Session storage is unavailable."}, status_code=503, headers={"Retry-After": "2"}
    )


@app.exception_handler(Exception)
async def error_response(request: Request, _: Exception):
    # Starlette's outer error handler runs after the request middleware unwinds.
    return JSONResponse(
        {"detail": "The shopping request failed."},
        status_code=500,
        headers={"X-Request-Id": request.state.request_id, "Cache-Control": "no-store"},
    )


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
def readyz(request: Request):
    runtime = request.app.state.runtime
    if runtime.warming:
        raise HTTPException(status_code=503, detail="Retrieval is warming up.")
    if runtime.failed:
        raise HTTPException(status_code=503, detail="Retrieval startup failed.")
    check_session_store()
    try:
        _load_resources(startup=False)
    except (RuntimeError, OSError, ValueError, ImportError, KeyError) as exc:
        raise HTTPException(status_code=503, detail="Retrieval is unavailable.") from exc
    return {"status": "ready", "sessions": settings.session_backend, "ranker": settings.local_ranker}


@app.get("/metrics", include_in_schema=False)
def metrics():
    return Response(generate_latest(registry), headers={"Content-Type": CONTENT_TYPE_LATEST})


# Sync handlers run on FastAPI's worker pool rather than blocking its event loop.
@app.post("/chat")
def chat(request_data: ChatRequest, request: Request):
    return observe_turn(
        get_agent_response(
            request_data.message, request.state.session_id, expected_turn=request_data.expected_turn
        )
    )


@app.post("/search-image")
def search_image(
    file: UploadFile, request: Request, expected_turn: Annotated[int | None, Form(ge=0)] = None
):
    with temporary_image(file) as path:
        return observe_turn(
            process_image_query(path, request.state.session_id, expected_turn=expected_turn)
        )


@app.post("/search-similar-product")
def search_similar_product(request_data: SimilarProductRequest, request: Request):
    return observe_turn(
        process_catalog_image_query(
            request_data.product_id, request.state.session_id, expected_turn=request_data.expected_turn
        )
    )


@app.post("/chat-multimodal")
def chat_multimodal(
    request: Request,
    message: Annotated[str, Form(max_length=4000)] = "",
    expected_turn: Annotated[int | None, Form(ge=0)] = None,
    file: Annotated[UploadFile | None, File()] = None,
):
    if file is None:
        return observe_turn(
            get_agent_response(message, request.state.session_id, expected_turn=expected_turn)
        )
    with temporary_image(file) as path:
        return observe_turn(
            process_multimodal_query(message, path, request.state.session_id, expected_turn=expected_turn)
        )


@app.get("/memory-status")
def get_memory_status(request: Request):
    return memory_status(request.state.session_id)


@app.post("/reset-memory")
def reset_memory(request: Request):
    clear_session(request.state.session_id)
    return {"type": "chat", "response": "Conversation and saved preferences cleared.", "products": []}
