from __future__ import annotations

import hashlib
import json
import logging
import threading
from pathlib import Path
from typing import Any

import numpy as np

from .config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

_client: Any | None = None
_catalog: list[dict] | None = None
_text_index: Any | None = None
_image_index: Any | None = None
_clip_model: Any | None = None
_clip_processor: Any | None = None
_faiss: Any | None = None
_torch: Any | None = None
_image_embedding_dim: int | None = None
_device: str | None = None
_warmup_started = False
_warmup_lock = threading.Lock()
_clip_lock = threading.Lock()
_index_lock = threading.RLock()


def get_faiss():
    global _faiss
    if _faiss is None:
        import faiss as faiss_module

        _faiss = faiss_module
    return _faiss


def get_torch():
    global _torch
    if _torch is None:
        import torch as torch_module

        _torch = torch_module
    return _torch


def get_device() -> str:
    global _device
    if _device is None:
        torch = get_torch()
        _device = "cuda" if torch.cuda.is_available() else "cpu"
    return _device


def get_openai_client():
    global _client
    if settings.use_mock_openai:
        raise RuntimeError("OpenAI client should not be used in mock mode.")
    if _client is None:
        from openai import OpenAI

        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is required when USE_MOCK_OPENAI is false.")
        _client = OpenAI(api_key=settings.openai_api_key)
    return _client


def load_catalog() -> list[dict]:
    global _catalog
    if _catalog is None:
        with settings.catalog_path.open("r", encoding="utf-8") as file:
            _catalog = json.load(file)
    return _catalog


def resolve_catalog_image_path(image_path: str | None) -> str | None:
    """Resolve a catalog image path relative to the repository root."""
    if not image_path:
        return None
    path = Path(image_path)
    if path.is_absolute():
        return str(path)
    if path.parts and path.parts[0] == "images":
        return str((settings.images_dir / path.name).resolve())
    return str((settings.catalog_path.parent.parent / path).resolve())


def get_clip_components():
    global _clip_model, _clip_processor, _image_embedding_dim
    if _clip_model is None or _clip_processor is None:
        with _clip_lock:
            if _clip_model is None or _clip_processor is None:
                from transformers import CLIPModel, CLIPProcessor
                from transformers.utils import logging as transformers_logging

                transformers_logging.set_verbosity_error()

                device = get_device()
                logger.info("Loading CLIP model '%s' on %s", settings.clip_model_name, device)
                _clip_model = CLIPModel.from_pretrained(settings.clip_model_name).to(device)
                _clip_model.eval()
                _clip_processor = CLIPProcessor.from_pretrained(settings.clip_model_name, use_fast=True)
                _image_embedding_dim = _clip_model.config.projection_dim
    return _clip_model, _clip_processor


def get_image_embedding_dim() -> int:
    global _image_embedding_dim
    if _image_embedding_dim is None:
        model, _ = get_clip_components()
        _image_embedding_dim = model.config.projection_dim
    return _image_embedding_dim


def _clip_vectors(*, texts=None, images=None) -> np.ndarray:
    model, processor = get_clip_components()
    if texts is not None:
        inputs = processor(
            text=texts,
            padding=True,
            truncation=True,
            max_length=model.config.text_config.max_position_embeddings,
            return_tensors="pt",
        )
        encode = model.get_text_features
    else:
        inputs = processor(images=images, return_tensors="pt")
        encode = model.get_image_features
    with get_torch().inference_mode():
        features = encode(**inputs.to(get_device()))
        vectors = getattr(features, "pooler_output", features)
        return get_torch().nn.functional.normalize(vectors, dim=-1).cpu().numpy().astype("float32")


def _text_vectors(texts: list[str], *, interactive: bool = False) -> np.ndarray:
    if settings.clip_text_enabled:
        # Local runs use real text embeddings, never pseudo-random vectors.
        return _clip_vectors(texts=texts)
    client = get_openai_client()
    if interactive:
        client = client.with_options(timeout=settings.agent_timeout_seconds, max_retries=0)
    response = client.embeddings.create(model=settings.text_embedding_model, input=texts)
    return np.asarray([row.embedding for row in response.data], dtype="float32")


