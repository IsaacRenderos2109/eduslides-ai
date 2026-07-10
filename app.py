from __future__ import annotations

import hashlib
import json
import sys
import unicodedata
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))
loaded_utils = sys.modules.get("utils")
if loaded_utils is not None:
    loaded_path = Path(getattr(loaded_utils, "__file__", "") or "").resolve()
    if loaded_path.parent != APP_DIR:
        del sys.modules["utils"]

from ai_assistant import generate_lesson_from_plan, improve_slides_with_ai, is_ollama_available, repair_generic_lesson
from class_planner import default_include_options, generate_lesson_from_plan_rules, parse_lesson_plan
from html_generator import generate_presentation_html
from lesson_quality import clean_lesson_markdown, validate_lesson_content
from slide_parser import clean_markdown_text, extract_metadata, parse_markdown_to_sections
from utils import EDUCATIONAL_GRADES, GRADE_ALIASES, build_download_name, normalize_grade, read_example, save_generation_history, slides_to_teacher_guide


st.set_page_config(
    page_title="EduSlides AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)


GRADES = EDUCATIONAL_GRADES

SUBJECTS = [
    "Informatica",
    "Matematica",
    "Ciencia",
    "Lenguaje",
    "Formacion Cristiana",
    "Estudios Sociales",
    "Otra",
]

STYLES = [
    "Infantil colorido",
    "Tecnologia educativa",
    "Formal escolar",
    "Pizarra creativa",
    "Minimalista moderno",
]

TEXT_SIZES = ["Pequeno", "Normal", "Grande", "Muy grande"]
FORMATS = ["Pantalla 16:9", "Pantalla completa", "Impresion"]
VISUAL_QUALITIES = ["Basica", "Bonita", "Premium educativa"]
DECORATIVE_VISUALS = ["Sin ilustraciones decorativas"]
WORK_MODES = ["Ya tengo la clase desarrollada", "Crear clase desde planificacion breve"]


def main() -> None:
    init_state()
    render_header()
    config = render_sidebar()
    render_editor(config)


def init_state() -> None:
    init_lesson_state()
    st.session_state.setdefault("lesson_content", "")
    st.session_state.setdefault("lesson_generation_source", "")
    st.session_state.setdefault("last_plan_support", {})
    st.session_state.setdefault("slides", [])
    st.session_state.setdefault("html", "")
    st.session_state.setdefault("clean_text", "")
    st.session_state.setdefault("teacher_guide", "")
    st.session_state.setdefault("last_download_name", "presentacion_generada.html")
    st.session_state.setdefault("generation_mode", "Modo automatico por reglas")
    st.session_state.setdefault("last_config", {})
    st.session_state.setdefault("applied_config_hash", "")
    st.session_state.setdefault("last_original_content", "")


def init_lesson_state() -> None:
    st.session_state.setdefault("plan_text", "")
    st.session_state.setdefault("generated_lesson_markdown", "")
    st.session_state.setdefault("lesson_editor_text", "")
    st.session_state.setdefault("pending_lesson_editor_text", None)
    st.session_state.setdefault("lesson_quality_warnings", [])
    st.session_state.setdefault("lesson_repair_status", "")
    st.session_state.setdefault("presentation_source_markdown", "")
    st.session_state.setdefault("lesson_ready_for_presentation", False)


def render_header() -> None:
    st.title("EduSlides AI")
    st.caption("Crea clases completas desde planificacion breve o genera presentaciones desde una clase ya desarrollada.")


def render_sidebar() -> dict:
    st.sidebar.header("Configuracion")
    grade = st.sidebar.selectbox("Grado", GRADES, index=1)
    grade_profile = normalize_grade(grade)
    subject = st.sidebar.selectbox("Asignatura", SUBJECTS)
    style = st.sidebar.selectbox("Estilo visual", STYLES)
    visual_quality = st.sidebar.selectbox("Calidad visual", VISUAL_QUALITIES, index=2)
    decorative_visuals = DECORATIVE_VISUALS[0]
    st.sidebar.caption("Uso de visuales decorativos: desactivado globalmente.")
    text_size = st.sidebar.selectbox("Tamano de texto", TEXT_SIZES, index=1)
    output_format = st.sidebar.selectbox("Formato", FORMATS)

    st.sidebar.divider()
    st.sidebar.subheader("Opciones")
    generate_cover = st.sidebar.checkbox("Generar portada", value=True)
    generate_closing = st.sidebar.checkbox("Generar cierre", value=True)
    add_icons = False
    st.sidebar.caption("Iconos e ilustraciones decorativas: desactivados.")
    add_activities = st.sidebar.checkbox("Agregar actividades", value=True)
    add_notes = st.sidebar.checkbox("Agregar notas del docente", value=False)
    save_history = st.sidebar.checkbox("Guardar historial local", value=False)

    st.sidebar.divider()
    st.sidebar.subheader("Estado de IA")
    ollama_available = is_ollama_available()
    if ollama_available:
        st.sidebar.success("IA local activa con Ollama")
        model = st.sidebar.text_input("Modelo Ollama", value="llama3.1")
        ai_status = "IA local activa con Ollama"
    else:
        st.sidebar.warning("IA local no disponible")
        st.sidebar.info("Modo automatico por reglas")
        st.sidebar.caption("Modo IA no disponible. Se usara generacion automatica por reglas.")
        st.sidebar.caption("Ollama no esta disponible. Se generara una clase basica por reglas.")
        model = ""
        ai_status = "IA local no disponible"

    return {
        "grade": grade,
        "grade_profile": grade_profile,
        "level_group": grade_profile["level_group"],
        "subject": subject,
        "style": style,
        "visual_style": style,
        "visual_quality": visual_quality,
        "decorative_visuals": decorative_visuals,
        "text_size": text_size,
        "format": output_format,
        "presentation_format": output_format,
        "generate_cover": generate_cover,
        "generate_closing": generate_closing,
        "add_icons": add_icons,
        "add_activities": add_activities,
        "add_notes": add_notes,
        "save_history": save_history,
        "ollama_available": ollama_available,
        "model": model,
        "ai_status": ai_status,
    }


def render_editor(config: dict) -> None:
    work_mode = st.radio("Modo de trabajo", WORK_MODES, horizontal=True)
    if work_mode == "Crear clase desde planificacion breve":
        render_plan_to_lesson_flow(config)
    else:
        render_developed_lesson_flow(config)


def render_developed_lesson_flow(config: dict) -> None:
    button_cols = st.columns([1, 1, 2])
    with button_cols[0]:
        if st.button("Cargar ejemplo de prueba", use_container_width=True):
            st.session_state.lesson_content = read_example()
    with button_cols[1]:
        if st.button("Limpiar", use_container_width=True):
            clear_presentation_state()

    content = st.text_area(
        "Contenido de la clase",
        key="lesson_content",
        height=360,
        placeholder="Pegue aqui el contenido de la clase para generar la presentacion.",
    )
    config = resolve_grade_config(content, config)

    filename_input = st.text_input(
        "Nombre del archivo HTML",
        value="presentacion_generada",
        help="Puede escribir un nombre como quinto_grado_internet_educativo",
    )

    action_cols = st.columns([1, 1, 2])
    with action_cols[0]:
        generate = st.button("Generar presentacion automatica", type="primary", use_container_width=True)
    with action_cols[1]:
        regenerate = st.button("Regenerar por reglas", use_container_width=True)

    if generate or regenerate:
        generate_rule_based_presentation(content, filename_input, config)

    render_results(config, content, filename_input)


def render_plan_to_lesson_flow(config: dict) -> None:
    apply_pending_lesson_editor_text()
    tabs = st.tabs(["Planificacion", "Clase generada", "Presentacion", "Descargas"])

    with tabs[0]:
        st.subheader("Paso 1: Pegar planificacion breve")
        support = render_plan_support_fields()
        st.text_area(
            "Planificacion breve",
            key="plan_text",
            height=300,
            placeholder="Pegue aqui fechas, clase, objetivo, inicio, desarrollo, actividades y cierre.",
        )

        if st.session_state.plan_text.strip():
            detected = parse_lesson_plan(st.session_state.plan_text)
            st.info(f"Tema detectado: {detected.get('topic') or 'No detectado'}")
            if detected.get("has_multiple_days"):
                st.caption("Se detectaron dos o mas dias. Se uniran en una clase con parte teorica y practica.")

        action_cols = st.columns([1, 1, 1])
        with action_cols[0]:
            generate = st.button("Generar clase con IA", type="primary", use_container_width=True)
        with action_cols[1]:
            regenerate = st.button("Regenerar clase", use_container_width=True)
        with action_cols[2]:
            st.button("Limpiar", use_container_width=True, on_click=clear_plan_flow_state)

        if generate or regenerate:
            build_generated_lesson_from_plan({**config, **support})

    with tabs[1]:
        st.subheader("Paso 2 y 3: Revisar y editar")
        if not get_current_lesson_text():
            st.info("Genere una clase desde la pestana Planificacion para editarla aqui.")
        st.text_area("Clase generada", key="lesson_editor_text", height=600)
        st.caption(st.session_state.lesson_generation_source or "La clase generada aparecera aqui.")
        render_lesson_quality_messages()

        col_a, col_b, col_c, col_d = st.columns(4)
        with col_a:
            download_lesson_md_button("editor")
        with col_b:
            download_lesson_txt_button("editor")
        with col_c:
            if st.button("Mejorar contenido de la clase", use_container_width=True):
                improve_current_lesson_content(config)
        with col_d:
            if st.button("Usar esta clase para presentacion", use_container_width=True):
                use_generated_lesson_for_presentation(config, filename_input="presentacion_generada")

    with tabs[2]:
        st.subheader("Paso 4: Generar presentacion")
        filename_input = st.text_input("Nombre del archivo HTML", value="presentacion_generada", key="plan_html_filename")
        col_a, col_b = st.columns([1, 1])
        with col_a:
            if st.button("Generar presentacion desde clase editada", type="primary", use_container_width=True):
                use_generated_lesson_for_presentation(config, filename_input=filename_input)
        with col_b:
            if st.button("Aplicar cambios de diseno", use_container_width=True):
                source_markdown = st.session_state.get("presentation_source_markdown") or get_current_lesson_text()
                if st.session_state.slides and source_markdown.strip():
                    write_generation_state(
                        slides=st.session_state.slides,
                        original_content=source_markdown,
                        filename_input=filename_input,
                        config=config,
                        mode=st.session_state.generation_mode,
                    )
                    st.rerun()
                else:
                    st.warning("Primero genere la presentacion desde la clase editada.")
        render_results(config, st.session_state.get("presentation_source_markdown") or get_current_lesson_text(), filename_input)

    with tabs[3]:
        st.subheader("Paso 5: Descargar archivos")
        st.write("La clase completa y la presentacion son archivos diferentes.")
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            download_lesson_md_button("downloads")
        with col_b:
            download_lesson_txt_button("downloads")
        with col_c:
            st.download_button(
                "Presentacion .html",
                data=st.session_state.html.encode("utf-8"),
                file_name=st.session_state.last_download_name,
                mime="text/html",
                use_container_width=True,
                disabled=not bool(st.session_state.html.strip()),
            )


def render_plan_support_fields() -> dict:
    st.subheader("Campos de apoyo")
    col1, col2, col3 = st.columns(3)
    with col1:
        unit_number = st.text_input("Unidad", value="7")
    with col2:
        unit_name = st.text_input("Nombre de la unidad", value="")
    with col3:
        detail_level = st.selectbox("Nivel de detalle", ["Breve", "Normal", "Completo"], index=2)

    col4, col5 = st.columns(2)
    with col4:
        class_type = st.selectbox("Tipo de clase", ["Teorica", "Practica", "Teorico-practica", "Laboratorio", "Actividad en cuaderno"], index=2)
    with col5:
        activity_count = st.selectbox("Cantidad de actividades", [2, 3, 4, 5], index=1)

    st.markdown("**Incluir**")
    include_cols = st.columns(4)
    include_options = {
        "initial_activity": include_cols[0].checkbox("Actividad inicial", value=True),
        "theory": include_cols[1].checkbox("Desarrollo teorico", value=True),
        "notebook": include_cols[2].checkbox("Actividades en cuaderno", value=True),
        "computer": include_cols[3].checkbox("Actividad en computadora", value=True),
        "review_questions": include_cols[0].checkbox("Preguntas de repaso", value=True),
        "closing": include_cols[1].checkbox("Cierre", value=True),
        "learned_today": include_cols[2].checkbox("Que aprendimos hoy", value=True),
    }

    support = {
        "unit_number": unit_number,
        "unit_name": unit_name,
        "detail_level": detail_level,
        "class_type": class_type,
        "activity_count": int(activity_count),
        "include_options": include_options,
    }
    st.session_state.last_plan_support = support
    return support


def build_generated_lesson_from_plan(config: dict) -> None:
    plan_text = st.session_state.plan_text
    if not plan_text.strip():
        st.warning("Pegue una planificacion breve antes de generar la clase.")
        return

    detected = parse_lesson_plan(plan_text)
    unit_name = config.get("unit_name") or detected.get("topic") or "Unidad"
    if config.get("ollama_available"):
        with st.spinner("Generando clase con IA local..."):
            lesson = generate_lesson_from_plan(
                plan_text=plan_text,
                grade=config.get("grade", "Primer grado"),
                unit_number=str(config.get("unit_number", "")),
                unit_name=unit_name,
                subject=config.get("subject", "Informatica"),
                detail_level=config.get("detail_level", "Normal"),
                include_options=config.get("include_options", default_include_options()),
                class_type=config.get("class_type", "Teorico-practica"),
                activity_count=int(config.get("activity_count", 3)),
                model=config.get("model") or None,
            )
        st.session_state.lesson_generation_source = "Clase generada con IA local/Ollama."
    else:
        st.warning("Ollama no esta disponible. Se generara una clase basica por reglas.")
        lesson = generate_lesson_from_plan_rules(
            plan_text=plan_text,
            grade=config.get("grade", "Primer grado"),
            unit_number=str(config.get("unit_number", "")),
            unit_name=unit_name,
            subject=config.get("subject", "Informatica"),
            detail_level=config.get("detail_level", "Normal"),
            class_type=config.get("class_type", "Teorico-practica"),
            activity_count=int(config.get("activity_count", 3)),
            include_options=config.get("include_options", default_include_options()),
        )
        st.session_state.lesson_generation_source = "Clase generada por reglas. Para mayor calidad active Ollama."

    raw_warnings = validate_lesson_content(lesson)
    lesson = clean_lesson_markdown(lesson)
    warnings = validate_lesson_content(lesson)
    st.session_state.generated_lesson_markdown = lesson
    st.session_state.lesson_editor_text = lesson
    st.session_state.lesson_ready_for_presentation = True
    st.session_state.presentation_source_markdown = ""
    st.session_state.lesson_content = lesson
    st.session_state.lesson_quality_warnings = warnings
    st.session_state.lesson_repair_status = (
        "Se detectaron frases genericas. Se intento corregir automaticamente."
        if raw_warnings and raw_warnings != warnings
        else ""
    )
    st.success("Clase desarrollada generada. Revise y edite el contenido antes de crear la presentacion.")
    if raw_warnings and raw_warnings != warnings:
        st.warning("Se detectaron frases genericas. Se intento corregir automaticamente.")
    if warnings:
        st.warning("Revisa el contenido antes de generar la presentacion.")
        for warning in warnings[:5]:
            st.caption(f"- {warning}")


def use_generated_lesson_for_presentation(config: dict, filename_input: str = "presentacion_generada") -> None:
    lesson = clean_lesson_markdown(get_current_lesson_text())
    if not lesson.strip():
        st.warning("Primero genere o escriba la clase desarrollada.")
        return
    warnings = validate_lesson_content(lesson)
    st.session_state.lesson_quality_warnings = warnings
    if warnings:
        st.warning("Revisa el contenido antes de generar la presentacion.")
        for warning in warnings[:5]:
            st.caption(f"- {warning}")
        return
    st.session_state.presentation_source_markdown = lesson
    st.session_state.lesson_content = lesson
    generate_rule_based_presentation(lesson, filename_input, config)
    st.success("La clase editada se uso para generar la presentacion.")


def improve_current_lesson_content(config: dict) -> None:
    lesson = get_current_lesson_text()
    if not lesson.strip():
        st.warning("Primero genere o escriba la clase desarrollada.")
        return

    before_warnings = validate_lesson_content(lesson)
    if before_warnings:
        st.warning("Se detectaron frases genericas. Se intento corregir automaticamente.")

    if config.get("ollama_available"):
        with st.spinner("Mejorando contenido de la clase con IA local..."):
            repaired = repair_generic_lesson(
                markdown_text=lesson,
                original_plan=st.session_state.get("plan_text", ""),
                config=config,
                model=config.get("model") or None,
            )
        source_message = "Contenido de la clase mejorado con IA local/Ollama."
    else:
        st.info("IA local no disponible. Se generara una presentacion automatica con plantillas.")
        repaired = clean_lesson_markdown(lesson)
        source_message = "Contenido revisado por reglas. Active Ollama para una mejora pedagogica mayor."

    after_warnings = validate_lesson_content(repaired)
    st.session_state.generated_lesson_markdown = repaired
    st.session_state.pending_lesson_editor_text = repaired
    st.session_state.presentation_source_markdown = ""
    st.session_state.lesson_quality_warnings = after_warnings
    st.session_state.lesson_repair_status = source_message
    st.rerun()


def apply_pending_lesson_editor_text() -> None:
    pending = st.session_state.get("pending_lesson_editor_text")
    if pending is not None:
        st.session_state.lesson_editor_text = str(pending)
        st.session_state.pending_lesson_editor_text = None


def render_lesson_quality_messages() -> None:
    status = st.session_state.get("lesson_repair_status", "")
    if status:
        st.info(status)
    warnings = st.session_state.get("lesson_quality_warnings", [])
    if warnings:
        st.warning("Revisa el contenido antes de generar la presentacion.")
        for warning in warnings[:5]:
            st.caption(f"- {warning}")


def generate_rule_based_presentation(content: str, filename_input: str, config: dict) -> None:
    if not content.strip():
        st.warning("Pegue contenido educativo antes de generar la presentacion.")
        return

    slides = parse_markdown_to_sections(content)
    slides = apply_generation_options(slides, config)
    write_generation_state(
        slides=slides,
        original_content=content,
        filename_input=filename_input,
        config=config,
        mode="Modo automatico por reglas",
    )

    if not config["ollama_available"]:
        st.info("Modo IA no disponible. Se usara generacion automatica por reglas.")


def improve_current_presentation(content: str, filename_input: str, config: dict) -> None:
    slides = st.session_state.get("slides", [])
    if not slides:
        st.warning("Primero genere una presentacion automatica por reglas.")
        return
    if not config["ollama_available"]:
        st.info("Modo IA no disponible. Se usara generacion automatica por reglas.")
        return

    with st.spinner("Mejorando presentacion con IA local..."):
        improved_slides = improve_slides_with_ai(
            slides=slides,
            original_content=content or st.session_state.get("last_original_content", ""),
            grade=config["grade"],
            subject=config["subject"],
            style=config["style"],
            model=config["model"] or None,
            notes=config["add_notes"],
        )

    improved_slides = apply_generation_options(improved_slides, config)
    write_generation_state(
        slides=improved_slides,
        original_content=content,
        filename_input=filename_input,
        config=config,
        mode="Presentacion mejorada con IA local",
    )
    st.success("Presentacion mejorada con IA local.")


def write_generation_state(
    slides: list[dict],
    original_content: str,
    filename_input: str,
    config: dict,
    mode: str,
) -> None:
    title = slides[0]["title"] if slides else "Presentacion educativa"
    html = generate_presentation_html(
        slides=slides,
        config={**config, "title": title},
        grade=config.get("grade"),
        subject=config.get("subject"),
        visual_style=config.get("visual_style") or config.get("style"),
        visual_quality=config.get("visual_quality"),
        decorative_visuals=config.get("decorative_visuals"),
        text_size=config.get("text_size"),
        presentation_format=config.get("presentation_format") or config.get("format"),
        title=title,
    )
    clean_text = clean_markdown_text(original_content)
    teacher_guide = slides_to_teacher_guide(slides, title) if config["add_notes"] else ""
    download_name = build_download_name(filename_input, title)

    st.session_state.slides = slides
    st.session_state.html = html
    st.session_state.clean_text = clean_text
    st.session_state.teacher_guide = teacher_guide
    st.session_state.last_download_name = download_name
    st.session_state.generation_mode = mode
    st.session_state.last_config = config
    st.session_state.applied_config_hash = build_config_hash(original_content, config)
    st.session_state.last_original_content = original_content

    if config["save_history"]:
        data = {"config": config, "mode": mode, "slides": slides}
        folder = save_generation_history(download_name, html, data)
        st.success(f"Historial guardado en exports/{folder.name}")


def apply_generation_options(slides: list[dict], config: dict) -> list[dict]:
    filtered = list(slides)
    if not config["generate_cover"]:
        filtered = [slide for slide in filtered if slide.get("type") != "cover"]
    if not config["add_activities"]:
        filtered = [slide for slide in filtered if slide.get("type") != "activity"]
    if config["generate_closing"] and not any(slide.get("type") == "closing" for slide in filtered):
        filtered.append(
            {
                "type": "closing",
                "title": "Cierre",
                "subtitle": "Recordemos lo aprendido",
                "content": "Hoy aprendimos ideas importantes. Comparta una respuesta, un ejemplo o una duda antes de terminar.",
                "bullets": ["Que aprendi?", "Que puedo practicar?", "Donde lo puedo usar?"],
                "visual_hint": "educacion",
                "teacher_notes": "",
            }
        )
    return filtered


def render_results(config: dict, content: str, filename_input: str) -> None:
    slides = st.session_state.get("slides", [])
    html = st.session_state.get("html", "")
    if not slides or not html:
        st.info("Aun no hay presentacion. Genere una desde una clase desarrollada o desde la clase creada por planificacion.")
        return

    st.subheader("Resultado")
    metric_cols = st.columns(4)
    metric_cols[0].metric("Diapositivas", len(slides))
    metric_cols[1].metric("Tipo inicial", str(slides[0].get("type", "content")).title())
    metric_cols[2].metric("Modo", st.session_state.generation_mode)
    metric_cols[3].metric("Estado de IA", config["ai_status"])

    current_hash = build_config_hash(content or st.session_state.get("last_original_content", ""), config)
    design_needs_update = current_hash != st.session_state.get("applied_config_hash", "")

    st.markdown(
        "**Diseno actual aplicado:** "
        f"Grado: `{st.session_state.last_config.get('grade', config['grade'])}` · "
        f"Estilo: `{st.session_state.last_config.get('visual_style', st.session_state.last_config.get('style', config['style']))}` · "
        f"Calidad: `{st.session_state.last_config.get('visual_quality', config['visual_quality'])}` · "
        f"Visuales decorativos: `Desactivados` · "
        f"Tamano: `{st.session_state.last_config.get('text_size', config['text_size'])}` · "
        f"Formato: `{st.session_state.last_config.get('presentation_format', st.session_state.last_config.get('format', config['format']))}`"
    )
    st.caption(
        "Configuracion seleccionada ahora: "
        f"{config['grade']} · {config['style']} · {config['visual_quality']} · sin ilustraciones decorativas · {config['text_size']} · {config['format']}"
    )

    if design_needs_update:
        st.warning("Cambiaste opciones visuales. Aplica los cambios para actualizar la vista previa y la descarga.")

    if st.button("Aplicar cambios de diseno", use_container_width=True, key=f"apply_design_{filename_input}"):
        write_generation_state(
            slides=slides,
            original_content=content or st.session_state.get("last_original_content", ""),
            filename_input=filename_input,
            config=config,
            mode=st.session_state.generation_mode,
        )
        st.rerun()

    if config["ollama_available"]:
        if st.button("Mejorar presentacion con IA local", type="secondary", use_container_width=True, key=f"improve_{filename_input}"):
            improve_current_presentation(content, filename_input, config)
            st.rerun()
    else:
        st.info("Modo IA no disponible. Se usara generacion automatica por reglas.")

    with st.expander("Diapositivas detectadas", expanded=True):
        for index, slide in enumerate(slides, start=1):
            st.write(f"{index}. **{slide.get('title', 'Sin titulo')}** · {slide.get('type', 'content')}")

    st.subheader("Vista previa HTML")
    components.html(html, height=720, scrolling=True)

    download_cols = st.columns(4)
    with download_cols[0]:
        st.download_button(
            "Descargar HTML",
            data=html.encode("utf-8"),
            file_name=st.session_state.last_download_name,
            mime="text/html",
            use_container_width=True,
        )
    with download_cols[1]:
        st.download_button(
            "Descargar contenido .txt",
            data=st.session_state.clean_text.encode("utf-8"),
            file_name="contenido_limpio.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with download_cols[2]:
        st.download_button(
            "Descargar estructura .json",
            data=json.dumps(slides, ensure_ascii=False, indent=2).encode("utf-8"),
            file_name="estructura_presentacion.json",
            mime="application/json",
            use_container_width=True,
        )
    with download_cols[3]:
        guide = st.session_state.get("teacher_guide", "")
        st.download_button(
            "Descargar guia .md",
            data=(guide or "# Guia del docente\n\nActive las notas del docente para generar una guia detallada.\n").encode("utf-8"),
            file_name="guia_docente.md",
            mime="text/markdown",
            use_container_width=True,
        )

    with st.expander("Mostrar contenido estructurado JSON"):
        st.json(slides)


def download_lesson_md_button(key_suffix: str) -> None:
    lesson_text = get_current_lesson_text()
    st.download_button(
        "Descargar clase .md",
        data=lesson_text.encode("utf-8"),
        file_name="clase_desarrollada.md",
        mime="text/markdown",
        use_container_width=True,
        disabled=not bool(lesson_text.strip()),
        key=f"download_lesson_md_{key_suffix}",
    )


def download_lesson_txt_button(key_suffix: str) -> None:
    lesson_text = get_current_lesson_text()
    st.download_button(
        "Descargar clase .txt",
        data=lesson_text.encode("utf-8"),
        file_name="clase_desarrollada.txt",
        mime="text/plain",
        use_container_width=True,
        disabled=not bool(lesson_text.strip()),
        key=f"download_lesson_txt_{key_suffix}",
    )


def get_current_lesson_text() -> str:
    return str(st.session_state.get("lesson_editor_text") or st.session_state.get("generated_lesson_markdown") or "")


def clear_plan_flow_state() -> None:
    st.session_state.plan_text = ""
    st.session_state.generated_lesson_markdown = ""
    st.session_state.lesson_editor_text = ""
    st.session_state.pending_lesson_editor_text = None
    st.session_state.lesson_quality_warnings = []
    st.session_state.lesson_repair_status = ""
    st.session_state.lesson_generation_source = ""
    st.session_state.lesson_ready_for_presentation = False
    st.session_state.presentation_source_markdown = ""
    clear_presentation_state(keep_lesson=True)


def clear_presentation_state(keep_lesson: bool = False) -> None:
    if not keep_lesson:
        st.session_state.lesson_content = ""
    st.session_state.slides = []
    st.session_state.html = ""
    st.session_state.clean_text = ""
    st.session_state.teacher_guide = ""
    st.session_state.generation_mode = "Modo automatico por reglas"
    st.session_state.applied_config_hash = ""


def resolve_grade_config(content: str, config: dict) -> dict:
    detected_grade = detect_grade_from_content(content)
    if not detected_grade or detected_grade == config["grade"]:
        return config

    st.warning(f"El contenido parece ser de {detected_grade}, pero seleccionaste {config['grade']}.")
    choice = st.radio(
        "Que grado deseas usar para el diseno?",
        ["Usar grado detectado del contenido", "Usar grado seleccionado manualmente"],
        horizontal=True,
    )
    if choice == "Usar grado detectado del contenido":
        profile = normalize_grade(detected_grade)
        return {**config, "grade": detected_grade, "grade_profile": profile, "level_group": profile["level_group"], "grade_source": "detected"}
    return {**config, "grade_source": "manual", "detected_grade": detected_grade}


def detect_grade_from_content(content: str) -> str:
    if not content.strip():
        return ""
    metadata = extract_metadata(content)
    text = _plain_text(" ".join([metadata.get("grade", ""), metadata.get("main_title", ""), content[:600]]))
    for needle, grade in sorted(GRADE_ALIASES.items(), key=lambda item: len(item[0]), reverse=True):
        if needle in text:
            return grade
    return ""


def _plain_text(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", str(value))
    return "".join(char for char in normalized if not unicodedata.combining(char)).lower()


def build_config_hash(content: str, config: dict) -> str:
    relevant = {
        "content": content,
        "grade": config.get("grade"),
        "subject": config.get("subject"),
        "visual_style": config.get("visual_style") or config.get("style"),
        "visual_quality": config.get("visual_quality"),
        "decorative_visuals": config.get("decorative_visuals"),
        "text_size": config.get("text_size"),
        "presentation_format": config.get("presentation_format") or config.get("format"),
        "add_icons": config.get("add_icons"),
    }
    payload = json.dumps(relevant, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


if __name__ == "__main__":
    main()
