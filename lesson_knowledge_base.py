"""Small offline concept knowledge base for rule-based lesson generation."""

from __future__ import annotations

import unicodedata
from typing import Any, Dict, List, Optional


Concept = Dict[str, Any]


CONCEPTS: Dict[str, Concept] = {
    "internet": {
        "title": "Internet",
        "definition": "Internet es una red mundial que conecta computadoras, celulares, tablets y otros dispositivos para compartir informacion y comunicarnos.",
        "importance": [
            "Permite buscar informacion para aprender.",
            "Ayuda a comunicarnos con otras personas.",
            "Ofrece videos, textos, juegos educativos y plataformas de estudio.",
            "Debe usarse con cuidado porque no toda la informacion es confiable.",
        ],
        "important_ideas": [
            "Internet conecta dispositivos en muchos lugares del mundo.",
            "Para usar Internet necesitamos un dispositivo y una conexion.",
            "Podemos aprender, investigar y comunicarnos con ayuda de Internet.",
            "Debemos pedir ayuda si aparece contenido desconocido.",
        ],
        "examples": [
            "Buscar el significado de una palabra nueva.",
            "Ver un video educativo indicado por el docente.",
            "Entrar a una plataforma de tareas.",
            "Enviar un mensaje respetuoso a un familiar o docente.",
        ],
        "activities": [
            "Dibuja un dispositivo conectado a Internet y escribe un uso educativo.",
            "Escribe tres palabras clave para buscar informacion sobre un tema escolar.",
            "Marca con una estrella dos acciones seguras al usar Internet.",
        ],
        "closing": "Internet nos ayuda a aprender y comunicarnos, pero debemos usarlo con cuidado, respeto y apoyo de un adulto.",
    },
    "internet educativo": {
        "title": "Internet educativo",
        "definition": "Internet educativo es el uso de paginas, videos, plataformas y herramientas digitales para aprender, practicar y resolver dudas escolares.",
        "importance": [
            "Facilita encontrar recursos para estudiar.",
            "Permite practicar con actividades interactivas.",
            "Ayuda a observar imagenes, mapas, videos y ejemplos.",
            "Requiere elegir fuentes confiables y seguir indicaciones del docente.",
        ],
        "important_ideas": [
            "No toda pagina de Internet es adecuada para estudiar.",
            "Las palabras clave ayudan a encontrar mejor informacion.",
            "Los videos educativos deben verse con un proposito claro.",
            "El docente orienta que sitios son utiles y seguros.",
        ],
        "examples": [
            "Usar un buscador para encontrar informacion de una tarea.",
            "Ver un video corto sobre figuras geometricas.",
            "Leer una pagina escolar recomendada por el docente.",
            "Practicar sumas en una plataforma educativa.",
        ],
        "activities": [
            "Escribe dos usos educativos de Internet.",
            "Encierra las acciones que ayudan a buscar informacion confiable.",
            "Dibuja una pagina educativa y escribe que aprendiste alli.",
        ],
        "closing": "Internet educativo es valioso cuando lo usamos para aprender con fuentes confiables y con orientacion del docente.",
    },
    "navegador web": {
        "title": "Navegador web",
        "definition": "Un navegador web es un programa que permite abrir paginas de Internet. Algunos navegadores son Chrome, Edge, Firefox y Safari.",
        "importance": [
            "Permite entrar a paginas educativas.",
            "Ayuda a buscar informacion con apoyo del docente.",
            "Muestra textos, imagenes, videos y formularios.",
        ],
        "important_ideas": [
            "El navegador tiene una barra para escribir direcciones o busquedas.",
            "Los botones atras y adelante ayudan a moverse entre paginas.",
            "Las pestanas permiten abrir mas de una pagina.",
            "Debemos cerrar paginas que no fueron indicadas por el docente.",
        ],
        "examples": [
            "Abrir una pagina de tareas.",
            "Buscar una imagen para una actividad escolar.",
            "Entrar a una plataforma de lectura.",
        ],
        "activities": [
            "Dibuja una ventana de navegador y senala la barra de direcciones.",
            "Completa: Un navegador sirve para __________.",
            "Ordena los pasos para abrir una pagina educativa.",
        ],
        "closing": "El navegador web nos permite visitar paginas de Internet y debe usarse siguiendo indicaciones seguras.",
    },
    "buscador": {
        "title": "Buscador",
        "definition": "Un buscador es una herramienta de Internet que ayuda a encontrar paginas, imagenes, videos o informacion al escribir palabras clave.",
        "importance": [
            "Ayuda a encontrar informacion con rapidez.",
            "Permite investigar temas escolares.",
            "Enseña a usar palabras clave claras.",
            "Requiere revisar si los resultados son confiables.",
        ],
        "important_ideas": [
            "Las palabras clave resumen lo que queremos encontrar.",
            "Conviene leer los resultados antes de abrir una pagina.",
            "No todos los resultados son seguros o correctos.",
            "El docente puede ayudar a elegir una fuente confiable.",
        ],
        "examples": [
            "Escribir 'figuras geometricas para ninos'.",
            "Buscar 'partes de la computadora'.",
            "Encontrar una imagen de un triangulo.",
        ],
        "activities": [
            "Escribe tres palabras clave para buscar el tema de clase.",
            "Marca la busqueda mejor escrita.",
            "Explica por que debemos pedir ayuda al abrir un resultado.",
        ],
        "closing": "Un buscador ayuda a encontrar informacion, pero debemos usar palabras clave y revisar los resultados con cuidado.",
    },
    "ciudadania digital": {
        "title": "Ciudadania digital",
        "definition": "La ciudadania digital es la forma correcta, segura y responsable de comportarnos cuando usamos Internet, computadoras, celulares, redes sociales o plataformas digitales.",
        "importance": [
            "Nos ayuda a respetar a otras personas en espacios digitales.",
            "Protege nuestros datos personales, contrasenas y cuentas.",
            "Enseña a pedir ayuda cuando algo en pantalla parece raro o peligroso.",
            "Permite usar la tecnologia para aprender, crear y comunicarnos bien.",
        ],
        "important_ideas": [
            "Ser buen ciudadano digital significa actuar con respeto tambien en Internet.",
            "Las palabras escritas en mensajes pueden ayudar o lastimar a otros.",
            "Los datos personales no deben compartirse sin permiso de un adulto.",
            "La tecnologia se usa mejor cuando tiene un proposito de aprendizaje o comunicacion sana.",
        ],
        "norms": [
            "Escribir mensajes amables y respetuosos.",
            "No compartir contrasenas ni datos personales.",
            "Pedir permiso antes de publicar fotos o informacion de otra persona.",
            "Avisar a un adulto si aparece un mensaje, enlace o pagina sospechosa.",
            "Cuidar el tiempo de uso de pantallas.",
            "Usar plataformas digitales para aprender, crear y colaborar.",
        ],
        "examples": [
            "Saludar con respeto en una clase virtual.",
            "No responder con insultos a un comentario.",
            "Cerrar sesion al terminar de usar una computadora compartida.",
            "Pedir ayuda antes de abrir un enlace desconocido.",
            "No publicar una foto de un companero sin permiso.",
        ],
        "activities": [
            "Escribe tres normas de comportamiento digital en el cuaderno.",
            "Dibuja una accion correcta al usar Internet.",
            "Marca si cada situacion es segura o necesita ayuda de un adulto.",
        ],
        "closing": "La ciudadania digital nos recuerda que en Internet tambien debemos ser respetuosos, cuidar nuestros datos y pedir ayuda cuando sea necesario.",
    },
    "seguridad digital": {
        "title": "Seguridad digital",
        "definition": "La seguridad digital es el conjunto de cuidados que debemos tener al usar computadoras, celulares, tablets e Internet.",
        "importance": [
            "Protege nuestra informacion personal.",
            "Ayuda a cuidar contrasenas, cuentas y archivos.",
            "Previene riesgos al abrir mensajes, paginas o enlaces desconocidos.",
            "Nos enseña a pedir ayuda cuando algo parece sospechoso.",
        ],
        "important_ideas": [
            "Las contrasenas son privadas.",
            "No debemos abrir enlaces extranos.",
            "Los datos personales se comparten solo con permiso de un adulto.",
            "Cerrar sesion ayuda a proteger nuestras cuentas.",
        ],
        "examples": [
            "Crear una contrasena segura y no compartirla.",
            "Cerrar sesion despues de usar una computadora compartida.",
            "No abrir mensajes de personas desconocidas.",
            "Pedir ayuda si aparece una pagina extrana.",
        ],
        "activities": [
            "Dibuja un candado y escribe una regla de seguridad digital.",
            "Completa una lista de acciones seguras e inseguras.",
            "Explica que harias si aparece un mensaje desconocido.",
        ],
        "closing": "La seguridad digital nos ayuda a cuidar nuestra informacion, nuestras contrasenas y nuestros dispositivos.",
    },
    "contrasena": {
        "title": "Contraseña",
        "definition": "Una contraseña es una clave secreta que permite entrar a una cuenta, dispositivo o plataforma digital.",
        "importance": [
            "Protege cuentas personales.",
            "Evita que otras personas entren sin permiso.",
            "Ayuda a cuidar tareas, fotos, mensajes y archivos.",
        ],
        "important_ideas": [
            "Una contraseña no se comparte con companeros ni desconocidos.",
            "Debe ser dificil de adivinar.",
            "Conviene combinar letras, numeros y simbolos cuando sea posible.",
            "Si alguien conoce nuestra contraseña, debemos avisar a un adulto.",
        ],
        "examples": [
            "Usar una clave para entrar a una plataforma escolar.",
            "No decir la contraseña en voz alta.",
            "Cambiar una contraseña si otra persona la vio.",
        ],
        "activities": [
            "Encierra las contrasenas mas seguras.",
            "Escribe una regla para cuidar una contraseña.",
            "Dibuja un candado que represente una cuenta protegida.",
        ],
        "closing": "Una contraseña protege nuestras cuentas y debe mantenerse en secreto.",
    },
    "datos personales": {
        "title": "Datos personales",
        "definition": "Los datos personales son informaciones que identifican a una persona, como nombre completo, direccion, telefono, escuela, fotos o ubicacion.",
        "importance": [
            "Ayudan a proteger la privacidad.",
            "Evitan que desconocidos sepan informacion delicada.",
            "Nos enseñan a pedir permiso antes de compartir informacion.",
        ],
        "important_ideas": [
            "No se comparte direccion ni telefono en Internet.",
            "Las fotos tambien pueden ser datos personales.",
            "La ubicacion debe cuidarse.",
            "Un adulto de confianza puede orientar que informacion es segura compartir.",
        ],
        "examples": [
            "No escribir la direccion de casa en un juego en linea.",
            "No publicar el numero de telefono en una red social.",
            "Pedir permiso antes de subir una foto.",
        ],
        "activities": [
            "Clasifica datos seguros y datos privados.",
            "Dibuja un escudo para proteger tus datos personales.",
            "Escribe dos datos que no se deben compartir con desconocidos.",
        ],
        "closing": "Cuidar los datos personales protege nuestra privacidad y seguridad.",
    },
    "paint": {
        "title": "Paint",
        "definition": "Paint es un programa de dibujo que permite crear imagenes sencillas usando herramientas como lapiz, pincel, borrador, relleno, texto y figuras.",
        "importance": [
            "Ayuda a practicar el uso del mouse.",
            "Permite dibujar figuras y colorearlas.",
            "Desarrolla creatividad y coordinacion.",
            "Sirve para crear trabajos visuales sencillos.",
        ],
        "important_ideas": [
            "El lapiz y el pincel sirven para dibujar lineas.",
            "El relleno cambia el color de una figura cerrada.",
            "El borrador elimina partes del dibujo.",
            "Las figuras permiten crear circulos, cuadrados y triangulos.",
        ],
        "examples": [
            "Dibujar una casa con rectangulo y triangulo.",
            "Colorear un circulo con la herramienta de relleno.",
            "Escribir el nombre en un dibujo.",
        ],
        "activities": [
            "Abre Paint y dibuja tres figuras simples.",
            "Colorea cada figura con un color diferente.",
            "Guarda o muestra tu dibujo al docente.",
        ],
        "closing": "Paint permite dibujar, colorear y practicar herramientas basicas de la computadora.",
    },
    "figuras simples": {
        "title": "Figuras simples",
        "definition": "Las figuras simples son formas basicas faciles de reconocer y dibujar, como circulo, cuadrado, triangulo, rectangulo, estrella y corazon.",
        "importance": [
            "Ayudan a reconocer formas en objetos cotidianos.",
            "Sirven para crear dibujos mas grandes.",
            "Permiten practicar trazos, colores y ubicacion espacial.",
            "Son utiles en arte, matematica e informatica.",
        ],
        "important_ideas": [
            "El circulo es redondo y no tiene esquinas.",
            "El cuadrado tiene cuatro lados iguales.",
            "El triangulo tiene tres lados.",
            "El rectangulo tiene cuatro lados y dos pueden ser mas largos.",
            "Con figuras simples podemos construir dibujos como una casa.",
        ],
        "examples": [
            "Una pelota puede parecer un circulo.",
            "Una ventana puede parecer un cuadrado.",
            "El techo de una casa puede parecer un triangulo.",
            "Una puerta puede parecer un rectangulo.",
        ],
        "activities": [
            "Dibuja un circulo, un cuadrado, un triangulo y un rectangulo.",
            "Construye una casa usando figuras simples.",
            "Colorea cada figura con un color diferente.",
        ],
        "closing": "Las figuras simples nos ayudan a reconocer formas y a crear dibujos ordenados.",
    },
    "computadora": {
        "title": "Computadora",
        "definition": "La computadora es una maquina electronica que permite escribir, dibujar, buscar informacion, guardar archivos y usar programas.",
        "importance": [
            "Ayuda a realizar tareas escolares.",
            "Permite usar programas de texto, dibujo y presentaciones.",
            "Facilita buscar informacion con orientacion.",
            "Desarrolla habilidades tecnologicas.",
        ],
        "important_ideas": [
            "La computadora tiene partes como monitor, teclado, mouse y CPU.",
            "Los programas permiten hacer diferentes trabajos.",
            "Se debe usar con cuidado y siguiendo instrucciones.",
            "Los archivos pueden guardarse para usarlos despues.",
        ],
        "examples": [
            "Escribir una oracion en Word.",
            "Dibujar una figura en Paint.",
            "Buscar informacion con un navegador.",
            "Crear una presentacion en PowerPoint.",
        ],
        "activities": [
            "Dibuja una computadora y escribe el nombre de sus partes.",
            "Completa una lista de cuidados al usar la computadora.",
            "Practica abrir y cerrar un programa indicado.",
        ],
        "closing": "La computadora es una herramienta util para aprender, crear y trabajar con responsabilidad.",
    },
    "teclado": {
        "title": "Teclado",
        "definition": "El teclado es una parte de la computadora que tiene teclas para escribir letras, numeros, simbolos y comandos.",
        "importance": [
            "Permite escribir textos y respuestas.",
            "Ayuda a introducir datos en programas.",
            "Sirve para usar atajos y comandos basicos.",
        ],
        "important_ideas": [
            "Las teclas de letras sirven para escribir palabras.",
            "La tecla espacio separa palabras.",
            "Enter baja de linea o confirma una accion.",
            "Borrar elimina letras o elementos.",
        ],
        "examples": [
            "Escribir el nombre propio.",
            "Presionar Enter para pasar a otra linea.",
            "Usar borrar para corregir una palabra.",
        ],
        "activities": [
            "Escribe tu nombre usando el teclado.",
            "Identifica las teclas espacio, Enter y borrar.",
            "Copia una frase corta en un programa de texto.",
        ],
        "closing": "El teclado nos ayuda a escribir y controlar acciones basicas en la computadora.",
    },
    "mouse": {
        "title": "Mouse",
        "definition": "El mouse es un dispositivo que permite mover el puntero en la pantalla, hacer clic, seleccionar y arrastrar objetos.",
        "importance": [
            "Ayuda a elegir opciones en la pantalla.",
            "Permite dibujar y mover elementos.",
            "Facilita abrir programas y archivos.",
        ],
        "important_ideas": [
            "El clic selecciona o abre elementos.",
            "El doble clic puede abrir programas.",
            "Arrastrar permite mover objetos.",
            "El puntero muestra donde esta el mouse en la pantalla.",
        ],
        "examples": [
            "Hacer clic en un boton.",
            "Arrastrar una figura en Paint.",
            "Seleccionar un archivo.",
        ],
        "activities": [
            "Practica clic, doble clic y arrastrar.",
            "Dibuja una linea usando el mouse.",
            "Mueve una figura de un lugar a otro.",
        ],
        "closing": "El mouse permite seleccionar, abrir y mover elementos en la pantalla.",
    },
    "monitor": {
        "title": "Monitor",
        "definition": "El monitor es la pantalla de la computadora donde vemos textos, dibujos, videos, programas y resultados de nuestro trabajo.",
        "importance": [
            "Muestra lo que hacemos en la computadora.",
            "Permite leer instrucciones y observar imagenes.",
            "Ayuda a revisar trabajos antes de guardarlos.",
        ],
        "important_ideas": [
            "El monitor no se debe tocar con fuerza.",
            "Debemos sentarnos a una distancia adecuada.",
            "La pantalla muestra ventanas, iconos y programas.",
        ],
        "examples": [
            "Ver un dibujo hecho en Paint.",
            "Leer una tarea escrita en Word.",
            "Observar una pagina web abierta.",
        ],
        "activities": [
            "Dibuja un monitor y escribe que aparece en la pantalla.",
            "Identifica una ventana, un boton y un icono.",
            "Menciona un cuidado para proteger el monitor.",
        ],
        "closing": "El monitor muestra la informacion y debe cuidarse para trabajar bien.",
    },
    "word": {
        "title": "Word",
        "definition": "Word es un programa procesador de texto que permite escribir, corregir, dar formato, insertar imagenes y guardar documentos.",
        "importance": [
            "Ayuda a redactar tareas y documentos.",
            "Permite corregir y mejorar textos.",
            "Facilita ordenar informacion con titulos y listas.",
        ],
        "important_ideas": [
            "Un documento puede tener titulo, parrafos e imagenes.",
            "El formato cambia tamano, color o estilo de letras.",
            "Guardar evita perder el trabajo.",
        ],
        "examples": [
            "Escribir una descripcion de un animal.",
            "Crear una lista de materiales.",
            "Insertar una imagen para acompanar un texto.",
        ],
        "activities": [
            "Escribe un titulo y dos oraciones en Word.",
            "Cambia el tamano del titulo.",
            "Guarda el documento con un nombre indicado.",
        ],
        "closing": "Word ayuda a crear documentos ordenados y faciles de leer.",
    },
    "excel": {
        "title": "Excel",
        "definition": "Excel es un programa de hojas de calculo que organiza informacion en filas, columnas y celdas.",
        "importance": [
            "Permite ordenar datos en tablas.",
            "Ayuda a hacer calculos sencillos.",
            "Sirve para crear listas, registros y graficos.",
        ],
        "important_ideas": [
            "Una celda es el espacio donde escribimos un dato.",
            "Las columnas van de arriba hacia abajo.",
            "Las filas van de izquierda a derecha.",
            "Las formulas ayudan a calcular resultados.",
        ],
        "examples": [
            "Hacer una tabla de asistencia.",
            "Sumar cantidades de materiales.",
            "Crear una lista de calificaciones.",
        ],
        "activities": [
            "Escribe nombres en una columna y edades en otra.",
            "Identifica una fila, una columna y una celda.",
            "Completa una tabla sencilla.",
        ],
        "closing": "Excel ayuda a organizar datos y realizar calculos de forma ordenada.",
    },
    "powerpoint": {
        "title": "PowerPoint",
        "definition": "PowerPoint es un programa para crear presentaciones con diapositivas que pueden incluir texto, imagenes, figuras y animaciones.",
        "importance": [
            "Ayuda a explicar ideas de forma visual.",
            "Permite organizar informacion en diapositivas.",
            "Sirve para exponer trabajos escolares.",
        ],
        "important_ideas": [
            "Cada diapositiva debe tener pocas ideas claras.",
            "Los titulos ayudan a ordenar la presentacion.",
            "Las imagenes y figuras apoyan la explicacion.",
        ],
        "examples": [
            "Crear una portada para un tema.",
            "Hacer una diapositiva con una lista corta.",
            "Presentar los pasos de una actividad.",
        ],
        "activities": [
            "Crea una diapositiva con titulo y una imagen.",
            "Agrega una lista de tres ideas.",
            "Presenta la diapositiva al grupo.",
        ],
        "closing": "PowerPoint permite comunicar ideas mediante diapositivas claras y visuales.",
    },
    "correo electronico": {
        "title": "Correo electronico",
        "definition": "El correo electronico es un servicio digital para enviar y recibir mensajes, archivos e informacion usando una direccion de correo.",
        "importance": [
            "Permite comunicarnos de forma escrita.",
            "Ayuda a enviar tareas o documentos.",
            "Requiere escribir mensajes respetuosos y claros.",
        ],
        "important_ideas": [
            "Un correo tiene destinatario, asunto y mensaje.",
            "Los archivos adjuntos se envian con cuidado.",
            "No se deben abrir correos sospechosos.",
            "La direccion de correo identifica una cuenta.",
        ],
        "examples": [
            "Enviar una tarea al docente.",
            "Recibir una indicacion escolar.",
            "Responder un mensaje con saludo y despedida.",
        ],
        "activities": [
            "Identifica las partes de un correo electronico.",
            "Escribe un asunto claro para una tarea.",
            "Marca correos seguros y sospechosos.",
        ],
        "closing": "El correo electronico ayuda a comunicarnos, pero debe usarse con respeto y seguridad.",
    },
    "redes sociales": {
        "title": "Redes sociales",
        "definition": "Las redes sociales son plataformas digitales donde las personas pueden compartir mensajes, imagenes, videos e interactuar con otras personas.",
        "importance": [
            "Permiten comunicarse y compartir informacion.",
            "Pueden servir para aprender y participar en comunidades.",
            "Requieren respeto, privacidad y supervision segun la edad.",
        ],
        "important_ideas": [
            "No todo lo que aparece en redes sociales es verdadero.",
            "Debemos pensar antes de publicar.",
            "No se comparten datos personales con desconocidos.",
            "Los comentarios deben ser respetuosos.",
        ],
        "examples": [
            "Compartir una foto solo con permiso.",
            "No responder a mensajes ofensivos.",
            "Avisar a un adulto si alguien desconocido escribe.",
        ],
        "activities": [
            "Clasifica acciones correctas e incorrectas en redes sociales.",
            "Escribe una norma de respeto digital.",
            "Dibuja una publicacion segura y positiva.",
        ],
        "closing": "Las redes sociales deben usarse con respeto, cuidado y proteccion de la privacidad.",
    },
    "ciberseguridad basica": {
        "title": "Ciberseguridad basica",
        "definition": "La ciberseguridad basica son acciones sencillas para proteger dispositivos, cuentas, archivos e informacion cuando usamos tecnologia.",
        "importance": [
            "Reduce riesgos al navegar o usar aplicaciones.",
            "Protege cuentas y contrasenas.",
            "Ayuda a reconocer mensajes, enlaces o archivos sospechosos.",
        ],
        "important_ideas": [
            "Actualizar programas ayuda a corregir fallas.",
            "Las contrasenas fuertes protegen cuentas.",
            "Los enlaces desconocidos pueden ser peligrosos.",
            "Hacer copias de seguridad ayuda a no perder informacion.",
        ],
        "examples": [
            "No descargar archivos de paginas desconocidas.",
            "Usar una contraseña distinta para cada cuenta importante.",
            "Avisar si aparece una alerta extrana.",
        ],
        "activities": [
            "Marca practicas seguras de ciberseguridad.",
            "Crea una lista de cuidados digitales.",
            "Analiza un caso breve y decide que accion segura tomar.",
        ],
        "closing": "La ciberseguridad basica protege nuestra informacion y permite usar tecnologia con mayor confianza.",
    },
}


