"""Optional local AI helpers backed by Ollama.

All functions are defensive: the app keeps working by rules when Ollama is not
installed, not running, or returns unexpected output.
"""

from __future__ import annotations

import json
import os
import re
from typing import Any, Dict, Optional

import requests
from dotenv import load_dotenv

from class_planner import generate_lesson_from_plan_rules
from lesson_quality import clean_lesson_markdown, count_planning_warnings, validate_lesson_content
from prompt_manager import build_lesson_generation_prompt, build_lesson_repair_prompt, build_lesson_rewrite_prompt


load_dotenv()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")
TIMEOUT_SECONDS = 8


def is_ollama_available() -> bool:
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=2)
        return response.ok
    except requests.RequestException:
        return False


def generate_slide_plan(content: str, grade: str, subject: str, style: str, model: Optional[str] = None) -> Optional[str]:
    """Ask Ollama for a brief slide organization plan."""
    prompt = f"""
Eres un asistente para docentes. Organiza este contenido en una presentacion educativa.
Grado: {grade}
Asignatura: {subject}
Estilo: {style}

Devuelve una lista breve de diapositivas sugeridas con titulo y proposito. No inventes datos.

Contenido:
{content[:6000]}
"""
    return _ollama_generate(prompt, model=model)


def suggest_visuals(slide: Dict[str, Any], grade: str, subject: str, model: Optional[str] = None) -> str:
    prompt = f"""
Sugiere una ilustracion simple sin internet para esta diapositiva.
Usa solo palabras clave como: figuras, computadora, paint, plantas, numeros, pregunta, actividad, educacion.
Grado: {grade}
Asignatura: {subject}
Titulo: {slide.get('title', '')}
Contenido: {slide.get('content', '')}
"""
    answer = _ollama_generate(prompt, model=model, timeout=5)
    if not answer:
        return str(slide.get("visual_hint", "educacion"))
    return answer.strip().splitlines()[0][:80]


def simplify_text_for_grade(text: str, grade: str, model: Optional[str] = None) -> str:
    if not text.strip():
        return text
    prompt = f"""
Reescribe el siguiente texto para estudiantes de {grade}. Conserva el significado,
usa lenguaje claro y no agregues informacion nueva. Devuelve solo el texto final.

Texto:
{text[:2500]}
"""
    return _ollama_generate(prompt, model=model, timeout=TIMEOUT_SECONDS) or text


def generate_teacher_notes(slide: Dict[str, Any], grade: str, model: Optional[str] = None) -> str:
    prompt = f"""
Crea notas breves para el docente sobre como explicar esta diapositiva a {grade}.
Incluye una pregunta oral y una indicacion de actividad si aplica.

Titulo: {slide.get('title', '')}
Contenido: {slide.get('content', '')}
Ideas: {', '.join(slide.get('bullets', []) or [])}
"""
    return _ollama_generate(prompt, model=model, timeout=TIMEOUT_SECONDS) or _fallback_teacher_notes(slide, grade)


