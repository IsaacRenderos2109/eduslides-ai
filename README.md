# EduSlides AI

EduSlides AI es una aplicación en Python con Streamlit para generar diapositivas educativas en formato HTML a partir de contenido Markdown o texto estructurado.

Está pensada para docentes de parvularia, primaria y bachillerato que necesitan preparar materiales visuales de clase de forma rápida, sin depender obligatoriamente de internet ni de APIs de pago.

EduSlides AI funciona en modo híbrido:

- **Modo automático sin IA:** siempre disponible, sin internet y sin Ollama. Usa reglas, plantillas, CSS, JavaScript, emojis, tarjetas y fondos generados por código.
- **Modo IA local con Ollama:** opcional. Si Ollama está instalado y activo, permite mejorar la presentación generada por reglas. No usa OpenAI API.

## Capturas pendientes

Las capturas se pueden agregar cuando la app esté ejecutándose con contenido real de clase.

## Funciones principales

- Pegar contenido educativo propio.
- Seleccionar grado, asignatura, estilo visual, tamaño de texto y formato.
- Seleccionar calidad visual: Básica, Bonita o Premium educativa.
- Detectar títulos, temas, listas, preguntas, actividades y cierres.
- Generar una presentación HTML autocontenida.
- Previsualizar la presentación dentro de Streamlit.
- Descargar HTML, texto limpio, estructura JSON y guía del docente.
- Usar diseños offline con HTML, CSS, Unicode y JavaScript embebido.
- Cambiar realmente el diseño del HTML según el panel lateral.
- Usar Ollama de forma opcional si está disponible.
- Crear una carpeta release limpia para compartir.
- Preparar wheels locales en `vendor/wheels` para instalación offline.
- Generar clases desde planificaciones breves usando una base local de conceptos educativos.
- Detectar y reparar frases genéricas antes de crear la presentación.

## Tecnologías usadas

- Python
- Streamlit
- Jinja2
- Markdown parsing por reglas
- HTML, CSS y JavaScript embebidos
- Requests
- python-dotenv
- Ollama opcional para IA local

No se usa OpenAI API.

## Requisitos

- Python 3.10 o superior recomendado.
- Navegador moderno: Chrome, Edge o Firefox.
- Ollama opcional si desea usar IA local.

## Instalación

Desde la carpeta del proyecto:

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

También puede ejecutar:

```bat
run_app.bat
```

Ese script crea el entorno virtual si no existe, instala dependencias y abre la app.

## Cómo ejecutar

```bat
streamlit run app.py
```

## Cómo generar una presentación

1. Abra la app.
2. Pegue su contenido de clase en el área de texto.
3. Seleccione grado, asignatura y estilo visual.
4. Ajuste las opciones de portada, cierre, actividades, notas e IA.
5. Presione **Generar presentación automática**.
6. Revise la vista previa.
7. Si Ollama está disponible, puede presionar **Mejorar presentación con IA local**.
8. Si cambia estilo, calidad, grado, tamaño o formato después de generar, presione **Aplicar cambios de diseño** para actualizar la vista previa y el HTML descargable.

La app no carga contenido de ejemplo automáticamente. El botón **Cargar ejemplo de prueba** es opcional.

## Flujo híbrido

El flujo recomendado es:

1. El usuario pega contenido.
2. EduSlides AI genera una primera versión usando reglas.
3. Si Ollama está disponible, aparece el botón **Mejorar presentación con IA local**.
4. Al presionar el botón, Ollama puede reorganizar contenido, resumir texto largo, adaptar lenguaje al grado, sugerir títulos, generar notas docentes y dividir diapositivas saturadas.
5. Después de mejorar, la app vuelve a mostrar vista previa y permite descargar el HTML.

Si Ollama no está disponible, la app muestra:

```text
Modo IA no disponible. Se usará generación automática por reglas.
IA local no disponible. Se generará una presentación automática con plantillas.
```

La calidad visual no depende de Ollama. Las plantillas HTML, CSS, JavaScript y controles funcionan en ambos modos.

## Cómo descargar HTML

1. Escriba un nombre de archivo.
2. Presione **Descargar HTML**.
3. Abra el archivo descargado con doble clic en su navegador.