ALIASES = {
    "ciudadanía digital": "ciudadania digital",
    "ciudadania digital": "ciudadania digital",
    "seguridad digital": "seguridad digital",
    "ciberseguridad": "ciberseguridad basica",
    "ciberseguridad basica": "ciberseguridad basica",
    "contraseña": "contrasena",
    "contrasena": "contrasena",
    "clave": "contrasena",
    "datos personales": "datos personales",
    "informacion personal": "datos personales",
    "información personal": "datos personales",
    "internet educativo": "internet educativo",
    "internet": "internet",
    "navegador": "navegador web",
    "navegador web": "navegador web",
    "buscador": "buscador",
    "busqueda": "buscador",
    "búsqueda": "buscador",
    "paint": "paint",
    "figuras simples": "figuras simples",
    "figuras geometricas": "figuras simples",
    "figuras geométricas": "figuras simples",
    "computadora": "computadora",
    "ordenador": "computadora",
    "teclado": "teclado",
    "mouse": "mouse",
    "raton": "mouse",
    "ratón": "mouse",
    "monitor": "monitor",
    "word": "word",
    "excel": "excel",
    "powerpoint": "powerpoint",
    "power point": "powerpoint",
    "correo electronico": "correo electronico",
    "correo electrónico": "correo electronico",
    "email": "correo electronico",
    "redes sociales": "redes sociales",
}


