"""Prompts used by EduSlides AI."""

from __future__ import annotations

from typing import Dict

from utils import normalize_grade


def build_lesson_generation_prompt(
    plan_text: str,
    grade: str,
    unit_number: str,
    unit_name: str,
    subject: str,
    detail_level: str,
    class_type: str,
    activity_count: int,
    include_options: Dict[str, bool],
) -> str:
    """Build a strict prompt for local Ollama lesson generation."""
    included = ", ".join(key for key, enabled in include_options.items() if enabled)
    grade_profile = normalize_grade(grade)
    grade_rules = _grade_prompt_rules(grade_profile)
    return f"""
Actua como docente experto y redactor de contenido educativo.
A partir de la planificacion breve, escribe una clase desarrollada en espanol,
lista para copiar, ensenar, entregar al estudiante y convertir en presentacion educativa.

Genera contenido real de clase, no una planificacion.
No uses OpenAI API. No uses internet. Genera la clase completa, no sugerencias.

Datos:
- Grado: {grade}
- Grupo educativo: {grade_profile['level_group']}
- Complejidad esperada: {grade_profile['complexity']}
- Rango de edad aproximado: {grade_profile['age_range']}
- Densidad de texto: {grade_profile['text_density']}
- Unidad: {unit_number}
- Nombre de la unidad: {unit_name}
- Asignatura: {subject}
- Nivel de detalle: {detail_level}
- Tipo de clase: {class_type}
- Cantidad de actividades esperada: {activity_count}
- Secciones a incluir: {included}

Planificacion breve:
{plan_text}

Formato obligatorio:

# [GRADO]

# UNIDAD [NUMERO]: [NOMBRE DE LA UNIDAD]

## Tema: [Tema de la clase]

### Actividad inicial

...

---

## [Concepto principal 1]

...

---

## [Concepto principal 2]

...

---

## Actividades en el cuaderno

### 1. Responde.

**Pregunta 1**

---

**Pregunta 2**

---

### 2. Completa.

1. __________________________
2. __________________________
3. __________________________

---

### 3. Dibuja / Escribe / Relaciona

...

---

## Actividad en la computadora

1. Paso 1
2. Paso 2
3. Paso 3

---

## ¿Que aprendimos hoy?

...

Reglas:
- Mantener formato Markdown.
- Usar separadores --- entre secciones.
- Escribir contenido educativo completo debajo de cada titulo.
- Cada encabezado en forma de pregunta debe ser respondido directamente.
- Si el encabezado pregunta "¿Que es...?", escribir definicion real, importancia y ejemplo concreto.
- Si el titulo es "Ideas importantes", escribir ideas importantes reales.
- Si el titulo es "Ejemplos", escribir ejemplos reales relacionados con el tema.
- Si el titulo es "Actividad inicial", escribir instrucciones concretas para hacer la actividad.
- Si el titulo es "Que aprendimos hoy", escribir un cierre real de aprendizaje.
- En actividades del cuaderno si puedes dejar preguntas para que el estudiante responda.
- No responder solo con sugerencias.
- No decir "podrias".
- No escribir frases de planificacion como "se explicara", "se hablara", "se realizara", "se comentara", "se trabajara", "el docente explicara", "los estudiantes identificaran" o "para que los estudiantes comprendan".
- No escribir "[tema] es el tema principal de la clase".
- No escribir "es un contenido que podemos comprender".
- No escribir "en esta clase estudiamos".
- No escribir "para comprender su importancia".
- No escribir "se relacionara con situaciones de la vida diaria".
- No escribir "recordamos las ideas principales".
- No dejar secciones vacias o genericas.
- No saturar de texto.
- Mantener actividades practicas.
- Si hay dos fechas o mas, unirlas en una clase coherente con parte teorica/cuaderno y parte practica/laboratorio.
- Si la planificacion menciona computadora, navegador, buscar informacion o laboratorio, incluir actividad en computadora.
- Adaptar lenguaje al grado seleccionado.
- Reglas de adaptacion por nivel:
{grade_rules}
""".strip()


