"""Theme engine for EduSlides AI presentations."""

from __future__ import annotations

import re
import unicodedata
from typing import Any, Dict

from utils import normalize_grade


def get_theme_config(
    visual_style: str,
    visual_quality: str,
    grade: str,
    subject: str,
    text_size: str,
    presentation_format: str,
) -> Dict[str, Any]:
    """Return a concrete visual configuration used by the HTML template."""
    style = _canonical_style(visual_style)
    quality = visual_quality or "Bonita"
    grade_profile = normalize_grade(grade)
    grade_group = grade_profile["level_group"]
    text_scale = _text_scale(text_size, grade_group)
    density = _density(quality, grade_group)

    base = _base_theme(style)
    quality_config = _quality_config(quality)

    theme = {
        **base,
        **quality_config,
        "style_name": style,
        "quality_name": quality,
        "grade_group": grade_group,
        "grade_profile": grade_profile,
        "subject": subject,
        "format": presentation_format,
        "layout_density": density,
        "title_size": f"{round(base['title_base'] * text_scale)}px",
        "cover_title_size": f"{round(base['cover_title_base'] * text_scale)}px",
        "body_size": f"{round(base['body_base'] * text_scale)}px",
        "subtitle_size": f"{round(base['subtitle_base'] * text_scale)}px",
        "max_ideas": _max_ideas(grade_group),
        "theme_class": _class_name(style),
        "quality_class": _class_name(quality),
        "grade_class": f"grade-{_class_name(grade_group)}",
        "subject_class": _class_name(subject),
    }

    if "inform" in _plain(subject):
        theme["decorations"] += " tech"
        theme["secondary_color"] = base.get("tech_secondary", theme["secondary_color"])

    return theme


def build_theme_css(theme: Dict[str, Any]) -> str:
    """Build embedded CSS variables and theme-specific decorations."""
    return f"""
    :root {{
      --deck-bg: {theme['background']};
      --slide-bg: {theme['slide_background']};
      --surface: {theme['surface']};
      --surface-2: {theme['surface_2']};
      --ink: {theme['ink']};
      --muted: {theme['muted']};
      --primary: {theme['primary_color']};
      --secondary: {theme['secondary_color']};
      --accent: {theme['accent_color']};
      --accent-2: {theme['accent_2']};
      --card-radius: {theme['border_radius']};
      --slide-radius: {theme['slide_radius']};
      --shadow: {theme['shadow']};
      --button-shadow: {theme['button_shadow']};
      --title-size: {theme['title_size']};
      --cover-title-size: {theme['cover_title_size']};
      --subtitle-size: {theme['subtitle_size']};
      --body-size: {theme['body_size']};
      --decor-opacity: {theme['decor_opacity']};
      --font-family: {theme['font_family']};
    }}
    body {{
      background: var(--deck-bg);
      font-family: var(--font-family);
    }}
    .slide {{
      background: var(--slide-bg);
      border-radius: var(--slide-radius);
      box-shadow: var(--shadow);
    }}
    .theme-infantil-colorido .slide::before,
    .theme-tecnologia-educativa .slide::before,
    .theme-pizarra-creativa .slide::before {{
      opacity: var(--decor-opacity);
    }}
    .theme-infantil-colorido .slide::before {{
      background:
        radial-gradient(circle at 10% 18%, var(--accent) 0 22px, transparent 23px),
        radial-gradient(circle at 90% 18%, var(--secondary) 0 18px, transparent 19px),
        radial-gradient(circle at 86% 82%, var(--accent-2) 0 26px, transparent 27px);
    }}
    .theme-tecnologia-educativa .slide::before {{
      background:
        linear-gradient(90deg, transparent 0 28px, rgba(0,180,216,.16) 29px 31px, transparent 32px),
        linear-gradient(0deg, transparent 0 28px, rgba(124,58,237,.12) 29px 31px, transparent 32px);
      background-size: 86px 86px;
    }}
    .theme-pizarra-creativa .slide::before {{
      background:
        linear-gradient(90deg, rgba(255,255,255,.07) 1px, transparent 1px),
        linear-gradient(0deg, rgba(255,255,255,.06) 1px, transparent 1px);
      background-size: 34px 34px;
    }}
    .quality-basica .premium-only,
    .quality-basica .decor-chip {{
      display: none;
    }}
    .quality-basica .slide {{
      box-shadow: 0 8px 22px rgba(15, 23, 42, .10);
    }}
    .quality-premium-educativa .slide.active {{
      animation: slideIn .35s ease both;
    }}
    .grade-primer-ciclo .slide-main {{
      gap: 16px;
    }}
    .grade-primer-ciclo .bullet,
    .grade-primer-ciclo .content-box {{
      font-weight: 800;
    }}
    .grade-tercer-ciclo .slide,
    .grade-bachillerato .slide {{
      border-radius: calc(var(--slide-radius) * .82);
    }}
    .grade-tercer-ciclo .content-box,
    .grade-bachillerato .content-box {{
      background: rgba(255,255,255,.82);
    }}
    .grade-bachillerato .slide-main {{
      grid-template-columns: minmax(0, 1fr);
    }}
    """


