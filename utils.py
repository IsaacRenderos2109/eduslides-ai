"""Utility helpers for EduSlides AI."""

from __future__ import annotations

import json
import re
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List


PROJECT_ROOT = Path(__file__).resolve().parent
EXAMPLES_DIR = PROJECT_ROOT / "docs" / "examples"
EXPORTS_DIR = PROJECT_ROOT / "exports"

__all__ = [
    "EDUCATIONAL_GRADES",
    "GRADE_ALIASES",
    "normalize_grade",
    "slugify_filename",
    "read_example",
    "save_generation_history",
    "slides_to_teacher_guide",
    "build_download_name",
]


EDUCATIONAL_GRADES = [
    "Parvularia",
    "Primer grado",
    "Segundo grado",
    "Tercer grado",
    "Cuarto grado",
    "Quinto grado",
    "Sexto grado",
    "Séptimo grado",
    "Octavo grado",
    "Noveno grado",
    "Primer año de bachillerato",
    "Segundo año de bachillerato",
    "Tercer año de bachillerato",
    "Bachillerato general",
    "Bachillerato",
]


GRADE_ALIASES = {
    "parvularia": "Parvularia",
    "primer grado": "Primer grado",
    "primero": "Primer grado",
    "1 grado": "Primer grado",
    "1° grado": "Primer grado",
    "1er grado": "Primer grado",
    "segundo grado": "Segundo grado",
    "segundo": "Segundo grado",
    "2 grado": "Segundo grado",
    "2° grado": "Segundo grado",
    "tercer grado": "Tercer grado",
    "tercero": "Tercer grado",
    "3 grado": "Tercer grado",
    "3° grado": "Tercer grado",
    "cuarto grado": "Cuarto grado",
    "cuarto": "Cuarto grado",
    "4 grado": "Cuarto grado",
    "4° grado": "Cuarto grado",
    "quinto grado": "Quinto grado",
    "quinto": "Quinto grado",
    "5 grado": "Quinto grado",
    "5° grado": "Quinto grado",
    "sexto grado": "Sexto grado",
    "sexto": "Sexto grado",
    "6 grado": "Sexto grado",
    "6° grado": "Sexto grado",
    "septimo grado": "Séptimo grado",
    "septimo": "Séptimo grado",
    "7 grado": "Séptimo grado",
    "7° grado": "Séptimo grado",
    "octavo grado": "Octavo grado",
    "octavo": "Octavo grado",
    "8 grado": "Octavo grado",
    "8° grado": "Octavo grado",
    "noveno grado": "Noveno grado",
    "noveno": "Noveno grado",
    "9 grado": "Noveno grado",
    "9° grado": "Noveno grado",
    "primer ano de bachillerato": "Primer año de bachillerato",
    "primer año de bachillerato": "Primer año de bachillerato",
    "1 ano de bachillerato": "Primer año de bachillerato",
    "1 año de bachillerato": "Primer año de bachillerato",
    "1° ano de bachillerato": "Primer año de bachillerato",
    "1° año de bachillerato": "Primer año de bachillerato",
    "primero de bachillerato": "Primer año de bachillerato",
    "segundo ano de bachillerato": "Segundo año de bachillerato",
    "segundo año de bachillerato": "Segundo año de bachillerato",
    "2 ano de bachillerato": "Segundo año de bachillerato",
    "2 año de bachillerato": "Segundo año de bachillerato",
    "2° ano de bachillerato": "Segundo año de bachillerato",
    "2° año de bachillerato": "Segundo año de bachillerato",
    "tercer ano de bachillerato": "Tercer año de bachillerato",
    "tercer año de bachillerato": "Tercer año de bachillerato",
    "3 ano de bachillerato": "Tercer año de bachillerato",
    "3 año de bachillerato": "Tercer año de bachillerato",
    "3° ano de bachillerato": "Tercer año de bachillerato",
    "3° año de bachillerato": "Tercer año de bachillerato",
    "bachillerato general": "Bachillerato general",
    "bachillerato": "Bachillerato general",
}


