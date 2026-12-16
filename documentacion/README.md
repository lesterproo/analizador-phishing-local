# Documentación técnica

Esta carpeta explica el sistema desde el punto de vista operativo y técnico. Cada guía responde cuatro preguntas: para qué sirve el componente, cuándo se utiliza, cómo recrearlo y qué conocimientos técnicos demuestra.

## Índice

1. [Arquitectura](arquitectura.md) — componentes, límites de confianza y flujo de datos.
2. [Instalación](instalacion.md) — requisitos, preparación del host, Docker Compose y restauración.
3. [Uso](uso.md) — cómo analizar un correo y entender el informe.
4. [Workflow de n8n](workflow-n8n.md) — propósito y configuración de cada etapa.
5. [Analizador EML](analizador-eml.md) — MIME, cabeceras, cuerpo, URLs y adjuntos.
6. [API](api.md) — endpoints, parámetros, respuestas y errores.
7. [Ollama y Qwen](ollama.md) — ejecución local y papel del modelo.
8. [Seguridad y privacidad](seguridad.md) — datos sensibles, límites y publicación segura.
9. [Pruebas](pruebas.md) — cómo ejecutar y evaluar el sistema.
10. [Limitaciones](limitaciones.md) — capacidades que no deben atribuirse al proyecto.
11. [Capturas](capturas.md) — lista de evidencias visuales para GitHub y portafolio.
12. [Publicación en GitHub](github.md) — saneamiento, Git y release.

## Alcance de la documentación

La guía describe el diseño y el estado registrado durante el desarrollo. Los siguientes elementos deben verificarse contra la instalación final antes de publicar:

- Exportación real del workflow de n8n en `automatizacion/workflow.json`.
- URL exacta del formulario: no debe publicarse una Test URL ni una URL con firma temporal.
- Estado de retención de ejecuciones de n8n.
- Número final de pruebas y resultado de la última ejecución.
- Digest de las imágenes y versiones que figuren en `compose.yaml` y `Dockerfile`.
- Nombre y disponibilidad real del modelo Ollama.

No añadas a esta documentación valores privados para hacerla parecer completa. Cuando un detalle dependa de la instalación local, documenta el procedimiento para obtenerlo, no su valor personal.
