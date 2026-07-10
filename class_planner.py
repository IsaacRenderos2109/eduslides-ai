"""Build full lesson Markdown from a brief teacher plan."""

from __future__ import annotations

import re
import unicodedata
from typing import Any, Dict, List

from lesson_knowledge_base import (
    concept_activities,
    concept_closing,
    concept_definition,
    concept_examples,
    concept_ideas,
    concept_importance,
    concept_norms,
    concept_title,
    find_concept,
    incomplete_content_message,
)
from lesson_quality import clean_lesson_markdown
from utils import normalize_grade


DATE_RE = re.compile(
    r"(?im)^\s*(lunes|martes|miercoles|miércoles|jueves|viernes|sabado|sábado|domingo)\s+\d{1,2}/\d{1,2}/\d{4}\s*$"
)


def parse_lesson_plan(raw_text: str) -> Dict[str, Any]:
    """Extract useful planning fields from a short teacher plan."""
    text = normalize_plan_text(raw_text)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    sessions: List[Dict[str, str]] = []
    current: Dict[str, str] = {}

    for line in lines:
        if DATE_RE.match(line):
            if current:
                sessions.append(current)
            current = {"date": line}
            continue

        key_value = re.match(r"^([^:]+):\s*(.+)$", line)
        if key_value:
            key = _plain(key_value.group(1)).strip()
            value = key_value.group(2).strip()
            if "clase" in key:
                current["class"] = value
            elif "actividad" in key:
                current["activity"] = value
            elif "laboratorio" in key:
                current["lab"] = value
            elif "objetivo" in key:
                current["objective"] = value
            elif "inicio" in key:
                current["start"] = value
            elif "desarrollo" in key:
                current["development"] = value
            elif "cierre" in key:
                current["closing"] = value
            else:
                current[key] = value
            continue

        current.setdefault("notes", "")
        current["notes"] = (current["notes"] + "\n" + line).strip()

    if current:
        sessions.append(current)

    topic = _first_non_empty([session.get("class", "") for session in sessions]) or infer_topic(text)
    activities = [session.get("activity", "") for session in sessions if session.get("activity")]
    computer_activities = [session.get("lab", "") for session in sessions if session.get("lab")]
    for session in sessions:
        joined = " ".join([session.get("activity", ""), session.get("development", ""), session.get("lab", "")])
        if any(word in _plain(joined) for word in ("computadora", "navegador", "buscar", "internet", "laboratorio")):
            if session.get("development"):
                computer_activities.append(session["development"])

    return {
        "raw_text": text,
        "sessions": sessions,
        "dates": [session.get("date", "") for session in sessions if session.get("date")],
        "topic": topic,
        "objectives": _unique([session.get("objective", "") for session in sessions]),
        "starts": _unique([session.get("start", "") for session in sessions]),
        "developments": _unique([session.get("development", "") for session in sessions]),
        "closings": _unique([session.get("closing", "") for session in sessions]),
        "notebook_activities": _unique(activities),
        "computer_activities": _unique(computer_activities),
        "has_multiple_days": len(sessions) >= 2,
        "has_computer_activity": bool(computer_activities),
    }


def build_lesson_markdown(
    plan_data: Dict[str, Any],
    grade: str,
    unit_number: str,
    unit_name: str,
    subject: str,
    detail_level: str = "Normal",
    class_type: str = "Teorico-practica",
    activity_count: int = 3,
    include_options: Dict[str, bool] | None = None,
) -> str:
    """Generate a complete lesson by deterministic rules."""
    include_options = include_options or default_include_options()
    topic = plan_data.get("topic") or unit_name or "Tema de clase"
    grade_profile = normalize_grade(grade)
    unit_title = concept_title(unit_name) if unit_name and find_concept(unit_name) else (unit_name or concept_title(topic))
    detail = _plain(detail_level)
    full = detail == "completo"
    brief = detail == "breve"
    concept = find_concept(" ".join([topic, unit_title, plan_data.get("raw_text", "")]))
    concept_key = str(concept.get("key", "")) if concept else ""
    topic_source = _plain(" ".join([topic, unit_title, subject, plan_data.get("raw_text", "")]))
    internet = concept_key in {"internet", "internet educativo", "navegador web", "buscador"} or (
        "internet" in topic_source and concept_key not in {"ciudadania digital", "seguridad digital", "datos personales", "contrasena"}
    )

    lines: List[str] = [
        f"# {grade.upper()}",
        "",
        f"# UNIDAD {unit_number}: {unit_title.upper()}",
        "",
        f"## Tema: {build_topic_title(topic, internet)}",
        "",
    ]

    if include_options.get("initial_activity", True):
        lines += ["### Actividad inicial", "", initial_activity_text(topic, internet), "", "---", ""]

    if include_options.get("theory", True):
        if internet and not concept_key:
            lines += internet_theory_sections(grade=grade, full=full, brief=brief)
        else:
            lines += generic_theory_sections(topic=topic, grade=grade, full=full, brief=brief)
        lines += level_specific_section(topic=topic, grade_profile=grade_profile, internet=internet)

    if include_options.get("notebook", True):
        lines += notebook_section(topic=topic, internet=internet, activity_count=activity_count, grade_profile=grade_profile)

    if include_options.get("computer", True) and (plan_data.get("has_computer_activity") or "informatica" in _plain(subject)):
        lines += computer_section(plan_data=plan_data, internet=internet)

    if include_options.get("review_questions", True):
        lines += review_section(topic=topic, internet=internet)

    if include_options.get("closing", True):
        lines += closing_section(topic=topic)

    if include_options.get("learned_today", True):
        lines += learned_today_section(internet=internet, topic=topic)

    return clean_lesson_markdown("\n".join(lines).strip() + "\n")