El HTML funciona sin Streamlit y no depende de CDN ni imágenes externas.

El HTML generado es completamente autónomo:

- CSS embebido.
- JavaScript embebido.
- Sin CDN.
- Sin imágenes externas.
- Sin fuentes externas.
- Abre con doble clic sin internet.

## Temas visuales

EduSlides AI incluye cinco temas que modifican colores, fondos, tarjetas, bordes, sombras, botones, portada y actividades:

- **Infantil colorido:** colores vivos, fondos suaves, letras grandes y tarjetas claras. Recomendado para parvularia y primeros grados.
- **Tecnología educativa:** estilo de app educativa con líneas, ventanas, monitor, mouse, teclado, Paint y colores azul/cian/morado. Recomendado para informática.
- **Formal escolar:** diseño limpio e institucional con alta legibilidad. Recomendado para grados mayores.
- **Pizarra creativa:** apariencia de pizarra, tarjetas tipo papel y actividades destacadas.
- **Minimalista moderno:** composición limpia, elegante, con menos decoración.

## Niveles educativos disponibles

El selector de grado incluye:

- Primer grado
- Segundo grado
- Tercer grado
- Cuarto grado
- Quinto grado
- Sexto grado
- Séptimo grado
- Octavo grado
- Noveno grado
- Primer año de bachillerato
- Segundo año de bachillerato
- Tercer año de bachillerato
- Bachillerato general

También se mantiene `Bachillerato` como opción general.

EduSlides AI normaliza el grado seleccionado y adapta contenido y diseño por grupo:

- **Primer ciclo:** lenguaje muy sencillo, explicaciones cortas, actividades de responder, completar, dibujar y colorear; texto grande y tarjetas amplias.
- **Segundo ciclo:** explicaciones claras, más ejemplos, práctica guiada y diseño escolar equilibrado.
- **Tercer ciclo:** lenguaje más formal, análisis, investigación breve y aplicación; diseño más limpio y menos infantil.
- **Bachillerato:** lenguaje técnico moderado, casos prácticos, investigación, laboratorio y reflexión; diseño más formal y estructurado.

Si el contenido pegado menciona otro grado, la app muestra una advertencia y permite usar el grado detectado o mantener el grado seleccionado.

## Calidad visual

La opción **Calidad visual** cambia el HTML generado:

- **Básica:** diseño simple, menos decoración y CSS ligero.
- **Bonita:** tarjetas, colores agradables, íconos y mejor espaciado.
- **Premium educativa:** portada más elaborada, fondos suaves, animaciones, layouts por tipo de diapositiva, actividades destacadas y cierre más atractivo.

La calidad visual no depende de Ollama. Funciona en modo automático por reglas.

## Aplicar cambios de diseño

La vista previa y la descarga usan el mismo HTML guardado en la sesión. Si cambia una preferencia visual después de generar, la app calcula un hash de configuración y avisa que hay cambios pendientes.

Presione **Aplicar cambios de diseño** para regenerar:

- Vista previa.
- HTML descargable.
- Nombre y metadatos de configuración activa.

Debajo de los resultados se muestra el diseño actual aplicado: grado, estilo, calidad, tamaño y formato.

## Uso con IA local/Ollama

Instale y ejecute Ollama si desea mejoras con IA local. Puede configurar:

```env
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1
```

Copie `.env.example` como `.env` si necesita personalizar esos valores.

Modelos recomendados para Ollama:

- `llama3.1`: buen equilibrio para redacción educativa general.
- `qwen2.5`: buen rendimiento para instrucciones y reescritura.
- `mistral`: alternativa liviana para equipos con menos recursos.

Ejemplo:

```bat
ollama pull llama3.1
ollama serve
```

Con Ollama activo, la app puede:

- Adaptar lenguaje al grado.
- Sugerir mejor organizacion visual del contenido.
- Generar notas del docente.
- Ayudar a organizar la presentación.
- Resumir diapositivas largas.
- Sugerir mejores títulos.
- Dividir mejor el contenido.
- Proponer actividades.

