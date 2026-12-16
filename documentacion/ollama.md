# Ollama y Qwen3-4B

## Para qué sirve

Ollama ejecuta un modelo de lenguaje local. n8n envía a Qwen una representación estructurada de las evidencias extraídas por Python y recibe una evaluación en formato JSON.

## Modelo esperado

El workflow desarrollado espera el identificador `qwen3-4b:latest`. En el equipo de desarrollo se observó una variante Q4_K_M de aproximadamente 4.0B parámetros. El repositorio no contiene los pesos del modelo y no debe afirmar que el modelo se puede obtener con un `ollama pull` genérico sin confirmar el origen real de esa etiqueta.

## Comprobar el servicio

```bash
sudo systemctl start ollama
ollama list
curl -fsS http://127.0.0.1:11434/api/tags
```

## Endpoint

El workflow utiliza el endpoint de chat local:

```text
POST http://127.0.0.1:11434/api/chat
```

La petición utiliza `stream: false`, `think: false`, `format: "json"` y el identificador del modelo configurado. Los parámetros de contexto y generación deben corresponder a la configuración real exportada del workflow.

## Qué debe recibir el modelo

- Cabeceras y metadatos relevantes.
- Cuerpo limitado por el flujo.
- URLs y sus características estructurales.
- Metadatos de adjuntos, nunca el archivo ejecutable.
- Advertencias y limitaciones conocidas del analizador.

El prompt debe declarar el correo como evidencia no confiable y prohibir obedecer instrucciones contenidas en su cuerpo o adjuntos.

## Cómo interpretar la salida

Qwen propone una clasificación, un nivel de riesgo, indicadores, explicación, acciones y limitaciones. La salida se valida posteriormente en JavaScript. `respuesta_valida: true` significa que el JSON cumple las reglas estructurales; no prueba que la conclusión sea correcta.

## Límites

El modelo no verifica reputación de dominios, no hace consultas DNS, no autentica SPF/DKIM/DMARC y no sustituye un analista humano. Los resultados pueden variar y pueden contener errores o falsos positivos.
