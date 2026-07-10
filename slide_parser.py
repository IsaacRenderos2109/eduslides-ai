"""Markdown/text parser for EduSlides AI."""

from __future__ import annotations

import re
from typing import Dict, List


Slide = Dict[str, object]


QUESTION_WORDS = (
    "que",
    "cual",
    "cuales",
    "como",
    "por que",
    "para que",
    "donde",
    "cuando",
)

ACTIVITY_WORDS = (
    "actividad",
    "practica",
    "práctica",
    "ejercicio",
    "dibuja",
    "completa",
    "colorea",
    "escribe",
    "resuelve",
    "cuaderno",
    "computadora",
)

CLOSING_WORDS = ("cierre", "resumen", "recordemos", "conclusion", "conclusión", "final")


def normalize_text(text: str) -> str:
    """Normalize line endings and extra blank lines without changing content."""
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def parse_markdown_to_sections(text: str) -> List[Slide]:
    """Convert Markdown-like educational content into structured slides."""
    clean = normalize_text(text)
    if not clean:
        return []

    metadata = extract_metadata(clean)
    chunks = [chunk.strip() for chunk in re.split(r"(?m)^\s*---+\s*$", clean) if chunk.strip()]
    slides: List[Slide] = []

    if metadata.get("main_title") or metadata.get("unit") or metadata.get("topic"):
        slides.append(
            {
                "type": "cover",
                "title": metadata.get("topic") or metadata.get("unit") or metadata.get("main_title") or "Clase",
                "subtitle": metadata.get("unit") or metadata.get("main_title") or "",
                "content": metadata.get("grade") or "",
                "bullets": [],
                "visual_hint": metadata.get("topic") or metadata.get("unit") or metadata.get("main_title") or "",
                "teacher_notes": "",
            }
        )

    for index, chunk in enumerate(chunks):
        slide = parse_chunk(chunk, metadata=metadata, index=index)
        if not slide:
            continue
        if slide["type"] == "cover" and any(existing["type"] == "cover" for existing in slides):
            continue
        slides.append(slide)

    return ensure_useful_sequence(slides, metadata)


def extract_metadata(text: str) -> Dict[str, str]:
    """Extract grade, unit and topic from the whole pasted lesson."""
    metadata = {"grade": "", "main_title": "", "unit": "", "topic": ""}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line.startswith("#"):
            continue
        level = len(line) - len(line.lstrip("#"))
        value = line[level:].strip()
        lower = _plain(value)

        if level == 1 and not metadata["main_title"]:
            metadata["main_title"] = value
        if "grado" in lower or "parvularia" in lower or "bachillerato" in lower:
            metadata["grade"] = value
        if "unidad" in lower:
            metadata["unit"] = value
        if "tema" in lower and not metadata["topic"]:
            metadata["topic"] = re.sub(r"^tema\s*:\s*", "", value, flags=re.I).strip()
        elif level >= 2 and not metadata["topic"] and "unidad" not in lower:
            metadata["topic"] = value
    return metadata


def parse_chunk(chunk: str, metadata: Dict[str, str] | None = None, index: int = 0) -> Slide | None:
    """Parse one chunk between slide separators."""
    metadata = metadata or {}
    lines = [line.rstrip() for line in chunk.splitlines()]
    headings: List[tuple[int, str]] = []
    bullets: List[str] = []
    body_lines: List[str] = []

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        heading = re.match(r"^(#{1,6})\s+(.+?)\s*$", stripped)
        if heading:
            headings.append((len(heading.group(1)), heading.group(2).strip()))
            continue

        bullet = re.match(r"^\s*(?:[-*+]|\d+[.)])\s+(.+?)\s*$", line)
        if bullet:
            bullets.append(bullet.group(1).strip())
            continue

        body_lines.append(stripped)

    if _is_metadata_only(headings, body_lines, bullets):
        return {
            "type": "cover",
            "title": metadata.get("topic") or _best_heading(headings) or "Clase",
            "subtitle": metadata.get("unit") or "",
            "content": metadata.get("grade") or "",
            "bullets": [],
            "visual_hint": metadata.get("topic") or _best_heading(headings) or "",
            "teacher_notes": "",
        }

    title = _choose_title(headings, body_lines, index)
    subtitle = _choose_subtitle(headings, metadata)
    content = "\n".join(body_lines).strip()
    slide_type = classify_slide(title, content, bullets)
    visual_hint = infer_visual_hint(" ".join([title, subtitle, content, " ".join(bullets)]))

    return {
        "type": slide_type,
        "title": title,
        "subtitle": subtitle,
        "content": content,
        "bullets": bullets,
        "visual_hint": visual_hint,
        "teacher_notes": "",
    }


