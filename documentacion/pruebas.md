# Pruebas y evaluación

## Para qué sirven

Las pruebas verifican el procesamiento del lector y el comportamiento HTTP de la API. No demuestran por sí solas que Qwen clasifique phishing correctamente.

## Línea base registrada

Durante el desarrollo se reportaron 9 pruebas del lector y 5 pruebas de integración de la API: 14 en total. Antes de publicar, vuelve a ejecutar la batería actual y actualiza este número si el repositorio difiere.

## Pruebas unitarias y de integración

La API debe estar activa para ejecutar las pruebas de integración. En Fedora con SELinux, el montaje del proyecto en Docker utiliza `:z`.

```bash
cd ~/proyectos/analizador-phishing-local

docker compose up -d analizador

docker run --rm \
  --network host \
  -v "$PWD:/proyecto:ro,z" \
  -w /proyecto \
  --entrypoint python \
  python:3.12.16-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 \
  -m unittest discover \
  -s /proyecto/analizador/pruebas \
  -t /proyecto \
  -v
```

## Casos funcionales del workflow

Se utilizaron tres muestras sintéticas: un correo con señales de phishing, un mensaje ambiguo y un recordatorio académico sin señales relevantes. Las conclusiones observadas durante el desarrollo no deben presentarse como un benchmark estadístico.

Antes de una release, ejecuta cada muestra a través del formulario de producción local y registra clasificación, riesgo, indicadores, explicación y limitaciones.

## Evaluación de IA

No calcules accuracy, precision, recall o F1 a partir de tres correos. Para métricas defendibles haría falta un conjunto etiquetado, criterios de referencia, separación entre datos de ajuste y evaluación, y un número de muestras suficiente.

## Evidencia de prueba

Las capturas deben utilizar únicamente muestras sintéticas. No incluyas ejecuciones con direcciones o cuerpos reales.