Ollama no es obligatorio, pero mejora la calidad pedagógica de las diapositivas. Después de descargar un modelo local, no necesita internet para usar ese modelo.

## Modo sin IA

Si Ollama no está instalado o no está activo, EduSlides AI usa generación automática por reglas. No falla y no requiere internet.

## Release offline

Para preparar las dependencias offline, ejecute el script en una computadora con internet:

```bat
preparar_release_offline.bat
```

Ese script ejecuta:

```bat
pip download -r requirements.txt -d vendor/wheels
```

Luego puede crear la carpeta release:

```bat
crear_release.bat
```

La carpeta release incluye:

- Código fuente.
- `README.md`.
- `docs`.
- `templates`.
- `run_app.bat`.
- `requirements.txt`.
- `.env.example`.
- `vendor/wheels` cuando haya sido preparado.

Cuando `vendor/wheels` contiene wheels, `run_app.bat` instala dependencias sin internet usando:

```bat
pip install --no-index --find-links=vendor/wheels -r requirements.txt
```

## Estructura del proyecto

```text
eduslides_ai/
├── app.py
├── slide_parser.py
├── html_generator.py
├── visual_library.py
├── ai_assistant.py
├── utils.py
├── requirements.txt
├── README.md
├── .env.example
├── run_app.bat
├── crear_release.bat
├── preparar_release_offline.bat
├── templates/
│   ├── base_presentation.html
│   └── themes/
├── exports/
├── vendor/
│   └── wheels/
├── docs/
│   ├── manual_usuario.md
│   └── examples/
└── release/
```

## Ejemplo de contenido

```markdown
# PRIMER GRADO

# UNIDAD 6: DIBUJOS DIGITALES

## Tema: Dibujar figuras simples

### ¿Qué son las figuras simples?

Las figuras simples son formas básicas que podemos dibujar fácilmente.

---

### ¿Cuáles son algunas figuras simples?

* Círculo.
* Cuadrado.
* Triángulo.
```

Hay un ejemplo completo en:

```text
docs/examples/ejemplo_figuras_simples.md
```

## Crear carpeta release

Ejecute:

```bat
crear_release.bat
```

Se creará una carpeta `eduslides_ai_release` fuera del proyecto, sin `.venv`, `__pycache__`, `.git`, archivos temporales, logs ni `.env` real.

## Preguntas frecuentes

### ¿Necesita internet?

No. La app funciona en modo básico sin internet.

### ¿Necesita OpenAI API?

No. No usa OpenAI API obligatoriamente.

### ¿El HTML descargado necesita Streamlit?

No. El HTML se puede abrir directamente en el navegador.

### ¿Puedo usar mi propio contenido?

Sí. Esa es la idea principal: el docente pega su clase y genera la presentación.

## Errores comunes

### Streamlit no se reconoce como comando

Active el entorno virtual e instale dependencias:

```bat
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

### Ollama no responde

Verifique que Ollama esté instalado y ejecutándose. Si no lo está, la app seguirá funcionando por reglas.

### El contenido genera pocas diapositivas

Use separadores `---` entre secciones y títulos con `###` para indicar cada diapositiva.

## Generacion de clase desde planificacion breve

EduSlides AI ahora tiene dos usos principales:

1. Pegar una clase ya desarrollada y generar la presentacion.
2. Pegar una planificacion breve, generar una clase completa en Markdown, editarla y luego convertirla en presentacion.

Para crear una clase desde planificacion:

1. Seleccione **Crear clase desde planificacion breve**.
2. Pegue la planificacion corta del docente.
3. Seleccione grado, unidad, nombre de unidad, asignatura, nivel de detalle, tipo de clase y cantidad de actividades.
4. Presione **Generar clase con IA**.
5. Revise y edite la clase generada.
6. Si ve contenido genérico, presione **Mejorar contenido de la clase**.
7. Presione **Usar esta clase para presentacion** o **Generar presentacion desde clase editada**.
8. Descargue la clase y la presentacion.

Si Ollama esta activo, se usa IA local para desarrollar o mejorar la clase. Si Ollama no esta disponible, EduSlides AI muestra un aviso y genera una clase por reglas con una base local de conceptos.

