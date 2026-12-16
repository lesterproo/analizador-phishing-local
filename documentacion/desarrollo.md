# Desarrollo y mantenimiento

## Estructura

- `analizador/aplicacion/lector_eml.py`: procesamiento MIME y extracción de evidencias.
- `analizador/aplicacion/api.py`: endpoints FastAPI.
- `analizador/pruebas/`: pruebas unitarias y de integración.
- `analizador/Dockerfile`: imagen del servicio Python.
- `compose.yaml`: servicios y persistencia de n8n.
- `automatizacion/workflow.json`: exportación saneada del flujo n8n.
- `ejemplos_de_correo/`: muestras sintéticas.

## Cambios en el lector

Mantén separadas las operaciones deterministas de las inferencias de IA. Si se añade una nueva característica de URL o MIME, documenta qué observa, qué no verifica y cómo aparece en el JSON.

## Cambios en FastAPI

Mantén el límite de tamaño, valida el tipo de entrada y devuelve errores HTTP consistentes. No guardes correos en disco salvo que exista una necesidad explícita y una política de borrado.

## Cambios en el workflow

Al renombrar un nodo, busca expresiones Code que hagan referencia a él por nombre. Después exporta el workflow, revisa datos sensibles y comprueba una importación limpia.

## Actualizar imágenes y dependencias

No uses etiquetas flotantes como `latest` en releases. Si actualizas Python, n8n o dependencias, registra las versiones/digests y ejecuta de nuevo las pruebas en el entorno que realmente se ejecutará.

## Regla de mantenimiento

Prioriza correcciones que mejoren seguridad, reproducibilidad o claridad del informe. Evita añadir complejidad o pruebas excesivamente específicas que no aporten una garantía útil al alcance del proyecto.
