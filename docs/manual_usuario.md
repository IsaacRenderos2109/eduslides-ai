# Manual de usuario de EduSlides AI

EduSlides AI permite convertir contenido de clase en una presentación HTML lista para proyectar, descargar o imprimir.

## 1. Abrir la app

Abra una terminal dentro de la carpeta del proyecto y ejecute:

```bat
streamlit run app.py
```

En Windows también puede usar:

```bat
run_app.bat
```

## 2. Pegar contenido

Pegue su contenido en el área grande que dice:

> Pegue aquí el contenido de la clase para generar la presentación.

La app inicia limpia. El ejemplo de prueba solo se carga si presiona el botón **Cargar ejemplo de prueba**.

## 3. Seleccionar grado

En la barra lateral seleccione el grado o nivel educativo:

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

Tambien puede usar Parvularia o Bachillerato como opciones generales.

La app adapta el lenguaje y el diseno segun el nivel:

- Primer ciclo: lenguaje sencillo, texto grande y actividades cortas.
- Segundo ciclo: explicaciones claras, ejemplos y practica guiada.
- Tercer ciclo: lenguaje mas formal, analisis e investigacion breve.
- Bachillerato: lenguaje tecnico moderado, casos practicos, laboratorio y reflexion.

Si el contenido pegado menciona otro grado, EduSlides AI muestra una advertencia y permite usar el grado detectado o mantener el grado seleccionado.

## 4. Seleccionar estilo

Elija un estilo visual según la clase:

- Infantil colorido
- Tecnología educativa
- Formal escolar
- Pizarra creativa
- Minimalista moderno

También puede elegir **Calidad visual**:

- Básica
- Bonita
- Premium educativa

Premium educativa usa portadas mas elaboradas, fondos suaves, tarjetas modernas y layouts distintos por tipo de diapositiva.

## 5. Generar presentación

Presione **Generar presentación automática**. El sistema detectará títulos, subtítulos, listas, preguntas, actividades, separadores y cierres usando reglas.

Si Ollama esta disponible, despues de generar la primera version aparecera el boton **Mejorar presentacion con IA local**. Ese boton puede mejorar organizacion, lenguaje, titulos, notas docentes y division de diapositivas.

Si Ollama no está disponible, la app seguirá funcionando y mostrará:

```text
IA local no disponible. Se generará una presentación automática con plantillas.
```

## 6. Revisar vista previa

Revise:

- Número de diapositivas generadas.
- Lista de diapositivas detectadas.
- Vista previa HTML incrustada dentro de Streamlit.
- Estructura JSON opcional.
- Diseño actual aplicado: grado, estilo, calidad, tamaño y formato.

Si cambia grado, estilo, calidad visual, tamaño de texto o formato después de generar, presione **Aplicar cambios de diseño**. Esto actualiza la vista previa y también el HTML que se descargará.

## 7. Descargar HTML

Escriba un nombre para el archivo, por ejemplo:

```text
primer_grado_dibujos_digitales_figuras_simples
```

Luego presione **Descargar HTML**.

## 8. Abrir HTML en navegador

Abra el archivo descargado con doble clic. Funciona sin Streamlit y no necesita internet.

## 9. Usar botones anterior/siguiente

La presentación incluye botones para avanzar y retroceder.

## 10. Usar flechas del teclado

También puede usar:

- Flecha derecha para avanzar.
- Flecha izquierda para retroceder.
- Inicio para volver a la primera diapositiva.
- Fin para ir a la última diapositiva.

## 11. Imprimir o proyectar

Use el botón de impresión del HTML o la opción de imprimir del navegador. Para proyectar, use el botón de pantalla completa.

## Uso con Ollama

Si Ollama esta instalado y activo, EduSlides AI puede mejorar texto, organizar mejor el contenido y generar notas del docente.

Si Ollama no está disponible, la app mostrará el mensaje:

```text
Modo IA no disponible. Se usará generación automática por reglas.
```

El programa seguirá funcionando normalmente.

## Crear clase desde planificacion breve

EduSlides AI permite crear una clase completa antes de generar la presentacion.

1. Seleccione **Crear clase desde planificacion breve** en el modo de trabajo.
2. Abra la pestana **Planificacion**.
3. Pegue la planificacion corta del docente.
4. Complete los campos de apoyo: unidad, nombre de unidad, nivel de detalle, tipo de clase y cantidad de actividades.
5. Marque las secciones que desea incluir.
6. Presione **Generar clase con IA**.

Si Ollama esta activo, la clase se desarrolla con IA local. Si Ollama no esta disponible, la app genera una clase basica por reglas y muestra un aviso.

## Editar clase generada

1. Abra la pestana **Clase generada**.
2. Revise el texto en el editor.
3. Agregue, corrija o elimine contenido segun su clase.
4. Descargue la clase como `.md` o `.txt` si desea guardar el contenido completo.

## Convertir clase en presentacion

1. Despues de editar la clase, presione **Usar esta clase para presentacion**.
2. Tambien puede ir a la pestana **Presentacion** y presionar **Generar presentacion desde clase editada**.
3. La app usara el Markdown editado para detectar titulos, conceptos, actividades, preguntas y cierre.
4. Revise la vista previa HTML.
5. Si cambia estilo, calidad visual, grado, tamano o formato, presione **Aplicar cambios de diseno**.

## Descargar archivos del flujo de planificacion

En la pestana **Descargas** puede obtener:

- Clase desarrollada `.md`.
- Clase desarrollada `.txt`.
- Presentacion `.html`.

La clase es el contenido completo para cuaderno y explicacion. La presentacion es la version visual para proyectar.

## Diseno enfocado en contenido

Las presentaciones generadas no usan ilustraciones decorativas grandes.

El espacio de la diapositiva se usa para titulos, subtitulos, texto, tarjetas, actividades, preguntas y cierre. Los fondos, colores, badges, botones y navegacion se mantienen para conservar un estilo moderno y limpio.

La vista previa y el HTML descargado usan el mismo diseno sin ilustraciones laterales de relleno.