def generate_lesson_from_plan_rules(
    plan_text: str,
    grade: str,
    unit_number: str,
    unit_name: str,
    subject: str,
    detail_level: str,
    class_type: str,
    activity_count: int,
    include_options: Dict[str, bool] | None = None,
) -> str:
    """Fallback generation when Ollama is unavailable."""
    plan_data = parse_lesson_plan(plan_text)
    return build_lesson_markdown(
        plan_data=plan_data,
        grade=grade,
        unit_number=unit_number,
        unit_name=unit_name,
        subject=subject,
        detail_level=detail_level,
        class_type=class_type,
        activity_count=activity_count,
        include_options=include_options,
    )


def default_include_options() -> Dict[str, bool]:
    return {
        "initial_activity": True,
        "theory": True,
        "notebook": True,
        "computer": True,
        "review_questions": True,
        "closing": True,
        "learned_today": True,
    }


def build_topic_title(topic: str, internet: bool) -> str:
    if internet:
        concept = find_concept(topic)
        if concept and concept.get("key") != "internet":
            return str(concept.get("title", topic))
        return "¿Que es Internet y como abrir un navegador?"
    return concept_title(topic)


def initial_activity_text(topic: str, internet: bool) -> str:
    plain_topic = _plain(topic)
    concept = find_concept(topic)
    if "seguridad digital" in plain_topic:
        return (
            "Conversamos sobre el uso de computadoras, celulares e Internet.\n\n"
            "* ¿Que dispositivos tecnologicos usamos?\n"
            "* ¿Que hacemos cuando aparece algo extraño en una pantalla?\n"
            "* ¿Por que no debemos compartir contraseñas?\n\n"
            "Luego dibujamos un dispositivo y escribimos una regla para usarlo con seguridad."
        )
    if internet:
        return (
            "Conversamos sobre las formas en que usamos Internet para aprender.\n\n"
            "* ¿Has usado Internet para buscar informacion?\n"
            "* ¿Que paginas o videos educativos conoces?\n"
            "* ¿Por que debemos pedir ayuda al buscar informacion?\n\n"
            "Luego escribimos una palabra clave que podria servir para buscar un tema escolar."
        )
    if concept:
        title = concept_title(topic)
        activities = concept_activities(topic)
        prompts = [
            f"¿Que has escuchado sobre {title}?",
            f"¿Donde podemos observar {title} en la escuela, la casa o la tecnologia?",
            "¿Que accion correcta podemos practicar hoy?",
        ]
        activity = activities[0] if activities else f"Escribe una idea o dibujo relacionado con {title}."
        return (
            f"Conversamos brevemente sobre {title} antes de iniciar la clase.\n\n"
            + "\n".join(f"* {prompt}" for prompt in prompts)
            + f"\n\nLuego realizamos esta actividad inicial: {activity}"
        )
    return incomplete_content_message(topic)