def generate_lesson_from_plan(
    plan_text: str,
    grade: str,
    unit_number: str,
    unit_name: str,
    subject: str,
    detail_level: str,
    include_options: Dict[str, bool],
    class_type: str = "Teorico-practica",
    activity_count: int = 3,
    model: Optional[str] = None,
) -> str:
    """Generate a developed Markdown lesson from a brief plan.

    Ollama is used only when available. Otherwise a deterministic rule-based
    lesson is returned so the workflow remains usable offline.
    """
    if is_ollama_available():
        prompt = build_lesson_generation_prompt(
            plan_text=plan_text,
            grade=grade,
            unit_number=unit_number,
            unit_name=unit_name,
            subject=subject,
            detail_level=detail_level,
            class_type=class_type,
            activity_count=activity_count,
            include_options=include_options,
        )
        answer = _ollama_generate(prompt, model=model, timeout=45)
        if answer and _looks_like_lesson_markdown(answer):
            lesson = clean_lesson_markdown(_clean_markdown_answer(answer))
            warnings = validate_lesson_content(lesson)
            if count_planning_warnings(warnings) <= 1:
                return lesson

            retry_prompt = build_lesson_rewrite_prompt(
                previous_answer=answer,
                plan_text=plan_text,
                grade=grade,
                subject=subject,
            )
            retry = _ollama_generate(retry_prompt, model=model, timeout=45)
            if retry and _looks_like_lesson_markdown(retry):
                retry_lesson = clean_lesson_markdown(_clean_markdown_answer(retry))
                retry_warnings = validate_lesson_content(retry_lesson)
                if count_planning_warnings(retry_warnings) <= count_planning_warnings(warnings):
                    return retry_lesson

    return clean_lesson_markdown(generate_lesson_from_plan_rules(
        plan_text=plan_text,
        grade=grade,
        unit_number=unit_number,
        unit_name=unit_name,
        subject=subject,
        detail_level=detail_level,
        class_type=class_type,
        activity_count=activity_count,
        include_options=include_options,
    ))


def repair_generic_lesson(
    markdown_text: str,
    original_plan: str,
    config: Dict[str, Any],
    model: Optional[str] = None,
) -> str:
    """Repair a generated lesson that still contains generic or planning text."""
    cleaned_original = clean_lesson_markdown(markdown_text)
    original_warnings = validate_lesson_content(cleaned_original)
    if not is_ollama_available():
        return cleaned_original

    prompt = build_lesson_repair_prompt(
        markdown_text=cleaned_original,
        original_plan=original_plan,
        grade=str(config.get("grade", "Primer grado")),
        subject=str(config.get("subject", "Informatica")),
    )
    answer = _ollama_generate(prompt, model=model or config.get("model") or None, timeout=45)
    if not answer or not _looks_like_lesson_markdown(answer):
        return cleaned_original

    repaired = clean_lesson_markdown(_clean_markdown_answer(answer))
    repaired_warnings = validate_lesson_content(repaired)
    if count_planning_warnings(repaired_warnings) <= count_planning_warnings(original_warnings):
        return repaired
    return cleaned_original


def improve_slides_with_ai(
    slides: list[dict],
    original_content: str,
    grade: str,
    subject: str,
    style: str,
    model: Optional[str] = None,
    notes: bool = False,
) -> list[dict]:
    """Ask Ollama to improve the rule-generated slide deck.

    The input deck is already usable. Ollama is only allowed to improve
    organization, language, density, titles, notes and visual hints.
    """
    if not is_ollama_available():
        return slides

    schema_hint = """
Devuelve SOLO JSON valido con esta forma:
[
  {
    "type": "cover|content|list|activity|question|closing|steps",
    "title": "titulo breve",
    "subtitle": "subtitulo opcional",
    "content": "texto breve",
    "bullets": ["idea 1", "idea 2"],
    "visual_hint": "figuras|computadora|paint|plantas|numeros|pregunta|actividad|educacion",
    "teacher_notes": "nota docente breve"
  }
]
"""
    prompt = f"""
Eres un asistente pedagogico local para docentes. Mejora una presentacion ya generada por reglas.
No uses internet. No inventes datos. No menciones que eres IA.

Objetivo:
- Reorganizar el contenido si mejora la clase.
- Resumir texto largo.
- Adaptar el lenguaje a {grade}.
- Sugerir titulos mas claros.
- Sugerir visuales con palabras clave simples.
- Dividir diapositivas saturadas.
- Mantener una presentacion breve, clara y lista para clase.
- Generar notas docentes solo si se solicita: {notes}.

Grado: {grade}
Asignatura: {subject}
Estilo visual: {style}

Contenido original:
{original_content[:7000]}

Presentacion base generada por reglas:
{json.dumps(slides, ensure_ascii=False, indent=2)[:9000]}

{schema_hint}
"""
    answer = _ollama_generate(prompt, model=model, timeout=20)
    parsed = _extract_json_list(answer)
    if not parsed:
        return enrich_slides_with_ai(slides, grade=grade, subject=subject, model=model, notes=notes)
    return _sanitize_ai_slides(parsed, fallback=slides, notes=notes)


