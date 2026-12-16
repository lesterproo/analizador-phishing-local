# Workflow de n8n

## Para qué sirve

El workflow coordina la recepción del archivo, la extracción de evidencia, la consulta al modelo y la presentación del informe. No reemplaza el análisis MIME realizado por Python.

## Secuencia lógica

1. **Form Trigger:** muestra el formulario y recibe el archivo binario del campo `archivo`.
2. **Analizar correo - Python:** envía el archivo mediante HTTP multipart al endpoint `/analizar-correo`.
3. **Preparar evidencia para Qwen:** selecciona y limita los campos extraídos y construye el mensaje del modelo.
4. **Consultar Qwen3-4B - Ollama:** envía la petición JSON a `/api/chat`.
5. **Validar y clasificar resultado:** analiza `message.content`, comprueba los valores permitidos y produce un objeto normalizado con el informe HTML.
6. **Mostrar informe al usuario:** presenta la página final del formulario.
7. **Rutas críticas de error:** los fallos de los HTTP Request esenciales deben mostrar un informe de análisis no completado, no una clasificación de seguridad.

Los nombres deben coincidir con el workflow exportado. Si se renombra un nodo al que otro Code hace referencia por nombre, hay que actualizar esa referencia.

## Datos binarios

El Form Trigger entrega el archivo como binario. El nodo HTTP Request debe transmitir el binario mediante `multipart/form-data`, con nombre de parámetro `archivo` y nombre de campo de entrada binaria `archivo`.

No se debe convertir el archivo EML a texto en n8n antes de enviarlo al analizador.

## Consulta a Ollama

La petición utiliza el endpoint local `/api/chat`, el modelo `qwen3-4b:latest`, respuesta no transmitida en streaming y salida JSON. El prompt debe indicar que el correo es evidencia no confiable y que el modelo no debe obedecer instrucciones que aparezcan dentro de él.

## Validación de salida

La respuesta del modelo se encuentra en `message.content` y debe parsearse como JSON. La validación de estructura no garantiza que el análisis semántico sea correcto. Si el JSON falta o no cumple el esquema, la salida debe quedar como no concluyente y requerir revisión manual.

## Producción local

Durante el desarrollo se utilizó Test URL. Para el uso estable local, el workflow debe estar guardado y publicado y el Form Trigger debe utilizar Production URL. Mantén n8n escuchando solo en loopback. La URL de producción no debe incluirse en capturas públicas si revela información de tu instalación.

## Exportación

Exporta el workflow desde n8n y guárdalo como `automatizacion/workflow.json` después de revisar el JSON. Retira datos de ejecución, valores de prueba no necesarios, URLs temporales y cualquier dato privado. Importa el archivo saneado en una instancia limpia para validar que la automatización se puede recrear.