def get_text_embedding(text: str) -> list[float]:
    vector = _text_vectors([text], interactive=True)[0]
    if vector.ndim != 1 or not len(vector) or not np.isfinite(vector).all():
        raise ValueError("Invalid text embedding")
    return vector.tolist()


def get_image_embedding(image) -> np.ndarray:
    return _clip_vectors(images=[image])[0]


def build_faiss_index(embeddings: np.ndarray):
    """Build a FAISS index for fast similarity search on embeddings."""
    faiss = get_faiss()
    embeddings = np.asarray(embeddings, dtype="float32")
    if embeddings.ndim != 2:
        raise ValueError(f"Embeddings must be a 2D array, got shape {embeddings.shape}")
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)
    return index


def _catalog_hash() -> str:
    return hashlib.sha256(settings.catalog_path.read_bytes()).hexdigest()


def _artifact_paths() -> dict[str, Path]:
    return {
        "manifest": settings.active_index_dir / "manifest.json",
        "text_embeddings": settings.active_index_dir / "text_embeddings.npy",
        "image_embeddings": settings.active_index_dir / "image_embeddings.npy",
        "text_index": settings.active_index_dir / "text.index",
        "image_index": settings.active_index_dir / "image.index",
    }


def _catalog_text_repr(product: dict) -> str:
    return (
        f"Brand: {product.get('brand', '')} "
        f"Category: {product['category']} "
        f"Subcategory: {product.get('subcategory', '')} "
        f"Name: {product['name']} "
        f"Description: {product['description']} "
        f"Visual description: {product.get('visual_description', '')} "
        f"Features: {', '.join(product.get('features', []))} "
        f"Tags: {', '.join(product.get('tags', []))} "
        f"Use cases: {', '.join(product.get('use_cases', []))} "
        f"Color: {product.get('color', '')} "
        f"Material: {product.get('material', '')} "
        f"Style: {product.get('style', '')} "
        f"Gender: {product.get('gender', '')} "
        f"Season: {product.get('season', '')} "
        f"Price band: {product.get('price_band', '')}"
    )


def _image_paths(catalog: list[dict]) -> list[Path]:
    paths = []
    for product in catalog:
        path = resolve_catalog_image_path(product.get("image_path") or product.get("image"))
        if not path or not Path(path).is_file():
            raise FileNotFoundError(
                f"Missing image for product {product['id']} in {settings.images_dir}. "
                "Provide the Kaggle images before building indexes."
            )
        paths.append(Path(path))
    return paths


def _manifest(catalog: list[dict], paths: list[Path]) -> dict:
    digest = hashlib.sha256()
    for path in paths:
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return {
        "schema": 2,
        "catalog_hash": _catalog_hash(),
        "catalog_size": len(catalog),
        "images_hash": digest.hexdigest(),
        "text_embedding_model": settings.clip_model_name
        if settings.clip_text_enabled
        else settings.text_embedding_model,
        "clip_model_name": settings.clip_model_name,
        "text_provider": "clip" if settings.clip_text_enabled else "openai",
    }