def build_lesson_rewrite_prompt(previous_answer: str, plan_text: str, grade: str, subject: str) -> str:
    """Build a stricter prompt when Ollama returns planning-like text."""
    grade_profile = normalize_grade(grade)
    return f"""
La respuesta anterior parece una planificacion. Reescribela como contenido de clase completo.

Reglas obligatorias:
- Responde directamente cada pregunta de contenido.
- Elimina frases como "se explicara", "se realizara", "los estudiantes identificaran", "el docente explicara", "es un contenido que podemos comprender", "en esta clase estudiamos" y "tema principal de la clase".
- Debajo de cada titulo debe ir contenido real.
- Las preguntas sin respuesta solo pueden quedar dentro de "Actividades en el cuaderno".
- Las secciones "Ideas importantes" y "Ejemplos" deben tener listas concretas.
- Mantener Markdown con separadores ---.

Grado: {grade}
Grupo educativo: {grade_profile['level_group']}
Asignatura: {subject}

Adaptacion por nivel:
{_grade_prompt_rules(grade_profile)}

Planificacion original:
{plan_text}

Respuesta anterior a corregir:
{previous_answer}
""".strip()


def build_lesson_repair_prompt(markdown_text: str, original_plan: str, grade: str, subject: str) -> str:
    """Build a repair prompt for lessons that contain generic filler."""
    grade_profile = normalize_grade(grade)
    return f"""
La clase generada contiene frases genericas o de planificacion.
Debes corregirla y devolver una clase completa en Markdown, lista para enseñar y convertir en presentacion.

No uses internet. No uses OpenAI API. No expliques el proceso. Devuelve solo el Markdown final.

Frases prohibidas:
- es un contenido que podemos comprender
- en esta clase estudiamos
- se explicara
- se realizara
- se trabajara
- el docente explicara
- los estudiantes identificaran
- tema principal de la clase
- para comprender su importancia
- relacionar con la vida diaria
- recordamos las ideas principales

Reglas de reparacion:
- Cada titulo con pregunta de contenido debe quedar respondido directamente.
- Las preguntas sin respuesta solo pueden estar dentro de actividades, repaso o evaluacion.
- Reemplaza texto generico por definiciones, importancia, normas, ejemplos y actividades reales.
- Divide contenido saturado en secciones breves.
- Mantener separadores --- entre secciones.
- Adaptar lenguaje al grado.
- Si el tema es ciudadania digital, incluir definicion, importancia, normas de comportamiento digital, ejemplos, actividades y cierre.
- Si el tema es informatica, usar ejemplos de computadora, teclado, mouse, monitor, navegador, Paint o programas cuando corresponda.

Grado: {grade}
Grupo educativo: {grade_profile['level_group']}
Asignatura: {subject}

Adaptacion por nivel:
{_grade_prompt_rules(grade_profile)}

Planificacion original:
{original_plan}

Clase a reparar:
{markdown_text}
""".strip()


def _grade_prompt_rules(grade_profile: Dict[str, str]) -> str:
    group = grade_profile.get("level_group", "primer_ciclo")
    if group == "primer_ciclo":
        return (
            "- Usar lenguaje muy sencillo.\n"
            "- Escribir explicaciones cortas.\n"
            "- Usar ejemplos cotidianos y concretos.\n"
            "- Proponer actividades de completar, responder, dibujar y colorear."
        )
    if group == "segundo_ciclo":
        return (
            "- Usar explicaciones claras con mas ejemplos.\n"
            "- Incluir vocabulario escolar accesible.\n"
            "- Proponer actividades de relacion, completar, responder y practica guiada."
        )
    if group == "tercer_ciclo":
        return (
            "- Usar lenguaje mas formal.\n"
            "- Desarrollar conceptos con causas, consecuencias y aplicaciones.\n"
            "- Proponer actividades de analisis, ejemplos, investigacion breve y aplicacion."
        )
    return (
        "- Usar lenguaje tecnico moderado.\n"
        "- Escribir explicaciones mas completas y estructuradas.\n"
        "- Proponer actividades de analisis, casos practicos, investigacion, laboratorio y reflexion."
    )