def normalize_grade(grade: str) -> Dict[str, str]:
    """Return normalized metadata used by prompts, rules and themes."""
    label = GRADE_ALIASES.get(_plain(grade), grade if grade in EDUCATIONAL_GRADES else "Primer grado")
    profiles = {
        "Parvularia": ("primer_ciclo", "inicial", "4-6", "muy_baja", "infantil_ludico"),
        "Primer grado": ("primer_ciclo", "basica", "6-7", "baja", "infantil_ludico"),
        "Segundo grado": ("primer_ciclo", "basica", "7-8", "baja", "infantil_ludico"),
        "Tercer grado": ("primer_ciclo", "basica", "8-9", "baja_media", "infantil_ludico"),
        "Cuarto grado": ("segundo_ciclo", "clara", "9-10", "media", "escolar_equilibrado"),
        "Quinto grado": ("segundo_ciclo", "clara", "10-11", "media", "escolar_equilibrado"),
        "Sexto grado": ("segundo_ciclo", "clara", "11-12", "media", "escolar_equilibrado"),
        "Séptimo grado": ("tercer_ciclo", "media", "12-13", "media", "escolar_moderno"),
        "Octavo grado": ("tercer_ciclo", "media", "13-14", "media_alta", "escolar_moderno"),
        "Noveno grado": ("tercer_ciclo", "media", "14-15", "media_alta", "escolar_moderno"),
        "Primer año de bachillerato": ("bachillerato", "alta", "15-16", "alta", "formal_tecnologico"),
        "Segundo año de bachillerato": ("bachillerato", "alta", "16-17", "alta", "formal_tecnologico"),
        "Tercer año de bachillerato": ("bachillerato", "alta", "17-18", "alta", "formal_tecnologico"),
        "Bachillerato general": ("bachillerato", "alta", "15-18", "alta", "formal_tecnologico"),
        "Bachillerato": ("bachillerato", "alta", "15-18", "alta", "formal_tecnologico"),
    }
    level_group, complexity, age_range, text_density, recommendation = profiles.get(label, profiles["Primer grado"])
    return {
        "label": label,
        "level_group": level_group,
        "complexity": complexity,
        "age_range": age_range,
        "text_density": text_density,
        "visual_style_recommendation": recommendation,
    }


def slugify_filename(value: str, default: str = "presentacion_generada") -> str:
    value = _plain((value or "").strip())
    value = re.sub(r"[^a-z0-9]+", "_", value)
    value = re.sub(r"_+", "_", value).strip("_")
    return value or default


def read_example(name: str = "ejemplo_figuras_simples.md") -> str:
    path = EXAMPLES_DIR / name
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def save_generation_history(filename: str, html: str, data: Dict[str, Any]) -> Path:
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder = EXPORTS_DIR / f"{stamp}_{slugify_filename(filename)}"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / filename).write_text(html, encoding="utf-8")
    (folder / "estructura.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return folder


def slides_to_teacher_guide(slides: List[Dict[str, Any]], title: str) -> str:
    lines = [f"# Guia del docente: {title}", ""]
    for index, slide in enumerate(slides, start=1):
        lines.append(f"## Diapositiva {index}: {slide.get('title', 'Sin titulo')}")
        if slide.get("teacher_notes"):
            lines.append(str(slide["teacher_notes"]))
        else:
            lines.append("Explique la idea principal, haga una pregunta breve y confirme la comprension del grupo.")
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def build_download_name(custom_name: str, title: str) -> str:
    base = slugify_filename(custom_name or title or "presentacion_generada")
    if not base.endswith(".html"):
        base += ".html"
    return base


def _plain(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", str(value))
    return "".join(char for char in normalized if not unicodedata.combining(char)).lower()