def _base_theme(style: str) -> Dict[str, Any]:
    themes = {
        "Infantil colorido": {
            "font_family": "Arial, Helvetica, sans-serif",
            "background": "linear-gradient(135deg, #fff4b8 0%, #ffd6e8 42%, #d8f8ff 100%)",
            "slide_background": "linear-gradient(145deg, #ffffff 0%, #fff9df 52%, #e7fbff 100%)",
            "surface": "#ffffff",
            "surface_2": "#fff3bf",
            "ink": "#243047",
            "muted": "#5b6476",
            "primary_color": "#ff4d6d",
            "secondary_color": "#168aad",
            "tech_secondary": "#1d4ed8",
            "accent_color": "#ffd23f",
            "accent_2": "#7bdff2",
            "title_base": 44,
            "cover_title_base": 62,
            "subtitle_base": 23,
            "body_base": 23,
        },
        "Tecnología educativa": {
            "font_family": "Arial, Helvetica, sans-serif",
            "background": "linear-gradient(135deg, #e0f7ff 0%, #eef2ff 48%, #faf5ff 100%)",
            "slide_background": "linear-gradient(145deg, #ffffff 0%, #eef9ff 55%, #f4efff 100%)",
            "surface": "#ffffff",
            "surface_2": "#dff6ff",
            "ink": "#102a43",
            "muted": "#486581",
            "primary_color": "#2563eb",
            "secondary_color": "#06b6d4",
            "tech_secondary": "#7c3aed",
            "accent_color": "#a7f3d0",
            "accent_2": "#c4b5fd",
            "title_base": 42,
            "cover_title_base": 58,
            "subtitle_base": 22,
            "body_base": 22,
        },
        "Formal escolar": {
            "font_family": "Arial, Helvetica, sans-serif",
            "background": "linear-gradient(135deg, #eef2f7 0%, #ffffff 100%)",
            "slide_background": "linear-gradient(145deg, #ffffff 0%, #f8fafc 100%)",
            "surface": "#ffffff",
            "surface_2": "#e8eef8",
            "ink": "#1f2937",
            "muted": "#5b6472",
            "primary_color": "#1d4ed8",
            "secondary_color": "#0f766e",
            "tech_secondary": "#2563eb",
            "accent_color": "#f59e0b",
            "accent_2": "#93c5fd",
            "title_base": 39,
            "cover_title_base": 50,
            "subtitle_base": 20,
            "body_base": 20,
        },
        "Pizarra creativa": {
            "font_family": "Trebuchet MS, Arial, Helvetica, sans-serif",
            "background": "linear-gradient(135deg, #17352d 0%, #254f44 100%)",
            "slide_background": "linear-gradient(145deg, #23483e 0%, #17352d 100%)",
            "surface": "#fff8dc",
            "surface_2": "#315f52",
            "ink": "#f8ffe8",
            "muted": "#d9f99d",
            "primary_color": "#fde047",
            "secondary_color": "#86efac",
            "tech_secondary": "#93c5fd",
            "accent_color": "#fca5a5",
            "accent_2": "#fef08a",
            "title_base": 42,
            "cover_title_base": 56,
            "subtitle_base": 22,
            "body_base": 22,
        },
        "Minimalista moderno": {
            "font_family": "Arial, Helvetica, sans-serif",
            "background": "linear-gradient(135deg, #f6f7f9 0%, #edf2f4 100%)",
            "slide_background": "#ffffff",
            "surface": "#ffffff",
            "surface_2": "#f1f5f9",
            "ink": "#20242c",
            "muted": "#64748b",
            "primary_color": "#111827",
            "secondary_color": "#64748b",
            "tech_secondary": "#2563eb",
            "accent_color": "#14b8a6",
            "accent_2": "#cbd5e1",
            "title_base": 38,
            "cover_title_base": 50,
            "subtitle_base": 20,
            "body_base": 20,
        },
    }
    return themes.get(style, themes["Infantil colorido"])


def _quality_config(quality: str) -> Dict[str, Any]:
    quality_plain = _plain(quality)
    if quality_plain == "basica":
        return {
            "border_radius": "12px",
            "slide_radius": "14px",
            "shadow": "0 8px 22px rgba(15, 23, 42, .10)",
            "button_shadow": "0 6px 16px rgba(15, 23, 42, .12)",
            "decorations": "minimal",
            "decor_opacity": ".18",
        }
    if quality_plain == "bonita":
        return {
            "border_radius": "18px",
            "slide_radius": "24px",
            "shadow": "0 18px 48px rgba(15, 23, 42, .16)",
            "button_shadow": "0 10px 28px rgba(15, 23, 42, .16)",
            "decorations": "cards",
            "decor_opacity": ".36",
        }
    return {
        "border_radius": "24px",
        "slide_radius": "32px",
        "shadow": "0 26px 70px rgba(15, 23, 42, .22)",
        "button_shadow": "0 14px 34px rgba(15, 23, 42, .20)",
        "decorations": "premium",
        "decor_opacity": ".55",
    }


def _canonical_style(style: str) -> str:
    aliases = {
        "Tecnología": "Tecnología educativa",
        "Tecnologia educativa": "Tecnología educativa",
        "Formal educativo": "Formal escolar",
        "Pizarra": "Pizarra creativa",
        "Minimalista": "Minimalista moderno",
        "Creativo": "Infantil colorido",
    }
    return aliases.get(style, style or "Infantil colorido")


def _text_scale(text_size: str, grade_group: str) -> float:
    scale = {
        "Pequeño": .9,
        "Pequeno": .9,
        "Normal": 1,
        "Grande": 1.12,
        "Muy grande": 1.24,
    }.get(text_size, 1)
    if grade_group == "primer_ciclo":
        scale += .12
    elif grade_group == "segundo_ciclo":
        scale += .04
    elif grade_group == "tercer_ciclo":
        scale -= .02
    elif grade_group == "bachillerato":
        scale -= .04
    return scale


def _density(quality: str, grade_group: str) -> str:
    if grade_group == "primer_ciclo":
        return "airy"
    if quality in {"Básica", "Basica"}:
        return "simple"
    if grade_group == "tercer_ciclo":
        return "clean"
    if grade_group == "bachillerato":
        return "structured"
    return "balanced"


def _max_ideas(grade_group: str) -> int:
    return {
        "primer_ciclo": 4,
        "segundo_ciclo": 5,
        "tercer_ciclo": 6,
        "bachillerato": 6,
    }.get(grade_group, 5)


def _class_name(value: str) -> str:
    plain = _plain(value)
    plain = re.sub(r"[^a-z0-9]+", "-", plain).strip("-")
    return plain or "default"


def _plain(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", str(value))
    return "".join(char for char in normalized if not unicodedata.combining(char)).lower()
