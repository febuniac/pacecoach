"""
WhatsApp Cloud API integration for PaceCoach.

Handles sending and receiving messages via Meta's WhatsApp Cloud API.
"""

import logging
from typing import Optional

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

WHATSAPP_API_URL = "https://graph.facebook.com/v21.0"


async def send_message(to: str, text: str) -> bool:
    """
    Send a text message via WhatsApp Cloud API.

    Args:
        to: Phone number in international format (e.g., "5511999999999")
        text: Message text to send

    Returns:
        True if message was sent successfully
    """
    if not settings.WHATSAPP_ACCESS_TOKEN or not settings.WHATSAPP_PHONE_NUMBER_ID:
        logger.warning("WhatsApp not configured. Message not sent.")
        logger.info(f"[WhatsApp Mock] To: {to} | Message: {text[:100]}...")
        return False

    url = f"{WHATSAPP_API_URL}/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }

    # WhatsApp has a 4096 char limit per message
    # Split long messages if needed
    chunks = _split_message(text, max_length=4000)

    for chunk in chunks:
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": chunk},
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, headers=headers, timeout=30)
                logger.info(f"WhatsApp API response: {response.status_code} - {response.text}")
                if response.status_code != 200:
                    logger.error(f"WhatsApp API error: {response.status_code} - {response.text}")
                    return False
        except Exception as e:
            logger.error(f"WhatsApp send error: {e}")
            return False

    return True


async def send_interactive_buttons(to: str, body: str, buttons: list) -> bool:
    """
    Send an interactive message with buttons.

    Args:
        to: Phone number
        body: Message body text
        buttons: List of {"id": str, "title": str} (max 3)
    """
    if not settings.WHATSAPP_ACCESS_TOKEN or not settings.WHATSAPP_PHONE_NUMBER_ID:
        logger.warning("WhatsApp not configured.")
        return False

    url = f"{WHATSAPP_API_URL}/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }

    button_objects = [
        {"type": "reply", "reply": {"id": b["id"], "title": b["title"][:20]}}
        for b in buttons[:3]
    ]

    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {"text": body},
            "action": {"buttons": button_objects},
        },
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers, timeout=30)
            if response.status_code != 200:
                logger.error(f"WhatsApp API error: {response.status_code} - {response.text}")
                return False
    except Exception as e:
        logger.error(f"WhatsApp send error: {e}")
        return False

    return True


def parse_incoming_message(body: dict) -> Optional[dict]:
    """
    Parse an incoming WhatsApp webhook payload.

    Returns dict with:
    - phone: str - sender's phone number
    - message: str - message text
    - message_id: str - WhatsApp message ID
    - type: str - message type (text, interactive, etc.)
    """
    try:
        entry = body.get("entry", [{}])[0]
        changes = entry.get("changes", [{}])[0]
        value = changes.get("value", {})
        messages = value.get("messages", [])

        if not messages:
            return None

        msg = messages[0]
        phone = msg.get("from", "")
        msg_type = msg.get("type", "text")
        message_id = msg.get("id", "")

        text = ""
        media_id = None
        file_name = None
        mime_type = None

        if msg_type == "text":
            text = msg.get("text", {}).get("body", "")
        elif msg_type == "interactive":
            interactive = msg.get("interactive", {})
            if interactive.get("type") == "button_reply":
                text = interactive.get("button_reply", {}).get("title", "")
            elif interactive.get("type") == "list_reply":
                text = interactive.get("list_reply", {}).get("title", "")
        elif msg_type == "button":
            text = msg.get("button", {}).get("text", "")
        elif msg_type == "document":
            doc = msg.get("document", {})
            media_id = doc.get("id")
            file_name = doc.get("filename", "document")
            mime_type = doc.get("mime_type", "")
            text = msg.get("text", {}).get("body", "") or f"[Documento: {file_name}]"
        elif msg_type == "image":
            image = msg.get("image", {})
            media_id = image.get("id")
            mime_type = image.get("mime_type", "")
            text = msg.get("image", {}).get("caption", "") or "[Imagem enviada]"

        if not phone:
            return None

        # For document/image types, we need media_id even without text
        if not text and not media_id:
            return None

        return {
            "phone": phone,
            "message": text,
            "message_id": message_id,
            "type": msg_type,
            "media_id": media_id,
            "file_name": file_name,
            "mime_type": mime_type,
        }
    except (IndexError, KeyError) as e:
        logger.error(f"Error parsing WhatsApp message: {e}")
        return None


def _split_message(text: str, max_length: int = 4000) -> list:
    """Split a long message into chunks respecting WhatsApp limits."""
    if len(text) <= max_length:
        return [text]

    chunks = []
    lines = text.split("\n")
    current_chunk = ""

    for line in lines:
        if len(current_chunk) + len(line) + 1 > max_length:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = line + "\n"
        else:
            current_chunk += line + "\n"

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks
