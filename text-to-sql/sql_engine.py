import json
import os
import re
import urllib.error
import urllib.request

FORBIDDEN_SQL = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|ATTACH|DETACH|PRAGMA|REPLACE|TRUNCATE|VACUUM)\b",
    re.IGNORECASE,
)

TABLE_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def normalize_table_name(raw_table: str | None) -> str:
    if not raw_table:
        return "name_de_tu_tabla"
    cleaned = raw_table.strip()
    if not cleaned:
        return "name_de_tu_tabla"
    # Limpia espacios o caracteres raros dejando un identificador seguro
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", cleaned)
    if not TABLE_NAME_RE.match(cleaned):
        return "name_de_tu_tabla"
    return cleaned


def sanitize_sql(raw_sql: str, table_name: str) -> str:
    cleaned = raw_sql.strip()
    cleaned = re.sub(r"^```(?:sql)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned).strip()
    cleaned = cleaned.rstrip(";").strip()

    if not cleaned:
        raise ValueError("La consulta SQL generada está vacía.")

    upper = cleaned.upper()
    if not (upper.startswith("SELECT") or upper.startswith("WITH")):
        raise ValueError("Solo se permiten consultas de lectura SELECT.")

    if FORBIDDEN_SQL.search(cleaned):
        raise ValueError("La consulta contiene palabras clave SQL no permitidas.")

    if "LIMIT" not in upper:
        cleaned = f"{cleaned} LIMIT 50"

    # Si el usuario no indicó tabla, aseguramos usar 'name_de_tu_tabla'
    if table_name == "name_de_tu_tabla":
        cleaned = re.sub(
            r"\bFROM\s+[A-Za-z_][A-Za-z0-9_]*\b",
            f"FROM {table_name}",
            cleaned,
            count=1,
            flags=re.IGNORECASE,
        )

    return cleaned


def _fallback_question_to_sql(question: str, table_name: str) -> tuple[str, str]:
    q = question.lower().strip()

    year_match = re.search(r"\b(19\d{2}|20\d{2})\b", q)
    where_clauses: list[str] = []

    if year_match:
        anio = year_match.group(1)
        where_clauses.append(f"anio = {anio}")

    if any(k in q for k in ("cuánto", "cuanto", "total", "suma", "cuántas", "cuantas", "cantidad")):
        if any(k in q for k in ("cuántas", "cuantas", "cantidad", "cuántos", "cuantos")):
            sql = f"SELECT COUNT(*) AS total_registros FROM {table_name}"
        else:
            sql = f"SELECT SUM(monto) AS total FROM {table_name}"
    else:
        sql = f"SELECT * FROM {table_name}"

    if where_clauses:
        sql = f"{sql} WHERE {' AND '.join(where_clauses)}"

    return sql, "Fallback local (sin GEMINI_API_KEY)"


def _gemini_question_to_sql(question: str, table_name: str, api_key: str) -> tuple[str, str]:
    contexto_tabla = (
        f"Usa exactamente el nombre de tabla `{table_name}` en la consulta."
        if table_name != "name_de_tu_tabla"
        else "Como no se especificó una tabla, usa exactamente `name_de_tu_tabla` como nombre de tabla."
    )

    prompt = (
        "Eres SQLMind, un asistente que traduce preguntas en lenguaje natural a una consulta SQL SELECT estándar. "
        "Responde ÚNICAMENTE con la consulta SQL SELECT (sin explicaciones, sin markdown ni punto y coma final). "
        "Usa nombres de columnas y alias en el mismo idioma que la pregunta del usuario (por ejemplo, si pregunta en español, usa nombres como precio, color, estado, nombre). "
        "No incluyas sentencias de modificación ni borrado.\n"
        f"{contexto_tabla}\n"
        f"Pregunta: {question}"
    )

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={api_key}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.1},
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return sanitize_sql(text, table_name), "Gemini API"
    except (urllib.error.URLError, KeyError, IndexError, ValueError):
        return _fallback_question_to_sql(question, table_name)


def translate_question_to_sql(question: str, table_name: str | None = None) -> dict:
    if not question or not question.strip():
        raise ValueError("Escribe una pregunta o consulta en lenguaje natural.")

    resolved_table = normalize_table_name(table_name)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if api_key:
        sql_query, engine_mode = _gemini_question_to_sql(question.strip(), resolved_table, api_key)
    else:
        sql_query, engine_mode = _fallback_question_to_sql(question.strip(), resolved_table)

    sql_query = sanitize_sql(sql_query, resolved_table)

    return {
        "question": question.strip(),
        "table_name": resolved_table,
        "sql": sql_query,
        "engine": engine_mode,
        "note": (
            "Revisa los nombres de columnas según tu estructura real y reemplaza 'name_de_tu_tabla' si dejaste el campo vacío."
        ),
    }