def enrich_slides_with_ai(slides: list[dict], grade: str, subject: str, model: Optional[str] = None, notes: bool = False) -> list[dict]:
    """Lightly improve slides with Ollama when it is available."""
    if not is_ollama_available():
        return slides
    enriched: list[dict] = []
    for slide in slides:
        updated = dict(slide)
        if updated.get("content") and updated.get("type") in {"content", "question", "closing"}:
            updated["content"] = simplify_text_for_grade(str(updated["content"]), grade, model=model)
        updated["visual_hint"] = suggest_visuals(updated, grade, subject, model=model) or updated.get("visual_hint", "")
        if notes:
            updated["teacher_notes"] = generate_teacher_notes(updated, grade, model=model)
        enriched.append(updated)
    return enriched


def _extract_json_list(answer: Optional[str]) -> Optional[list[dict]]:
    if not answer:
        return None
    text = answer.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?", "", text, flags=re.I).strip()
        text = re.sub(r"```$", "", text).strip()
    match = re.search(r"\[[\s\S]*\]", text)
    if match:
        text = match.group(0)
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, list):
        return None
    slides = [item for item in data if isinstance(item, dict)]
    return slides or None


def _sanitize_ai_slides(ai_slides: list[dict], fallback: list[dict], notes: bool) -> list[dict]:
    valid_types = {"cover", "content", "list", "activity", "question", "closing", "steps"}
    cleaned: list[dict] = []
    for index, slide in enumerate(ai_slides, start=1):
        title = str(slide.get("title") or f"Diapositiva {index}").strip()
        bullets = slide.get("bullets") or []
        if not isinstance(bullets, list):
            bullets = []
        cleaned.append(
            {
                "type": str(slide.get("type", "content")) if slide.get("type") in valid_types else "content",
                "title": title[:100],
                "subtitle": str(slide.get("subtitle", "")).strip()[:120],
                "content": _trim_text(str(slide.get("content", "")).strip(), max_words=80),
                "bullets": [_trim_text(str(item), max_words=16) for item in bullets[:6] if str(item).strip()],
                "visual_hint": str(slide.get("visual_hint") or "educacion").strip()[:80],
                "teacher_notes": str(slide.get("teacher_notes", "")).strip()[:500] if notes else "",
            }
        )
    return cleaned or fallback


def _trim_text(text: str, max_words: int) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]).rstrip(".,;:") + "..."


def _ollama_generate(prompt: str, model: Optional[str] = None, timeout: int = TIMEOUT_SECONDS) -> Optional[str]:
    if not is_ollama_available():
        return None
    payload = {
        "model": model or OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.3},
    }
    try:
        response = requests.post(f"{OLLAMA_URL}/api/generate", json=payload, timeout=timeout)
        response.raise_for_status()
        data = response.json()
        return str(data.get("response", "")).strip() or None
    except (requests.RequestException, json.JSONDecodeError, KeyError, TypeError):
        return None


def _looks_like_lesson_markdown(answer: str) -> bool:
    text = answer.strip()
    return "# " in text and "##" in text and "---" in text


def _clean_markdown_answer(answer: str) -> str:
    text = answer.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:markdown|md)?", "", text, flags=re.I).strip()
        text = re.sub(r"```$", "", text).strip()
    return text + "\n"


def _fallback_teacher_notes(slide: Dict[str, Any], grade: str) -> str:
    title = slide.get("title", "la diapositiva")
    return (
        f"Explique {title} con ejemplos cercanos al grupo de {grade}. "
        "Invite a los estudiantes a responder una pregunta oral y verifique comprension antes de avanzar."
    )
