"""Validation and cleanup for developed lesson Markdown."""

from __future__ import annotations

import re
import unicodedata
from typing import List, Tuple

from lesson_knowledge_base import (
    concept_activities,
    concept_closing,
    concept_definition,
    concept_examples,
    concept_ideas,
    concept_importance,
    find_concept,
    incomplete_content_message,
)


GENERIC_PATTERNS = [
    r"es el tema principal de la clase",
    r"tema principal de la clase",
    r"es un contenido que podemos comprender",
    r"en esta clase estudiamos",
    r"se explicara",
    r"se hablara",
    r"se realizara",
    r"se comentara",
    r"se trabajara",
    r"se presentaran",
    r"se relacionara",
    r"se relacionaran",
    r"se abordara",
    r"los estudiantes identificaran",
    r"los estudiantes escucharan",
    r"los estudiantes comentaran",
    r"los estudiantes aplicaran",
    r"el docente explicara",
    r"el docente reforzara",
    r"para que los estudiantes comprendan",
    r"para comprender su importancia",
    r"relacionarlas con situaciones de la vida diaria",
    r"relacionarlo con situaciones de la vida diaria",
    r"relacionar .* con la vida diaria",
    r"se comprende mejor con definiciones claras",
    r"puede observarse en una actividad de clase",
    r"otro ejemplo es explicar",
    r"resolver una pregunta permite comprobar la comprension",
    r"recordamos las ideas principales",
]


