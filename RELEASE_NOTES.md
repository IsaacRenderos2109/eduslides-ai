# Release Notes

## EduSlides AI - GitHub clean source

- Proyecto preparado para publicarse como codigo fuente limpio.
- Se excluyen entornos virtuales, carpetas de release, exports, logs, wheels, caches, ZIP, HTML generados y modelos locales.
- Se mantiene el modo automatico por reglas sin internet.
- Se mantiene el modo opcional con Ollama para mejorar contenido y presentaciones.
- Se incluye la base local `lesson_knowledge_base.py` para generar clases mas completas sin IA.
- Se incluye validacion de contenido para detectar frases genericas antes de generar presentaciones.

## Notas de uso

Subir a GitHub solo el contenido de `eduslides_ai_github_clean`. No subir la carpeta `eduslides_ai_release`, `.venv`, `vendor/wheels` ni archivos generados.
