"""Generate self-contained HTML presentations."""

from __future__ import annotations

import json
from html import escape
from pathlib import Path
from typing import Any, Dict, List

try:
    from jinja2 import Environment, FileSystemLoader, select_autoescape
except ImportError:  # The app requirements install Jinja2; this keeps tests graceful.
    Environment = None
    FileSystemLoader = None
    select_autoescape = None

from theme_engine import build_theme_css, get_theme_config
from visual_library import get_badge


PROJECT_ROOT = Path(__file__).resolve().parent
TEMPLATE_DIR = PROJECT_ROOT / "templates"


TEXT_SIZE_CLASS = {
    "Pequeño": "text-small",
    "Pequeno": "text-small",
    "Normal": "text-normal",
    "Grande": "text-large",
    "Muy grande": "text-xlarge",
}

FORMAT_CLASS = {
    "Pantalla 16:9": "format-16-9",
    "Pantalla completa": "format-full",
    "Impresión": "format-print",
    "Impresion": "format-print",
}


def generate_presentation_html(
    slides: List[Dict[str, Any]],
    config: Dict[str, Any] | None = None,
    grade: str = "Primer grado",
    subject: str = "Informática",
    visual_style: str = "Infantil colorido",
    visual_quality: str = "Bonita",
    decorative_visuals: str = "Sin ilustraciones decorativas",
    text_size: str = "Grande",
    presentation_format: str = "Pantalla 16:9",
    title: str | None = None,
    subtitle: str | None = None,
    **kwargs: Any,
) -> str:
    """Return a complete, downloadable HTML presentation."""
    config = normalize_config(
        config=config,
        grade=grade,
        subject=subject,
        visual_style=visual_style,
        visual_quality=visual_quality,
        decorative_visuals=decorative_visuals,
        text_size=text_size,
        presentation_format=presentation_format,
        title=title,
        subtitle=subtitle,
        extra=kwargs,
    )
    theme = get_theme_config(
        visual_style=str(config.get("visual_style", "Infantil colorido")),
        visual_quality=str(config.get("visual_quality", "Bonita")),
        grade=str(config.get("grade", "")),
        subject=str(config.get("subject", "")),
        text_size=str(config.get("text_size", "Normal")),
        presentation_format=str(config.get("presentation_format", "Pantalla 16:9")),
    )
    prepared_slides = prepare_slides(slides, config, theme)
    title = config.get("title") or _first_title(prepared_slides)
    template_context = {
        "title": title,
        "slides": prepared_slides,
        "theme": theme,
        "theme_css": build_theme_css(theme),
        "text_size_class": TEXT_SIZE_CLASS.get(config.get("text_size", "Normal"), "text-normal"),
        "format_class": FORMAT_CLASS.get(config.get("presentation_format", "Pantalla 16:9"), "format-16-9"),
        "theme_class": f"theme-{theme['theme_class']} quality-{theme['quality_class']} {theme['grade_class']} subject-{theme['subject_class']} visuals-none",
        "config_json": json.dumps(config, ensure_ascii=False),
    }

    if Environment and (TEMPLATE_DIR / "base_presentation.html").exists():
        env = Environment(
            loader=FileSystemLoader(str(TEMPLATE_DIR)),
            autoescape=select_autoescape(enabled_extensions=("html", "xml")),
        )
        template = env.get_template("base_presentation.html")
        return template.render(**template_context)
    return _fallback_html(template_context)


def prepare_slides(slides: List[Dict[str, Any]], config: Dict[str, Any], theme: Dict[str, Any]) -> List[Dict[str, Any]]:
    prepared = []
    grade = str(config.get("grade", ""))
    subject = str(config.get("subject", ""))
    max_ideas = int(theme.get("max_ideas", 5))
    for index, slide in enumerate(slides, start=1):
        slide_type = str(slide.get("type", "content"))
        bullets = [str(item) for item in (slide.get("bullets", []) or [])]
        visible_bullets = bullets[:max_ideas]
        extra_count = max(0, len(bullets) - len(visible_bullets))
        layout = _layout_for_slide(slide, subject)
        visual_density = "none"
        visual_html = ""
        prepared.append(
            {
                "index": index,
                "type": slide_type,
                "layout": layout,
                "title": str(slide.get("title", "Diapositiva")),
                "subtitle": str(slide.get("subtitle", "")),
                "content_html": _paragraphs(str(slide.get("content", ""))),
                "meta_line": " · ".join(part for part in [grade, subject] if part),
                "bullets": visible_bullets,
                "extra_count": extra_count,
                "visual_html": visual_html,
                "visual_density": visual_density,
                "has_visual": False,
                "badge": get_badge(slide_type),
                "teacher_notes": str(slide.get("teacher_notes", "")),
            }
        )
    return prepared


def normalize_config(
    config: Dict[str, Any] | None = None,
    grade: str = "Primer grado",
    subject: str = "Informática",
    visual_style: str = "Infantil colorido",
    visual_quality: str = "Bonita",
    decorative_visuals: str = "Sin ilustraciones decorativas",
    text_size: str = "Grande",
    presentation_format: str = "Pantalla 16:9",
    title: str | None = None,
    subtitle: str | None = None,
    extra: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Normalize old and new option names into one generator contract."""
    source = {**(config or {}), **(extra or {})}
    normalized = {
        **source,
        "grade": source.get("grade") or grade,
        "subject": source.get("subject") or source.get("topic") or subject,
        "visual_style": source.get("visual_style") or source.get("style") or visual_style,
        "visual_quality": source.get("visual_quality") or source.get("quality") or visual_quality,
        "decorative_visuals": "Sin ilustraciones decorativas",
        "text_size": source.get("text_size") or source.get("font_size") or text_size,
        "presentation_format": source.get("presentation_format") or source.get("format") or presentation_format,
        "title": title or source.get("title"),
        "subtitle": subtitle or source.get("subtitle"),
    }
    normalized["style"] = normalized["visual_style"]
    normalized["format"] = normalized["presentation_format"]
    return normalized


def _paragraphs(text: str) -> str:
    if not text.strip():
        return ""
    paragraphs = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(f"<p>{escape(paragraph)}</p>" for paragraph in paragraphs)


def _first_title(slides: List[Dict[str, Any]]) -> str:
    if not slides:
        return "Presentacion educativa"
    return str(slides[0].get("title") or "Presentacion educativa")


def _layout_for_slide(slide: Dict[str, Any], subject: str) -> str:
    slide_type = str(slide.get("type", "content"))
    haystack = " ".join(
        [
            str(slide.get("title", "")),
            str(slide.get("content", "")),
            " ".join(slide.get("bullets", []) or []),
        ]
    ).lower()
    if slide_type == "cover":
        return "layout-cover"
    if slide_type == "activity" and any(word in haystack for word in ("computadora", "paint", "monitor", "mouse", "teclado", "informática", "informatica")):
        return "layout-activity-computer"
    if slide_type == "activity":
        return "layout-activity-notebook"
    if slide_type == "list":
        return "layout-list-cards"
    if slide_type == "question":
        return "layout-question"
    if slide_type == "closing":
        return "layout-closing"
    if slide_type == "steps":
        return "layout-steps"
    return "layout-concept"

def _fallback_html(context: Dict[str, Any]) -> str:
    slides_html = "\n".join(
        f"<section class='slide {escape(slide['type'])}'><h1>{escape(slide['title'])}</h1>{slide['content_html']}</section>"
        for slide in context["slides"]
    )
    return f"<!doctype html><html lang='es'><head><meta charset='utf-8'><title>{escape(context['title'])}</title></head><body>{slides_html}</body></html>"