La clase generada debe ser contenido docente desarrollado, no una planificacion narrada. EduSlides AI intenta evitar frases como `se explicara`, `se realizara`, `los estudiantes identificaran` o `el docente explicara`.

Tambien evita frases de relleno como `es un contenido que podemos comprender`, `en esta clase estudiamos`, `tema principal de la clase`, `para comprender su importancia` o `recordamos las ideas principales`.

Cuando un titulo es una pregunta de contenido, por ejemplo `## ¿Que es Internet?`, la app genera una respuesta directa con definicion y explicacion. Las preguntas sin responder se mantienen solo dentro de actividades del cuaderno, por ejemplo en `### 1. Responde.`.

Antes de guardar la clase generada, el sistema revisa el Markdown para detectar:

- Frases de planificacion.
- Frases genericas o de relleno.
- Secciones vacias o demasiado cortas.
- Preguntas de contenido sin respuesta.
- Secciones como `Ideas importantes` o `Ejemplos` sin contenido concreto.

Si Ollama devuelve una respuesta demasiado generica, EduSlides AI intenta regenerarla una vez con una instruccion mas estricta. En la pestaña **Clase generada**, el boton **Mejorar contenido de la clase** vuelve a revisar el editor y, si Ollama esta activo, repara la clase con IA local. Si Ollama no esta activo, la app conserva el flujo offline y aplica la limpieza por reglas.

La base local inicial incluye conceptos como Internet, Internet educativo, Navegador web, Buscador, Ciudadania digital, Seguridad digital, Contraseña, Datos personales, Paint, Figuras simples, Computadora, Teclado, Mouse, Monitor, Word, Excel, PowerPoint, Correo electronico, Redes sociales y Ciberseguridad basica.

## Diferencia entre clase y presentacion

**Clase:** contenido completo para cuaderno, explicacion docente y actividades. Se puede editar y descargar como `.md` o `.txt`.

**Presentacion:** version visual y resumida de la clase para proyectar. Se descarga como HTML autocontenido.

## Archivos descargables

- Clase desarrollada `.md`.
- Clase desarrollada `.txt`.
- Presentacion `.html`.
- Contenido limpio `.txt`.
- Estructura de diapositivas `.json`.
- Guia docente `.md`, si se generan notas.

## Modulos nuevos del flujo de planificacion

- `class_planner.py`: detecta fechas, clase, actividad, laboratorio, objetivo, inicio, desarrollo y cierre; tambien genera una clase por reglas.
- `prompt_manager.py`: construye el prompt para generar clases con Ollama.
- `ai_assistant.py`: usa Ollama para generar la clase y cae a reglas si Ollama no esta disponible.
- `lesson_quality.py`: limpia frases genericas, valida contenido desarrollado y advierte sobre secciones incompletas.

## Errores comunes del flujo de planificacion

### Ollama no disponible

La app genera una clase basica por reglas. Para mayor calidad pedagogica, active Ollama y descargue un modelo local.

### No se pudo generar clase

Revise que la planificacion incluya datos como `Clase:`, `Objetivo:`, `Inicio:`, `Desarrollo:` o `Cierre:`. Tambien puede completar los campos de apoyo.

### La respuesta de IA no tiene formato correcto

La app espera Markdown con titulos y separadores `---`. Si la respuesta de IA no cumple el formato, se usa el generador por reglas.

### Presentacion no cambia de diseno

Despues de cambiar grado, estilo, calidad visual, tamano o formato, presione **Aplicar cambios de diseno**.

### HTML no se descarga

Primero genere la presentacion. El boton de descarga usa el mismo HTML mostrado en la vista previa.

## Diseno enfocado en contenido

EduSlides AI no usa ilustraciones decorativas grandes dentro de las diapositivas generadas.

El diseno prioriza:

- Titulos, subtitulos y texto legible.
- Tarjetas amplias para ideas, actividades y preguntas.
- Fondos suaves, colores, badges y navegacion moderna.
- Mayor espacio util para el contenido de la clase.

La vista previa y el HTML descargado usan la misma plantilla, por lo que ambos mantienen el mismo diseno limpio y sin ilustraciones laterales de relleno.
