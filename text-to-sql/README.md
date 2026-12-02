# SQLMind — Generador de Consultas SQL con IA

Aplicación web educativa que transforma preguntas en lenguaje natural en consultas `SELECT` limpias y seguras, ideal para quienes están aprendiendo SQL o necesitan estructurar consultas rápidamente sin depender de una base de datos conectada.

![Vista principal de SQLMind](vista.jpg)

## Características principales

- **Traducción de lenguaje natural a SQL:** convierte preguntas libres en consultas `SELECT` estándar utilizando la **API de Gemini** (`gemini-2.5-flash`), con respaldo local automático si no se configura una API key.
- **Contexto de tabla opcional:** permite indicar el nombre de tu tabla o base de datos; si se deja vacío, utiliza automáticamente el marcador `name_de_tu_tabla`.
- **Arquitectura sin estado (Stateless):** no requiere bases de datos locales ni archivos `.db`, facilitando su despliegue en servidores gratuitos como Render.
- **Seguridad en consultas:** valida que únicamente se generen sentencias de lectura (`SELECT` / `WITH`), bloqueando comandos de modificación o borrado (`INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, etc.).
- **Interfaz moderna y responsiva:** diseño claro con ejemplos rápidos, explicación paso a paso y botón para copiar la consulta SQL generada en un clic.

## Estructura del proyecto

```text
SQLMind/
├── app.py              # Servidor HTTP en Python (librería estándar)
├── sql_engine.py       # Motor de traducción natural a SQL, sanitización y conexión con Gemini API
├── README.md           # Documentación del proyecto
├── vista.jpg           # Imagen de portada
└── static/
    ├── index.html      # Interfaz principal de SQLMind
    ├── style.css       # Estilos responsivos
    └── app.js          # Lógica del cliente y comunicación con /api/query