def clean_lesson_markdown(markdown_text: str) -> str:
    """Remove known planning phrases and repair generic sections when possible."""
    text = (markdown_text or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not text:
        return ""

    topic = _infer_topic(text)
    subject_text = _plain(" ".join([topic, text]))

    text = _replace_generic_question_sections(text, topic, subject_text)
    text = _replace_section(text, "Actividad inicial", _initial_activity(topic, subject_text))
    text = _replace_section(text, "Ideas importantes", _important_ideas(topic, subject_text))
    text = _replace_section(text, "Ejemplos", _examples(topic, subject_text))
    text = _replace_section(text, "Cierre", _closing(topic, subject_text))
    text = _replace_section(text, "¿Que aprendimos hoy?", _learned_today(topic, subject_text))
    text = _replace_section(text, "¿Qué aprendimos hoy?", _learned_today(topic, subject_text))

    lines = []
    for line in text.splitlines():
        if _contains_planning_phrase(line) and not line.lstrip().startswith(("*", "-", "1.", "2.", "3.")):
            continue
        lines.append(line)

    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    return cleaned + "\n"


def validate_lesson_content(markdown_text: str) -> List[str]:
    """Return warnings for planning-like or underdeveloped lesson content."""
    text = markdown_text or ""
    warnings: List[str] = []

    planning_hits = sorted({pattern for pattern in GENERIC_PATTERNS if re.search(pattern, _plain(text), flags=re.I)})
    if planning_hits:
        warnings.append(f"Contiene frases genericas o de planificacion: {', '.join(planning_hits[:6])}.")

    if "no se encontro contenido suficiente" in _plain(text):
        warnings.append("Hay secciones incompletas porque la base local no reconoce completamente el tema.")

    for title, body in _sections(text):
        plain_title = _plain(title)
        words = re.findall(r"\w+", body)
        is_container = plain_title.startswith("tema:") or plain_title in {"actividades en el cuaderno"}

        if not body.strip() and not is_container:
            warnings.append(f"Seccion vacia: {title}.")
        elif len(words) < 8 and not is_container:
            warnings.append(f"Seccion muy corta o poco desarrollada: {title}.")

        if _contains_planning_phrase(body):
            warnings.append(f"Seccion con lenguaje generico o de planificacion: {title}.")

        if _is_question_heading(title) and not _is_activity_context(title, body) and not is_container:
            if len(words) < 12 or _contains_planning_phrase(body):
                warnings.append(f"Pregunta de contenido sin respuesta desarrollada: {title}.")
            if re.search(r"_{5,}", body):
                warnings.append(f"Pregunta de contenido contiene espacio en blanco: {title}.")

        if plain_title in {"ideas importantes", "ejemplos"} and not re.search(r"(?m)^\s*[*-]\s+\S+", body):
            warnings.append(f"La seccion {title} debe incluir lista concreta.")

    return _dedupe(warnings)


def count_planning_warnings(warnings: List[str]) -> int:
    markers = ("planificacion", "generica", "generico", "sin respuesta", "corta", "vacia", "incompleta")
    return sum(1 for warning in warnings if any(marker in _plain(warning) for marker in markers))


def _replace_generic_question_sections(text: str, topic: str, subject_text: str) -> str:
    replacements = {
        f"¿Que es {topic}?": _definition(topic, subject_text),
        f"¿Qué es {topic}?": _definition(topic, subject_text),
        f"¿Por que es importante {topic}?": _importance(topic, subject_text),
        f"¿Por qué es importante {topic}?": _importance(topic, subject_text),
    }
    for title, body in replacements.items():
        text = _replace_section(text, title, body)
    return text


def _replace_section(text: str, title: str, new_body: str) -> str:
    escaped = re.escape(title)
    pattern = re.compile(rf"(?ms)(^##+\s+{escaped}\s*\n)(.*?)(?=^---\s*$|^##+\s+|\Z)")

    def repl(match: re.Match[str]) -> str:
        body = match.group(2).strip()
        if body and not _contains_planning_phrase(body) and len(re.findall(r"\w+", body)) >= 10:
            return match.group(0)
        return match.group(1) + "\n" + new_body.strip() + "\n\n"

    return pattern.sub(repl, text)


def _sections(text: str) -> List[Tuple[str, str]]:
    matches = list(re.finditer(r"(?m)^(##+)\s+(.+?)\s*$", text or ""))
    result: List[Tuple[str, str]] = []
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        title = match.group(2).strip()
        body = re.sub(r"(?m)^---\s*$", "", text[start:end]).strip()
        result.append((title, body))
    return result


def _contains_planning_phrase(text: str) -> bool:
    plain = _plain(text)
    return any(re.search(pattern, plain, flags=re.I) for pattern in GENERIC_PATTERNS)


def _is_question_heading(title: str) -> bool:
    stripped = title.strip()
    return stripped.startswith("¿") or stripped.endswith("?")


def _is_activity_context(title: str, body: str) -> bool:
    combined = _plain(" ".join([title, body[:220]]))
    markers = (
        "actividades en el cuaderno",
        "actividad",
        "responde",
        "completa",
        "dibuja",
        "escribe",
        "relaciona",
        "analiza",
        "preguntas de repaso",
        "evaluacion",
        "practica",
    )
    return any(marker in combined for marker in markers)


def _infer_topic(text: str) -> str:
    for pattern in (
        r"(?im)^##\s+Tema:\s*(.+?)\s*$",
        r"(?im)^\s*(?:clase|tema)\s*:\s*(.+?)\s*$",
        r"(?im)^#\s+UNIDAD\s+\S+:\s*(.+?)\s*$",
    ):
        match = re.search(pattern, text)
        if match:
            return _clean_topic(match.group(1))
    return "el tema"


def _clean_topic(topic: str) -> str:
    topic = re.sub(r"^¿?que es\s+", "", topic.strip(), flags=re.I)
    topic = topic.strip(" ?¿.")
    return topic or "el tema"


def _definition(topic: str, subject_text: str) -> str:
    concept = find_concept(" ".join([topic, subject_text]))
    if concept:
        return str(concept.get("definition", "")).strip()
    return concept_definition(topic) if find_concept(topic) else incomplete_content_message(topic)


def _importance(topic: str, subject_text: str) -> str:
    concept = find_concept(" ".join([topic, subject_text]))
    key_text = str(concept.get("title", topic)) if concept else topic
    items = concept_importance(key_text)
    if not items and concept:
        items = [str(item) for item in concept.get("importance", []) if str(item).strip()]
    if not items:
        return incomplete_content_message(topic)
    return "\n".join(f"* {item}" for item in items[:6])


def _initial_activity(topic: str, subject_text: str) -> str:
    concept = find_concept(" ".join([topic, subject_text]))
    if concept:
        title = str(concept.get("title", topic))
        activities = [str(item) for item in concept.get("activities", []) if str(item).strip()]
        activity = activities[0] if activities else f"Escribe una accion correcta relacionada con {title}."
        return (
            f"Conversamos brevemente sobre {title} con ejemplos cercanos.\n\n"
            f"* ¿Que sabemos sobre {title}?\n"
            "* ¿Que accion correcta podemos practicar?\n"
            "* ¿Cuando debemos pedir ayuda?\n\n"
            f"Luego realizamos: {activity}"
        )
    return incomplete_content_message(topic)


def _important_ideas(topic: str, subject_text: str) -> str:
    concept = find_concept(" ".join([topic, subject_text]))
    if concept:
        items = [str(item) for item in concept.get("important_ideas", []) if str(item).strip()]
        if items:
            return "\n".join(f"* {item}" for item in items[:6])
    ideas = concept_ideas(topic)
    return "\n".join(f"* {item}" for item in ideas[:6]) if ideas else f"* {incomplete_content_message(topic)}"


def _examples(topic: str, subject_text: str) -> str:
    concept = find_concept(" ".join([topic, subject_text]))
    if concept:
        items = [str(item) for item in concept.get("examples", []) if str(item).strip()]
        if items:
            return "\n".join(f"* {item}" for item in items[:6])
    examples = concept_examples(topic)
    return "\n".join(f"* {item}" for item in examples[:6]) if examples else f"* {incomplete_content_message(topic)}"


def _closing(topic: str, subject_text: str) -> str:
    concept = find_concept(" ".join([topic, subject_text]))
    if concept:
        return str(concept.get("closing", "")).strip()
    return concept_closing(topic)


def _learned_today(topic: str, subject_text: str) -> str:
    concept = find_concept(" ".join([topic, subject_text]))
    if concept:
        items = [str(item) for item in concept.get("important_ideas", []) if str(item).strip()]
        if items:
            return "\n".join(f"* {item}" for item in items[:4])
    ideas = concept_ideas(topic)
    return "\n".join(f"* {item}" for item in ideas[:4]) if ideas else f"* {incomplete_content_message(topic)}"


def _plain(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", str(value))
    return "".join(char for char in normalized if not unicodedata.combining(char)).lower()


def _dedupe(values: List[str]) -> List[str]:
    seen = set()
    result = []
    for value in values:
        marker = _plain(value)
        if marker not in seen:
            result.append(value)
            seen.add(marker)
    return result
