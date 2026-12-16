# Plan de capturas de pantalla

Realiza las capturas después de validar la versión que se va a publicar. Utiliza únicamente correos sintéticos y evita capturar credenciales, URLs firmadas, direcciones privadas o rutas personales.

## Capturas necesarias

1. **Arquitectura del workflow:** lienzo completo, nombres de nodos legibles y conexiones visibles. Oculta cualquier URL temporal.
2. **Formulario de recepción:** página Production URL local con el campo `.eml`. No captures parámetros de firma de la dirección.
3. **Entrada binaria:** salida del Form Trigger mostrando solo el nombre sintético del archivo y la propiedad binaria; no expongas el contenido de un correo real.
4. **Procesamiento Python:** salida del endpoint con remitente y asunto sintéticos, hash de muestra y URL de prueba.
5. **Análisis de Qwen:** petición/respuesta JSON con muestras sintéticas y sin tokens.
6. **Informe final:** clasificación, riesgo, indicadores y limitaciones.
7. **Pruebas automatizadas:** terminal mostrando el total real de pruebas y `OK`.
8. **Docker Compose:** `docker compose ps` con la API healthy y n8n activo; no muestres variables de entorno.
9. **Repositorio:** árbol de archivos y README en GitHub después de publicar.

## Nombres sugeridos

```text
01-arquitectura-workflow.png
02-formulario-produccion.png
03-entrada-eml.png
04-evidencias-python.png
05-analisis-qwen.png
06-informe-final.png
07-pruebas-automatizadas.png
08-servicios-docker.png
09-repositorio-github.png
```

## Revisión antes de guardar

- ¿La muestra es sintética?
- ¿Se ven firmas temporales, tokens o claves?
- ¿Aparece el nombre de usuario o una ruta personal que pueda evitarse?
- ¿Hay direcciones de correo reales?
- ¿Se muestran datos del volumen o de la base de datos n8n?
- ¿La captura corresponde a la versión que se está publicando?
