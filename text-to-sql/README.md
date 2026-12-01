# Text-to-SQL — Buscador en Lenguaje Natural sobre SQLite

Aplicación web en desarrollo que traduce preguntas en lenguaje natural a consultas `SELECT` sobre una base de datos SQLite y muestra los resultados en pantalla.

## Estructura
- `db_init.py`: crea la tabla `gastos` e inserta datos iniciales de ejemplo.
- `sql_engine.py`: valida que solo se ejecuten consultas `SELECT` y traduce preguntas usando Gemini (`GEMINI_API_KEY`) o un fallback local.
- `app.py`: servidor HTTP en Python con endpoints `/api/query` y `/api/gastos`.
- `static/`: interfaz web (`index.html`, `style.css`, `app.js`).

## Ejecución local
```bash
python app.py