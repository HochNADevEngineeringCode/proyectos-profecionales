import json
import os
import re
import sqlite3
import urllib.request
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

DB_PATH = "smartbrief.db"


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS analisis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                resumen TEXT NOT NULL,
                tareas_json TEXT NOT NULL,
                prioridad TEXT NOT NULL CHECK(prioridad IN ('Alta', 'Media', 'Baja')),
                fecha_limite TEXT,
                fecha_creacion TEXT NOT NULL
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_analisis_prioridad ON analisis(prioridad)")


def estructurar_con_ia(texto: str) -> dict:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if api_key:
        prompt = f"""
        Analiza el siguiente texto y devuelve ÚNICAMENTE un objeto JSON válido con esta estructura exacta:
        {{
          "titulo": "Título breve y claro (máx 6 palabras)",
          "resumen": "Resumen ejecutivo en exactamente 2 líneas claras y accionables.",
          "tareas": ["Tarea accionable 1", "Tarea accionable 2", "Tarea accionable 3"],
          "prioridad": "Alta" | "Media" | "Baja",
          "fecha_limite": "YYYY-MM-DD o 'Sin fecha definida'"
        }}
        Texto: {texto}
        """
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
        payload = json.dumps({
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"}
        }).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(raw_text)

    # Fallback local inteligente (funciona sin API key al instante)
    oraciones = [s.strip() for s in re.split(r"[.\n]+", texto) if len(s.strip()) > 8]
    titulo = (oraciones[0][:48] + "...") if oraciones and len(oraciones[0]) > 48 else (oraciones[0] if oraciones else "Análisis rápido")
    resumen = ". ".join(oraciones[:2]) + ("." if oraciones else "Texto procesado y estructurado.")
    tareas = [s.capitalize() for s in oraciones[1:5]] or ["Revisar puntos clave del texto", "Definir próximos pasos"]

    texto_lower = texto.lower()
    if any(w in texto_lower for w in ["urgente", "hoy", "crítico", "inmediato", "entrega", "error"]):
        prioridad = "Alta"
    elif any(w in texto_lower for w in ["pronto", "semana", "revisar", "pendiente"]):
        prioridad = "Media"
    else:
        prioridad = "Baja"

    return {
        "titulo": titulo,
        "resumen": resumen,
        "tareas": tareas,
        "prioridad": prioridad,
        "fecha_limite": "Sin fecha definida",
    }


class SmartBriefHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory="static", **kwargs)

    def _send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/analisis":
            params = parse_qs(parsed.query)
            prioridad = params.get("prioridad", ["Todas"])[0]
            q = params.get("q", [""])[0].strip()

            query = "SELECT id, titulo, resumen, tareas_json, prioridad, fecha_limite, fecha_creacion FROM analisis WHERE 1=1"
            args = []
            if prioridad in ("Alta", "Media", "Baja"):
                query += " AND prioridad = ?"
                args.append(prioridad)
            if q:
                query += " AND (titulo LIKE ? OR resumen LIKE ?)"
                args.extend([f"%{q}%", f"%{q}%"])
            query += " ORDER BY id DESC"

            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute(query, args).fetchall()

            resultados = []
            for r in rows:
                item = dict(r)
                item["tareas"] = json.loads(item.pop("tareas_json"))
                resultados.append(item)
            return self._send_json(resultados)

        return super().do_GET()

    def do_POST(self):
        if self.path == "/api/estructurar":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            texto = body.get("texto", "").strip()
            if not texto:
                return self._send_json({"error": "El texto no puede estar vacío."}, 400)

            resultado = estructurar_con_ia(texto)
            ahora = datetime.now().strftime("%Y-%m-%d %H:%M")

            with sqlite3.connect(DB_PATH) as conn:
                cur = conn.execute(
                    """
                    INSERT INTO analisis (titulo, resumen, tareas_json, prioridad, fecha_limite, fecha_creacion)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        resultado["titulo"],
                        resultado["resumen"],
                        json.dumps(resultado["tareas"], ensure_ascii=False),
                        resultado["prioridad"],
                        resultado.get("fecha_limite", "Sin fecha definida"),
                        ahora,
                    ),
                )
                resultado["id"] = cur.lastrowid
                resultado["fecha_creacion"] = ahora

            return self._send_json(resultado, 201)

        self.send_error(404)

    def do_DELETE(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/analisis/"):
            try:
                item_id = int(parsed.path.split("/")[-1])
            except ValueError:
                return self._send_json({"error": "ID inválido"}, 400)

            with sqlite3.connect(DB_PATH) as conn:
                cur = conn.execute("DELETE FROM analisis WHERE id = ?", (item_id,))
                if cur.rowcount == 0:
                    return self._send_json({"error": "Registro no encontrado"}, 404)

            return self._send_json({"deleted": True, "id": item_id})

        self.send_error(404)


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 8000))
    server = ThreadingHTTPServer(("127.0.0.1" if "PORT" not in os.environ else "0.0.0.0", port), SmartBriefHandler)
    print(f"SmartBrief activo en http://127.0.0.1:{port}")
    server.serve_forever()