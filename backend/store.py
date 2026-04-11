from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
from typing import Any, Tuple

logger = logging.getLogger(__name__)


def _allow_json_fallback() -> bool:
    value = os.getenv("ALLOW_JSON_FALLBACK", "").strip().lower()
    return value in {"1", "true", "yes", "on"}


def _get_preferred_store() -> str:
    return os.getenv("KNOWLEDGE_STORE", "mongo").strip().lower()


def _load_json_store() -> Tuple[Any, str]:
    if __package__ is None or __package__ == "":
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from backend.knowledge_store import STORE as json_store
    else:
        from .knowledge_store import STORE as json_store
    return json_store, "json"


def _load_mongo_store() -> Tuple[Any, str]:
    if __package__ is None or __package__ == "":
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from backend.knowledge_store_mongo import MongoKnowledgeStore
    else:
        from .knowledge_store_mongo import MongoKnowledgeStore
    return MongoKnowledgeStore(), "mongodb"


def load_store() -> Tuple[Any, str]:
    """
    Load the configured knowledge store.

    Defaults to MongoDB because uploads are expected to persist in the
    `documents` and `chunks` collections. JSON fallback is opt-in only.
    """
    preferred_store = _get_preferred_store()

    if preferred_store == "json":
        logger.warning("Using JSON knowledge store because KNOWLEDGE_STORE=json")
        return _load_json_store()

    try:
        store, store_kind = _load_mongo_store()
        logger.info("Using MongoDB knowledge store")
        return store, store_kind
    except Exception as exc:
        if _allow_json_fallback():
            logger.warning(
                "MongoDB store unavailable (%s). Falling back to JSON because "
                "ALLOW_JSON_FALLBACK is enabled.",
                exc,
            )
            return _load_json_store()
        raise RuntimeError(
            "MongoDB knowledge store could not be initialized. "
            "Fix the MongoDB connection or set ALLOW_JSON_FALLBACK=true "
            "if you intentionally want local JSON storage."
        ) from exc


STORE, STORE_KIND = load_store()
