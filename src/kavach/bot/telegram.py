"""Telegram bot — webhook mode behind FastAPI.

Handlers for text / photo / PDF forward the content into the same investigation
pipeline every interface uses, then reply with the rendered report (EN/HI via
/lang). The ``/telegram/webhook`` route verifies Telegram's secret-token header
and feeds updates to a lazily-initialized python-telegram-bot Application.

Run the API, then register the webhook (needs a public URL, e.g. a cloudflared
tunnel): see ``scripts`` note in the README. No polling, no Redis.
"""

from __future__ import annotations

import asyncio
import os
import tempfile
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from kavach.agent import initial_state
from kavach.config import get_settings
from kavach.service import run_and_persist

router = APIRouter()

_WELCOME = (
    "👋 I'm Kavach. Forward me a suspicious job/internship message — text, a "
    "screenshot, or an offer-letter PDF — and I'll investigate it for scam red "
    "flags and tell you what to do.\n\n"
    "I never say a message is 'safe' — only whether red flags were found. "
    "Use /lang en or /lang hi to switch language."
)

# Per-chat language preference (in-memory; resets on restart — fine for v1).
_LANG: dict[int, str] = {}
_app_lock = asyncio.Lock()
_application: Application | None = None


def build_reply(
    *,
    text: str | None = None,
    image_path: str | None = None,
    pdf_path: str | None = None,
    lang: str = "en",
) -> str:
    """Run an investigation on the forwarded content and return the rendered report."""
    state = initial_state(
        text=text,
        image_paths=[image_path] if image_path else None,
        pdf_paths=[pdf_path] if pdf_path else None,
        lang=lang,  # type: ignore[arg-type]
        channel="telegram",
    )
    final = run_and_persist(state)
    return final.get("report_text") or "(no report produced)"


def _lang_for(update: Update) -> str:
    chat = update.effective_chat
    return _LANG.get(chat.id, "en") if chat else "en"


async def _cmd_start(update: Update, _: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_message:
        await update.effective_message.reply_text(_WELCOME)


async def _cmd_lang(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg, chat = update.effective_message, update.effective_chat
    arg = (context.args[0].lower() if context.args else "") if context.args is not None else ""
    if msg is None or chat is None:
        return
    if arg in {"en", "hi"}:
        _LANG[chat.id] = arg
        await msg.reply_text(f"Language set to {arg}." if arg == "en" else "भाषा हिंदी कर दी गई है।")
    else:
        await msg.reply_text("Usage: /lang en  |  /lang hi")


async def _investigate_and_reply(update: Update, **kwargs: Any) -> None:
    msg = update.effective_message
    if msg is None:
        return
    await msg.reply_text("🔎 Investigating…")
    # run the (sync) investigation off the event loop
    reply = await asyncio.to_thread(build_reply, lang=_lang_for(update), **kwargs)
    await msg.reply_text(reply)


async def _on_text(update: Update, _: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_message and update.effective_message.text:
        await _investigate_and_reply(update, text=update.effective_message.text)


async def _on_photo(update: Update, _: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    if msg is None or not msg.photo:
        return
    photo = msg.photo[-1]  # largest size
    file = await photo.get_file()
    path = os.path.join(tempfile.gettempdir(), f"kavach_{photo.file_unique_id}.jpg")
    await file.download_to_drive(path)
    try:
        await _investigate_and_reply(update, image_path=path)
    finally:
        Path(path).unlink(missing_ok=True)  # don't retain forwarded media


async def _on_document(update: Update, _: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    if msg is None or msg.document is None:
        return
    doc = msg.document
    is_pdf = doc.mime_type == "application/pdf" or (doc.file_name or "").lower().endswith(".pdf")
    if not is_pdf:
        await msg.reply_text("Please send a PDF, a screenshot, or text.")
        return
    file = await doc.get_file()
    path = os.path.join(tempfile.gettempdir(), f"kavach_{doc.file_unique_id}.pdf")
    await file.download_to_drive(path)
    try:
        await _investigate_and_reply(update, pdf_path=path)
    finally:
        Path(path).unlink(missing_ok=True)


def build_application(token: str) -> Application:
    application = Application.builder().token(token).updater(None).build()
    application.add_handler(CommandHandler("start", _cmd_start))
    application.add_handler(CommandHandler("help", _cmd_start))
    application.add_handler(CommandHandler("lang", _cmd_lang))
    application.add_handler(MessageHandler(filters.PHOTO, _on_photo))
    application.add_handler(MessageHandler(filters.Document.ALL, _on_document))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, _on_text))
    return application


async def _get_application() -> Application:
    global _application
    async with _app_lock:
        if _application is None:
            token = get_settings().telegram_bot_token
            if not token:
                raise RuntimeError("telegram_bot_token not configured")
            app = build_application(token)
            await app.initialize()
            await app.start()
            _application = app
        return _application


@router.post("/telegram/webhook")
async def telegram_webhook(request: Request) -> dict[str, bool]:
    settings = get_settings()
    if not settings.telegram_bot_token:
        raise HTTPException(status_code=503, detail="telegram bot not configured")
    secret = settings.telegram_webhook_secret
    if secret and request.headers.get("x-telegram-bot-api-secret-token") != secret:
        raise HTTPException(status_code=403, detail="invalid secret token")

    application = await _get_application()
    update = Update.de_json(await request.json(), application.bot)
    if update is not None:
        await application.process_update(update)
    return {"ok": True}