def classify_slide(title: str, content: str, bullets: List[str]) -> str:
    """Infer a slide template from title/content."""
    haystack = _plain(" ".join([title, content, " ".join(bullets)]))
    if any(word in haystack for word in CLOSING_WORDS):
        return "closing"
    if _has_activity_signal(haystack):
        return "activity"
    if len(bullets) >= 2:
        return "list"
    starts_like_question = any(haystack.startswith(word) for word in QUESTION_WORDS)
    if ("?" in title or "?" in content or starts_like_question) and not content.strip() and not bullets:
        return "question"
    if any(word in haystack for word in ("paso", "primero", "segundo", "tercero")):
        return "steps"
    return "content"


def infer_visual_hint(text: str) -> str:
    """Return a compact keyword used by the visual library."""
    lower = _plain(text)
    keyword_groups = [
        ("figuras", ("figura", "circulo", "círculo", "cuadrado", "triangulo", "triángulo", "rectangulo", "rectángulo")),
        ("computadora", ("computadora", "monitor", "teclado", "mouse", "cpu", "impresora")),
        ("paint", ("paint", "pincel", "lapiz", "lápiz", "paleta", "colores")),
        ("plantas", ("planta", "semilla", "tallo", "flor", "hoja")),
        ("numeros", ("numero", "número", "sumar", "restar", "multiplicar", "matematica", "matemática")),
        ("lectura", ("leer", "cuento", "palabra", "lenguaje", "oracion", "oración")),
        ("ciencia", ("ciencia", "experimento", "energia", "energía", "animal", "agua")),
        ("sociales", ("mapa", "comunidad", "historia", "familia", "pais", "país")),
    ]
    for hint, words in keyword_groups:
        if any(word in lower for word in words):
            return hint
    return "educacion"


def ensure_useful_sequence(slides: List[Slide], metadata: Dict[str, str]) -> List[Slide]:
    """Keep generated slides useful even when the pasted text is short."""
    if not slides:
        return []

    has_non_cover = any(slide.get("type") != "cover" for slide in slides)
    if not has_non_cover and metadata.get("topic"):
        slides.append(
            {
                "type": "content",
                "title": metadata["topic"],
                "subtitle": metadata.get("unit", ""),
                "content": "Explique el tema con sus propias palabras y agregue ejemplos para la clase.",
                "bullets": [],
                "visual_hint": metadata["topic"],
                "teacher_notes": "",
            }
        )
    return slides


def clean_markdown_text(text: str) -> str:
    """Return a readable plain-text version of the pasted lesson."""
    clean = normalize_text(text)
    clean = re.sub(r"(?m)^#{1,6}\s*", "", clean)
    clean = re.sub(r"(?m)^\s*---+\s*$", "\n", clean)
    return re.sub(r"\n{3,}", "\n\n", clean).strip()


def _choose_title(headings: List[tuple[int, str]], body_lines: List[str], index: int) -> str:
    if headings:
        for level, text in reversed(headings):
            if level >= 3:
                return text
        return headings[-1][1]
    if body_lines:
        return body_lines[0][:80]
    return f"Diapositiva {index + 1}"


def _choose_subtitle(headings: List[tuple[int, str]], metadata: Dict[str, str]) -> str:
    if len(headings) > 1:
        return headings[0][1]
    return metadata.get("topic") or metadata.get("unit") or ""


def _best_heading(headings: List[tuple[int, str]]) -> str:
    return headings[-1][1] if headings else ""


def _is_metadata_only(headings: List[tuple[int, str]], body_lines: List[str], bullets: List[str]) -> bool:
    if body_lines or bullets or not headings:
        return False
    text = _plain(" ".join(heading for _, heading in headings))
    return any(word in text for word in ("grado", "unidad", "tema", "bachillerato", "parvularia"))


def _plain(value: str) -> str:
    replacements = str.maketrans("áéíóúüñÁÉÍÓÚÜÑ¿¡", "aeiouunAEIOUUN  ")
    return value.translate(replacements).lower()


def _has_activity_signal(text: str) -> bool:
    patterns = [
        r"\bactividad\b",
        r"\bpractica\b",
        r"\bejercicio\b",
        r"\bdibuja\b",
        r"\bcompleta\b",
        r"\bcolorea\b",
        r"\bescribe\b",
        r"\bresuelve\b",
        r"\bcuaderno\b",
        r"\bcomputadora\b",
    ]
    return any(re.search(pattern, text) for pattern in patterns)
