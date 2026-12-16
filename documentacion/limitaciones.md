# Limitaciones conocidas

1. **No es un filtro de correo en línea.** Analiza un archivo `.eml` que una persona entrega manualmente.
2. **No se conecta a Gmail, IMAP ni a servidores de correo.** La integración automática es una posible ampliación, no una función actual.
3. **No visita URLs.** El análisis de enlaces es estructural y no incluye reputación, DNS, sandbox ni navegación.
4. **No verifica SPF, DKIM o DMARC.** Extrae cabeceras y declaraciones, pero no realiza comprobaciones criptográficas ni consultas DNS.
5. **No ejecuta ni analiza dinámicamente adjuntos.** Solo extrae metadatos y hashes.
6. **La IA puede equivocarse.** Qwen puede omitir señales, inventar inferencias o clasificar incorrectamente.
7. **La validación JSON no valida la verdad del análisis.** Solo confirma que la respuesta cumple el esquema esperado.
8. **`SIN_INDICIOS` no equivale a legítimo.** No es una garantía de seguridad.
9. **El entorno es local.** No debe tratarse como un servicio multiusuario o expuesto a Internet sin rediseñar autenticación, transporte, aislamiento y retención.
10. **El tamaño y el contexto son limitados.** Los mensajes grandes pueden ser rechazados o truncados y el modelo puede no recibir toda la información.
