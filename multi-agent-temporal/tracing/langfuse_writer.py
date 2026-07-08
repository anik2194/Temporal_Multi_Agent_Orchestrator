from __future__ import annotations

from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class LangfuseWriter:
    """Placeholder for a Langfuse-compatible trace writer.

    In production, implement the HTTP client integration to send structured spans to Langfuse.
    This stub logs the spans at INFO level to make them visible in logs during development.
    """

    def write_span(self, span: Dict[str, Any]) -> None:
        logger.info("langfuse.span", span=span)