def find_concept(text: str) -> Optional[Concept]:
    """Return the best matching concept for a topic or lesson text."""
    plain = _plain(text)
    if not plain:
        return None

    heuristic_key = _heuristic_key(plain)
    if heuristic_key:
        concept = dict(CONCEPTS[heuristic_key])
        concept["key"] = heuristic_key
        return concept

    matches: List[tuple[int, str]] = []
    for alias, key in ALIASES.items():
        marker = _plain(alias)
        if marker == plain or marker in plain:
            matches.append((len(marker), key))
    if not matches:
        return None

    _, key = sorted(matches, reverse=True)[0]
    concept = dict(CONCEPTS[key])
    concept["key"] = key
    return concept


def _heuristic_key(plain: str) -> str:
    """Handle text where accents were replaced or damaged by the terminal."""
    if "ciudadan" in plain and "digital" in plain:
        return "ciudadania digital"
    if "seguridad" in plain and "digital" in plain:
        return "seguridad digital"
    if "ciberseguridad" in plain:
        return "ciberseguridad basica"
    if "contrasen" in plain or "contrase" in plain or "clave" in plain:
        return "contrasena"
    if "datos" in plain and "personales" in plain:
        return "datos personales"
    if "internet" in plain and "educativo" in plain:
        return "internet educativo"
    if "navegador" in plain:
        return "navegador web"
    if "buscad" in plain or "busqueda" in plain:
        return "buscador"
    if "figuras" in plain and ("simples" in plain or "geometric" in plain):
        return "figuras simples"
    if "correo" in plain and ("electron" in plain or "electr" in plain):
        return "correo electronico"
    if "redes" in plain and "sociales" in plain:
        return "redes sociales"
    return ""