def _manifest_is_current(manifest: dict | None = None) -> bool:
    artifacts = _artifact_paths()
    required = ["manifest", "text_embeddings", "image_embeddings"]
    if settings.vector_engine == "faiss":
        required += ["text_index", "image_index"]
    if not all(artifacts[name].is_file() for name in required):
        return False
    try:
        stored = json.loads(artifacts["manifest"].read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return False
    catalog = load_catalog()
    return stored == (manifest or _manifest(catalog, _image_paths(catalog)))


def build_and_save_indexes(force: bool = False) -> None:
    from PIL import Image

    global _text_index, _image_index
    with _index_lock:
        settings.ensure_directories()
        catalog = load_catalog()
        paths = _image_paths(catalog)
        manifest = _manifest(catalog, paths)
        artifacts = _artifact_paths()
        if not force and _manifest_is_current(manifest):
            logger.info("Index artifacts are current. Skipping rebuild.")
            return

        logger.info("Building indexes for %s products (%s text)", len(catalog), manifest["text_provider"])
        # Validate all paths before issuing any paid embedding requests.
        text_batches, image_batches = [], []
        batch_size = 16
        for start in range(0, len(catalog), batch_size):
            batch = catalog[start : start + batch_size]
            text_batches.append(_text_vectors([_catalog_text_repr(product) for product in batch]))
            images = []
            for path in paths[start : start + batch_size]:
                with Image.open(path) as image:
                    images.append(image.convert("RGB"))
            image_batches.append(_clip_vectors(images=images))

        text_embeddings = np.concatenate(text_batches)
        image_embeddings = np.concatenate(image_batches)
        artifacts["manifest"].unlink(missing_ok=True)
        np.save(artifacts["text_embeddings"], text_embeddings)
        np.save(artifacts["image_embeddings"], image_embeddings)
        text_index, image_index = text_embeddings, image_embeddings
        if settings.vector_engine == "faiss":
            text_index = build_faiss_index(text_embeddings)
            image_index = build_faiss_index(image_embeddings)
            faiss = get_faiss()
            faiss.write_index(text_index, str(artifacts["text_index"]))
            faiss.write_index(image_index, str(artifacts["image_index"]))
        else:
            # A subsequent switch back to FAISS must not pick up stale indexes.
            artifacts["text_index"].unlink(missing_ok=True)
            artifacts["image_index"].unlink(missing_ok=True)
        artifacts["manifest"].write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        _text_index, _image_index = text_index, image_index
        logger.info("Saved index artifacts to %s", settings.active_index_dir)


def ensure_indexes_loaded(force_rebuild: bool = False, *, allow_build: bool | None = None) -> None:
    global _text_index, _image_index
    with _index_lock:
        if not force_rebuild and _text_index is not None and _image_index is not None:
            return
        if not force_rebuild and _manifest_is_current():
            artifacts = _artifact_paths()
            if settings.vector_engine == "faiss":
                faiss = get_faiss()
                text_index = faiss.read_index(str(artifacts["text_index"]))
                image_index = faiss.read_index(str(artifacts["image_index"]))
                sizes = text_index.ntotal, image_index.ntotal
            else:
                text_index = np.load(artifacts["text_embeddings"], allow_pickle=False)
                image_index = np.load(artifacts["image_embeddings"], allow_pickle=False)
                sizes = len(text_index), len(image_index)
            if sizes != (len(load_catalog()), len(load_catalog())):
                raise RuntimeError("Index size does not match catalog. Rebuild indexes.")
            _text_index, _image_index = text_index, image_index
            return
        if force_rebuild or (settings.auto_build_indexes if allow_build is None else allow_build):
            build_and_save_indexes(force=True)
            return
        raise RuntimeError(
            "Retrieval indexes are missing or stale. Run `python -m backend.build_indexes` first."
        )


def warmup_retrieval_resources() -> None:
    """Warm up retrieval resources in the background without blocking app startup."""
    global _warmup_started
    with _warmup_lock:
        if _warmup_started:
            return
        _warmup_started = True

    logger.info("Background warmup started")
    try:
        ensure_indexes_loaded(force_rebuild=settings.force_rebuild_indexes)
        if settings.warmup_clip_model:
            get_clip_components()
        logger.info("Background warmup completed")
    except Exception:
        logger.exception("Background warmup failed")


def _nearest(index, query_emb, top_k: int) -> list[dict]:
    query = np.asarray(query_emb, dtype="float32")
    catalog = load_catalog()
    if isinstance(index, np.ndarray):
        distances = np.sum((index - query) ** 2, axis=1)
        indices = np.argsort(distances, kind="stable")[:top_k]
    else:
        _, neighbors = index.search(query.reshape(1, -1), min(top_k, len(catalog)))
        indices = neighbors[0]
    return [catalog[i] for i in indices if 0 <= i < len(catalog)]


def find_similar_products_by_text(query_emb: list[float], top_k: int | None = None) -> list[dict]:
    """Find top-k products whose text embeddings are closest to the query."""
    ensure_indexes_loaded()
    return _nearest(_text_index, query_emb, top_k or settings.text_top_k)


def find_similar_products_by_image(query_emb: np.ndarray, top_k: int | None = None) -> list[dict]:
    """Find top-k products whose image embeddings are closest to the query."""
    ensure_indexes_loaded()
    return _nearest(_image_index, query_emb, top_k or settings.image_top_k)
