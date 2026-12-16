# Uso del analizador

## Para qué sirve

Esta guía describe el recorrido normal de una persona que utiliza el sistema para revisar un correo sospechoso.

## Antes de comenzar

Inicia Docker, Ollama y los servicios del proyecto. Abre la Production URL local del Form Trigger desde el mismo equipo en el que se ejecutan los servicios.

La URL de producción debe copiarse directamente desde el nodo Form Trigger. No publiques enlaces de prueba ni URLs que incluyan firmas temporales.

## Analizar un correo

1. Abre el formulario local.
2. Selecciona un único archivo con extensión `.eml`.
3. Envía el formulario.
4. Espera a que finalice el procesamiento.
5. Lee la clasificación, el nivel de riesgo, los indicadores, la explicación, las acciones y las limitaciones.

## Interpretar las categorías

- `PHISHING`: existen evidencias consistentes que el modelo interpreta como intento de engaño.
- `SOSPECHOSO`: la evidencia justifica comprobaciones adicionales.
- `SIN_INDICIOS`: el análisis no encontró señales suficientes. No certifica legitimidad.
- `NO_CLASIFICADO` / `NO_DETERMINADO`: el análisis no pudo completarse y no debe interpretarse como seguro.

## Recomendaciones de uso

- Utiliza muestras sintéticas para demostraciones.
- No cargues correos personales o laborales sin autorización y sin una política de manejo de datos apropiada.
- No abras enlaces ni adjuntos del mensaje para “comprobar” la conclusión.
- Verifica solicitudes sensibles mediante un canal oficial independiente.
- Trata la salida de Qwen como una hipótesis explicada, no como veredicto.
