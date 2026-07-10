"""Small non-decorative labels used by generated presentations."""

from __future__ import annotations

from html import escape


def get_visual_for_slide(
    slide: dict,
    grade: str = "",
    subject: str = "",
    visual_style: str = "",
    visual_quality: str = "Bonita",
    visual_density: str = "none",
    add_icons: bool = True,
) -> str:
    """Decorative slide illustrations are globally disabled."""
    return ""


def get_badge(slide_type: str) -> str:
    badges = {
        "cover": "Clase",
        "content": "Concepto",
        "list": "Ideas",
        "activity": "Actividad",
        "question": "Pregunta",
        "closing": "Cierre",
        "steps": "Pasos",
    }
    return escape(badges.get(slide_type, "Clase"))
