"""
Nutrition service for PaceCoach.

Handles:
- PDF parsing and text extraction
- Meal structure extraction
- Nutrition reminder scheduling
"""

import io
import logging
from typing import Optional

import fitz  # PyMuPDF
import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


async def download_whatsapp_media(media_id: str) -> Optional[bytes]:
    """
    Download media from WhatsApp Cloud API.

    1. Get the media URL using the media ID
    2. Download the actual file bytes

    Args:
        media_id: WhatsApp media ID from the incoming message

    Returns:
        File bytes or None if download fails
    """
    headers = {
        "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
    }

    try:
        # Step 1: Get media URL
        async with httpx.AsyncClient() as client:
            url_response = await client.get(
                f"https://graph.facebook.com/v21.0/{media_id}",
                headers=headers,
                timeout=30,
            )
            if url_response.status_code != 200:
                logger.error(f"Failed to get media URL: {url_response.status_code} - {url_response.text}")
                return None

            media_url = url_response.json().get("url")
            if not media_url:
                logger.error("No URL in media response")
                return None

            # Step 2: Download the file
            file_response = await client.get(
                media_url,
                headers=headers,
                timeout=60,
            )
            if file_response.status_code != 200:
                logger.error(f"Failed to download media: {file_response.status_code}")
                return None

            return file_response.content

    except Exception as e:
        logger.error(f"Error downloading media: {e}")
        return None


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """
    Extract text from a PDF file.

    Args:
        pdf_bytes: Raw PDF file bytes

    Returns:
        Extracted text content
    """
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        text_parts = []
        for page in doc:
            text_parts.append(page.get_text())
        doc.close()
        return "\n".join(text_parts)
    except Exception as e:
        logger.error(f"Error extracting text from PDF: {e}")
        return ""


def parse_meals_from_text(plan_text: str) -> list:
    """
    Parse meal structure from nutrition plan text.

    Extracts meals with their names, descriptions, and suggested times.

    Returns:
        List of meal dicts with name, description, and suggested_time
    """
    meals = []

    # Common meal markers in Brazilian Portuguese nutrition plans
    meal_markers = [
        {"name": "Shot Matinal", "keywords": ["shot matinal"], "suggested_time": "06:30"},
        {"name": "Pre-treino", "keywords": ["pré-treino", "pre-treino"], "suggested_time": "07:00"},
        {"name": "Cafe da Manha", "keywords": ["café da manhã", "cafe da manha"], "suggested_time": "08:00"},
        {"name": "Lanche da Manha", "keywords": ["lanche da manhã", "lanche da manha"], "suggested_time": "10:30"},
        {"name": "Almoco", "keywords": ["almoço", "almoco"], "suggested_time": "12:30"},
        {"name": "Lanche da Tarde 1", "keywords": ["lanche da tarde 1"], "suggested_time": "15:30"},
        {"name": "Lanche da Tarde 2", "keywords": ["lanche da tarde 2"], "suggested_time": "17:00"},
        {"name": "Lanche da Tarde", "keywords": ["lanche da tarde"], "suggested_time": "15:30"},
        {"name": "Jantar", "keywords": ["jantar"], "suggested_time": "20:00"},
        {"name": "Shot Noturno", "keywords": ["shot noturno"], "suggested_time": "22:00"},
    ]

    text_lower = plan_text.lower()
    lines = plan_text.split("\n")

    for marker in meal_markers:
        for keyword in marker["keywords"]:
            pos = text_lower.find(keyword)
            if pos != -1:
                # Extract content until next section separator or next meal
                section_start = pos
                # Find the line where this meal starts
                char_count = 0
                start_line_idx = 0
                for i, line in enumerate(lines):
                    char_count += len(line) + 1  # +1 for newline
                    if char_count > section_start:
                        start_line_idx = i
                        break

                # Collect lines until next separator or end
                section_lines = []
                for i in range(start_line_idx, min(start_line_idx + 25, len(lines))):
                    line = lines[i].strip()
                    if not line:
                        continue
                    # Stop at separator lines
                    if line.startswith("____") and len(section_lines) > 1:
                        break
                    section_lines.append(line)

                description = "\n".join(section_lines)

                meals.append({
                    "name": marker["name"],
                    "description": description,
                    "suggested_time": marker["suggested_time"],
                })
                break  # Only match first keyword for this marker

    return meals


def get_default_reminder_times() -> dict:
    """
    Get default reminder times for nutrition reminders.

    Returns dict mapping meal names to reminder times (BRT, UTC-3).
    """
    return {
        "shot_matinal": "06:30",
        "pre_treino": "07:00",
        "cafe_da_manha": "08:00",
        "lanche_da_manha": "10:30",
        "almoco": "12:30",
        "lanche_da_tarde_1": "15:30",
        "lanche_da_tarde_2": "17:00",
        "jantar": "20:00",
        "shot_noturno": "22:00",
        "hidratacao": "14:00",
    }


def format_meal_reminder(meal: dict, user_name: str = "") -> str:
    """
    Format a nutrition reminder message for WhatsApp.

    Args:
        meal: Dict with meal name and description
        user_name: User's name for personalization

    Returns:
        Formatted reminder message
    """
    greeting = f"{user_name}, " if user_name else ""

    # Keep description concise for WhatsApp
    description = meal.get("description", "")
    # Truncate very long descriptions
    if len(description) > 500:
        description = description[:500] + "..."

    return (
        f"🍽 *Lembrete: {meal['name']}*\n\n"
        f"{greeting}hora de comer! Veja suas opcoes:\n\n"
        f"{description}\n\n"
        f"💧 Lembre de beber agua!"
    )


def build_nutrition_context(plan_text: str, meals: list) -> str:
    """
    Build nutrition context string for Claude's system prompt.

    Args:
        plan_text: Full nutrition plan text
        meals: Parsed meal structure

    Returns:
        Context string to include in AI prompt
    """
    context = "=== PLANO ALIMENTAR DO USUARIO ===\n"
    context += plan_text
    context += "\n=== FIM PLANO ALIMENTAR ===\n"

    if meals:
        context += "\n=== REFEICOES ESTRUTURADAS ===\n"
        for meal in meals:
            context += f"- {meal['name']} ({meal['suggested_time']}): {meal['description'][:200]}\n"
        context += "=== FIM REFEICOES ===\n"

    return context