def internet_theory_sections(grade: str, full: bool, brief: bool) -> List[str]:
    extra = ""
    if full:
        extra = " Tambien permite realizar tareas, ver videos educativos, leer noticias, usar plataformas de aprendizaje y comunicarse con otras personas de forma responsable."
    sections = [
        ("## ¿Que es Internet?", f"Internet es una red mundial que conecta millones de computadoras y dispositivos para compartir informacion y comunicarse.{extra}"),
        ("## ¿Que es un navegador web?", "Un navegador web es un programa que permite abrir paginas de Internet. Algunos navegadores conocidos son Google Chrome, Microsoft Edge, Mozilla Firefox y Safari."),
        ("## ¿Para que sirve Internet en la educacion?", "Internet sirve para buscar informacion, observar imagenes, leer textos, aprender con videos, practicar actividades y resolver dudas con apoyo del docente."),
        ("## ¿Que hacer antes de buscar informacion?", "Antes de buscar informacion se debe leer bien la indicacion, escribir palabras clave, elegir paginas confiables y pedir ayuda si aparece contenido desconocido."),
        ("## ¿Que es un buscador?", "Un buscador es una pagina o herramienta que ayuda a encontrar informacion en Internet. Para usarlo se escriben palabras relacionadas con el tema que se desea investigar."),
    ]
    if brief:
        sections = sections[:3]
    lines: List[str] = []
    for title, body in sections:
        lines += [title, "", body, "", "---", ""]
    return lines


def topic_definition(topic: str) -> str:
    return concept_definition(topic)


def important_ideas(topic: str) -> str:
    ideas = concept_ideas(topic)
    if not ideas:
        return f"* {incomplete_content_message(topic)}"
    return _bullet_text(ideas[:6])


def concrete_examples(topic: str) -> str:
    examples = concept_examples(topic)
    if not examples:
        return f"* {incomplete_content_message(topic)}"
    return _bullet_text(examples[:6])


def generic_theory_sections(topic: str, grade: str, full: bool, brief: bool) -> List[str]:
    title = concept_title(topic)
    importance = concept_importance(topic)
    norms = concept_norms(topic)
    sections = [
        (f"## ¿Que es {title}?", topic_definition(topic)),
        (f"## ¿Por que es importante {title}?", _bullet_text(importance) if importance else incomplete_content_message(topic)),
        ("## Ideas importantes", important_ideas(topic)),
    ]
    if norms:
        sections.append((f"## Normas de {title}", _bullet_text(norms)))
    sections.append(("## Ejemplos", concrete_examples(topic)))
    if full:
        activities = concept_activities(topic)
        body = _bullet_text(activities[:3]) if activities else incomplete_content_message(topic)
        sections.append(("## Aplicacion practica", body))
    if brief:
        sections = sections[:2]

    lines: List[str] = []
    for section_title, body in sections:
        lines += [section_title, "", body, "", "---", ""]
    return lines


def level_specific_section(topic: str, grade_profile: Dict[str, str], internet: bool) -> List[str]:
    group = grade_profile.get("level_group", "primer_ciclo")
    if group == "primer_ciclo":
        return []
    examples = concept_examples(topic)
    example_text = examples[0] if examples else incomplete_content_message(topic)
    if group == "segundo_ciclo":
        body = f"Leemos este caso breve: {example_text} Luego comentamos que decision correcta se debe tomar y escribimos una respuesta corta en el cuaderno."
        title = "## Practica guiada"
    elif group == "tercer_ciclo":
        body = f"Analizamos el caso: {example_text} Identificamos el problema, la accion responsable y una consecuencia positiva de actuar correctamente."
        title = "## Analisis y aplicacion"
    else:
        body = f"Analizamos este caso practico: {example_text} Escribimos criterios para tomar una decision responsable, sus consecuencias y una propuesta de solucion."
        title = "## Caso practico y reflexion"
    return [title, "", body, "", "---", ""]