def concept_title(topic: str) -> str:
    concept = find_concept(topic)
    return str(concept.get("title")) if concept else topic


def concept_definition(topic: str) -> str:
    concept = find_concept(topic)
    if concept:
        return str(concept.get("definition", "")).strip()
    return incomplete_content_message(topic)


def concept_importance(topic: str) -> List[str]:
    concept = find_concept(topic)
    return _list_field(concept, "importance") if concept else []


def concept_ideas(topic: str) -> List[str]:
    concept = find_concept(topic)
    return _list_field(concept, "important_ideas") if concept else []


def concept_norms(topic: str) -> List[str]:
    concept = find_concept(topic)
    return _list_field(concept, "norms") if concept else []


def concept_examples(topic: str) -> List[str]:
    concept = find_concept(topic)
    return _list_field(concept, "examples") if concept else []


def concept_activities(topic: str) -> List[str]:
    concept = find_concept(topic)
    return _list_field(concept, "activities") if concept else []


def concept_closing(topic: str) -> str:
    concept = find_concept(topic)
    if concept:
        return str(concept.get("closing", "")).strip()
    return incomplete_content_message(topic)


def incomplete_content_message(topic: str) -> str:
    clean_topic = (topic or "este tema").strip()
    return (
        f"No se encontro contenido suficiente sobre {clean_topic} en la base local. "
        "Active Ollama o complete esta seccion con una definicion, ejemplos y actividades especificas."
    )


def _list_field(concept: Optional[Concept], field: str) -> List[str]:
    if not concept:
        return []
    value = concept.get(field, [])
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []


def _plain(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", str(value))
    return "".join(char for char in normalized if not unicodedata.combining(char)).lower()
