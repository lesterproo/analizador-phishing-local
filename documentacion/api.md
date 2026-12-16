# API del analizador

## Para qué sirve

FastAPI expone una interfaz HTTP sencilla para que n8n entregue el archivo EML y reciba las evidencias estructuradas.

## Endpoints

### `GET /salud`

Comprueba que el proceso de la API responde. No comprueba por sí solo la disponibilidad de Ollama ni que el análisis de un correo vaya a completarse.

### `POST /analizar-correo`

Recibe un formulario multipart con un campo de archivo llamado `archivo`.

Condiciones registradas:

- Solo acepta nombres con extensión `.eml`.
- El archivo no puede estar vacío.
- El tamaño máximo de contenido es 5 MiB.
- Normaliza el nombre y no utiliza una ruta del cliente para escribir archivos.
- Devuelve el resultado producido por `analizar_correo`.

## Respuestas HTTP esperadas

| Código | Significado |
|---|---|
| 200 | El archivo se procesó y se devolvió JSON. |
| 400 | Archivo vacío, extensión no admitida o contenido no procesable. |
| 413 | El contenido supera el límite de tamaño. |
| 500 | Error interno controlado del servicio. |
| 422 | Error de validación de la petición generado por FastAPI, por ejemplo, falta el campo requerido. |

## Uso con curl

Desde la raíz del proyecto:

```bash
curl -fsS \
  -F "archivo=@ejemplos_de_correo/phishing-simulado.eml" \
  http://127.0.0.1:8000/analizar-correo | python3 -m json.tool
```

La muestra debe ser sintética. No utilices correos reales en capturas o pruebas compartidas.

## Conocimientos aplicados

API REST, multipart/form-data, validación, tratamiento de excepciones, límites de entrada y serialización JSON.