def notebook_section(topic: str, internet: bool, activity_count: int, grade_profile: Dict[str, str]) -> List[str]:
    plain_topic = _plain(topic)
    group = grade_profile.get("level_group", "primer_ciclo")
    title = concept_title(topic)
    activities = concept_activities(topic)

    if group in {"tercer_ciclo", "bachillerato"}:
        questions = [
            f"Explica con tus palabras que significa {title}.",
            f"Describe un ejemplo o caso relacionado con {title}.",
            "¿Que decision responsable tomarias y por que?",
        ]
        if group == "bachillerato":
            questions.append("Propone una conclusion tecnica o reflexiva sobre el tema.")
    elif "seguridad digital" in plain_topic:
        questions = [
            "¿Que es la seguridad digital?",
            "¿Por que no debemos compartir contraseñas?",
            "¿Que debes hacer si ves algo extraño en Internet?",
        ]
    elif internet:
        questions = [
            "¿Que es Internet?",
            "¿Para que sirve un navegador web?",
            "Escribe dos usos educativos de Internet.",
        ]
    else:
        questions = [
            f"¿Que significa {title}?",
            f"Escribe un ejemplo relacionado con {title}.",
            "¿Que accion correcta puedes practicar?",
        ]

    if group in {"tercer_ciclo", "bachillerato"}:
        completion_items = [
            f"1. {title} significa __________________________.",
            "2. Un caso donde se aplica el tema es __________________________.",
            "3. Una conclusion personal es __________________________.",
        ]
        final_activity_title = "### 3. Analiza y aplica."
        drawing_instruction = (
            f"Lee un caso relacionado con {title}. Escribe el problema, una posible solucion y una reflexion final."
            if group == "bachillerato"
            else f"Investiga un ejemplo breve relacionado con {title}. Escribe que ocurre, por que es importante y como se puede aplicar."
        )
    else:
        completion_items = [
            "1. Internet nos ayuda a __________________________.",
            "2. Un navegador web sirve para __________________________.",
            "3. Antes de buscar informacion debo __________________________.",
        ] if internet else [
            f"1. {title} significa __________________________.",
            "2. Un ejemplo del tema es __________________________.",
            "3. Hoy aprendi que __________________________.",
        ]
        final_activity_title = "### 3. Dibuja y escribe."
        drawing_instruction = (
            "Dibuja una computadora o un dispositivo conectado a Internet. Luego escribe una forma correcta de usarlo para aprender."
            if internet
            else (activities[0] if activities else incomplete_content_message(topic))
        )

    lines = ["## Actividades en el cuaderno", "", "### 1. Responde.", ""]
    for question in questions[: max(2, min(3, activity_count))]:
        lines += [f"**{question}**", "", "---", ""]
    lines += [
        "### 2. Completa.",
        "",
        *completion_items,
        "",
        "---",
        "",
        final_activity_title,
        "",
        drawing_instruction,
        "",
        "---",
        "",
    ]
    return lines


def computer_section(plan_data: Dict[str, Any], internet: bool) -> List[str]:
    development = _first_non_empty(plan_data.get("computer_activities", [])) or "Abrir navegador y buscar informacion"
    if internet:
        steps = [
            "Enciende la computadora con ayuda del docente.",
            "Abre el navegador web indicado.",
            "Escribe una busqueda relacionada con el tema de clase.",
            "Observa los resultados y elige una pagina segura con apoyo del docente.",
            "Escribe en el cuaderno una informacion importante que encontraste.",
        ]
    else:
        steps = [
            "Abre el programa indicado por el docente.",
            f"Realiza la practica: {development}.",
            "Sigue las instrucciones paso a paso.",
            "Guarda o muestra tu trabajo al docente.",
        ]
    lines = ["## Actividad en la computadora", ""]
    for index, step in enumerate(steps, start=1):
        lines.append(f"{index}. {step}")
    lines += ["", "---", ""]
    return lines


def review_section(topic: str, internet: bool) -> List[str]:
    title = concept_title(topic)
    if internet:
        bullets = [
            "¿Que es Internet?",
            "¿Que navegador web conoces?",
            "¿Por que debemos buscar informacion con cuidado?",
        ]
    else:
        bullets = [
            f"¿Que significa {title}?",
            "¿Que ejemplo puedes dar?",
            "¿Que norma o accion correcta puedes practicar?",
        ]
    lines = ["## Preguntas de repaso", ""]
    lines += [f"* {item}" for item in bullets]
    lines += ["", "---", ""]
    return lines


def closing_section(topic: str) -> List[str]:
    return ["## Cierre", "", concept_closing(topic), "", "---", ""]


def learned_today_section(internet: bool, topic: str) -> List[str]:
    bullets = [
        "Internet permite buscar y compartir informacion.",
        "Un navegador web ayuda a abrir paginas de Internet.",
        "Debemos buscar informacion con responsabilidad y apoyo del docente.",
    ] if internet else concept_ideas(topic)[:3]
    if not bullets:
        bullets = [incomplete_content_message(topic)]
    return ["## ¿Que aprendimos hoy?", "", *[f"* {item}" for item in bullets], "", "---", ""]


def normalize_plan_text(raw_text: str) -> str:
    text = (raw_text or "").replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("→", "->")
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def infer_topic(text: str) -> str:
    match = re.search(r"(?im)^\s*(?:clase|tema)\s*:\s*(.+)$", text)
    if match:
        return match.group(1).strip()
    return "Clase educativa"


def _unique(values: List[str]) -> List[str]:
    seen = set()
    result = []
    for value in values:
        cleaned = value.strip()
        marker = _plain(cleaned)
        if cleaned and marker not in seen:
            result.append(cleaned)
            seen.add(marker)
    return result


def _first_non_empty(values: List[str]) -> str:
    for value in values:
        if value and value.strip():
            return value.strip()
    return ""


def _plain(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", str(value))
    return "".join(char for char in normalized if not unicodedata.combining(char)).lower()


def _bullet_text(items: List[str]) -> str:
    return "\n".join(f"* {item}" for item in items if item.strip())
