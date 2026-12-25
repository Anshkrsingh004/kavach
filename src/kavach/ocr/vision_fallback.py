"""Gemini-vision OCR fallback for images Tesseract can't read.

Opt-in (``use_vision_fallback``) because it's a slow LLM call. The transcribed
text is untrusted DATA — it flows into the same pipeline as any message text.
"""

from __future__ import annotations

import base64
import mimetypes
from pathlib import Path
from typing import Any


def _message_text(resp: Any) -> str:
    content = getattr(resp, "content", resp)
    if isinstance(content, str):
        return content
    if isinstance(content, list):  # Gemini 3.x returns a list of parts
        return " ".join(p.get("text", "") for p in content if isinstance(p, dict)).strip()
    return str(content)


def vision_ocr(path: str) -> str:
    """Transcribe all text in an image using a multimodal chat model."""
    from langchain_core.messages import HumanMessage

    from kavach.llm import get_chat_model

    data = base64.b64encode(Path(path).read_bytes()).decode()
    mime = mimetypes.guess_type(path)[0] or "image/png"
    message = HumanMessage(
        content=[
            {
                "type": "text",
                "text": "Transcribe ALL text in this image verbatim. Output only the "
                "transcribed text, nothing else.",
            },
            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{data}"}},
        ]
    )
    return _message_text(get_chat_model().invoke([message]))
