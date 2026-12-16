# Lista de control previa a la publicación

Este documento sirve para marcar las verificaciones realizadas en la instalación final. No marques un punto solo porque aparezca en una guía: ejecútalo y conserva evidencia sin datos privados.

- [ ] `docker compose config --quiet` termina sin errores.
- [ ] `docker compose ps` muestra n8n activo y la API healthy.
- [ ] `/salud` responde correctamente.
- [ ] Ollama muestra el modelo esperado.
- [ ] Las pruebas actuales terminan con `OK` en Python 3.12.16.
- [ ] El workflow funciona mediante Production URL local.
- [ ] Se probaron una muestra con señales de phishing, una ambigua y una legítima.
- [ ] Los errores críticos de Python/Ollama no se presentan como `SIN_INDICIOS`.
- [ ] El workflow JSON se exportó desde la instancia real.
- [ ] El JSON se revisó para eliminar datos de ejecuciones, firmas, secretos y valores privados.
- [ ] El JSON se importó en una instancia limpia.
- [ ] La política de retención de ejecuciones se comprobó en n8n.
- [ ] El host solo publica los servicios en loopback.
- [ ] `.gitignore` se comprobó contra el contenido real.
- [ ] No hay correos reales, adjuntos privados, bases de datos ni respaldos en los archivos preparados.
- [ ] Se inspeccionó el historial antes de hacer público el repositorio.
- [ ] La documentación y las capturas corresponden al comportamiento real.
