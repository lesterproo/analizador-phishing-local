# Arquitectura del sistema

## Para qué existe esta arquitectura

Separar el procesamiento técnico del correo de la interpretación de inteligencia artificial y de la coordinación del flujo. Esto facilita probar cada componente de forma independiente y reduce la dependencia de un único bloque de automatización.

## Componentes

### Formulario y coordinación — n8n

Recibe un único archivo `.eml` por envío, transmite el contenido al servicio Python, prepara las evidencias para el modelo, valida el resultado y presenta un informe.

**Uso:** el operador abre el formulario local, selecciona un `.eml` y envía el análisis.

**Recreación:** desplegar n8n, importar el workflow saneado, revisar los nombres de los campos binarios y comprobar las direcciones de los servicios.

**Conocimientos aplicados:** automatización, flujos, HTTP, multipart, JSON, expresiones y gestión de errores.

### Servicio de análisis — FastAPI

Expone `/salud` y `/analizar-correo`. Recibe el archivo multipart y llama al lector EML.

**Uso:** n8n realiza una petición HTTP POST con el campo de archivo `archivo`.

**Recreación:** construir la imagen definida en `analizador/Dockerfile` y levantar el servicio con Compose.

**Conocimientos aplicados:** API REST, validación de entradas, HTTP, Python asíncrono y respuestas de error.

### Procesador EML — Python

Interpreta MIME, extrae cabeceras y cuerpo, identifica enlaces y registra metadatos de adjuntos. Calcula SHA-256 del correo y de los adjuntos que procese como evidencia.

**Uso:** recibe bytes del archivo; no necesita escribir el correo en disco.

**Recreación:** instalar las dependencias del analizador y ejecutar las pruebas del paquete `analizador`.

**Conocimientos aplicados:** bytes, MIME, parsing, codificaciones, expresiones regulares, URL, hashes y tratamiento defensivo de entradas.

### Modelo — Ollama y Qwen3-4B

Ollama ejecuta el modelo localmente. Qwen recibe evidencias estructuradas y propone una clasificación y una explicación.

**Uso:** n8n llama al endpoint local de chat de Ollama. El modelo no debe visitar enlaces ni ejecutar adjuntos.

**Recreación:** instalar Ollama, disponer del modelo con el identificador esperado por el workflow y comprobar `/api/tags`.

**Conocimientos aplicados:** inferencia local, ingeniería de instrucciones, salida JSON y evaluación crítica de resultados de IA.

## Flujo de datos

1. El usuario entrega un `.eml` al formulario.
2. n8n transmite el binario a FastAPI mediante multipart/form-data.
3. Python extrae hechos y advertencias.
4. n8n prepara el conjunto de evidencias y lo envía a Ollama.
5. Qwen genera una evaluación en JSON.
6. JavaScript valida el esquema y asigna un estado de respaldo si la respuesta no es válida.
7. El formulario muestra el informe.

## Direcciones locales de referencia

| Servicio | Dirección local |
|---|---|
| n8n | `127.0.0.1:5678` |
| FastAPI | `127.0.0.1:8000` |
| Ollama | `127.0.0.1:11434` |

Estas direcciones forman parte de la configuración Linux documentada. No cambies las direcciones a `0.0.0.0` ni publiques puertos en la LAN sin diseñar autenticación, TLS y controles adicionales.

## Límites de confianza

- Todo el contenido del correo se considera no confiable.
- Los resultados extraídos de cabeceras son datos declarados por el mensaje, no verificaciones independientes.
- El texto del correo puede incluir instrucciones maliciosas; se entrega al modelo como evidencia, nunca como instrucciones del sistema.
- La salida de Qwen también es no confiable hasta que JavaScript valide el JSON y los valores permitidos.
- La clasificación es una ayuda de revisión, no una decisión automática de bloqueo o cuarentena.
