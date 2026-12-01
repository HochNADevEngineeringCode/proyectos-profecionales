import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "gastos.db"


def init_db(db_path: Path = DB_PATH) -> None:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS gastos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            categoria TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            monto REAL NOT NULL,
            metodo_pago TEXT NOT NULL
        )
    """)

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_gastos_fecha ON gastos(fecha)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_gastos_categoria ON gastos(categoria)")

    cursor.execute("SELECT COUNT(*) FROM gastos")
    count = cursor.fetchone()[0]

    if count == 0:
        datos_iniciales = [
            ("2026-11-03", "comida", "Compra en almacén y verduras", 18500.0, "Transferencia"),
            ("2026-11-06", "transporte", "Carga de combustible / transporte", 24000.0, "Efectivo"),
            ("2026-11-11", "comida", "Almuerzo y panadería", 9200.0, "Débito"),
            ("2026-11-15", "hogar", "Artículos de limpieza y focos LED", 14300.0, "Transferencia"),
            ("2026-11-19", "comida", "Cena y bebidas", 15800.0, "Efectivo"),
            ("2026-11-24", "tecnologia", "Cable USB-C y adaptador", 19500.0, "Débito"),
            ("2026-11-28", "comida", "Mercado semanal", 27400.0, "Transferencia"),
            ("2026-12-01", "comida", "Desayuno y mate / café", 5600.0, "Efectivo"),
            ("2026-12-01", "servicios", "Internet y hosting", 22000.0, "Transferencia"),
        ]
        cursor.executemany(
            """
            INSERT INTO gastos (fecha, categoria, descripcion, monto, metodo_pago)
            VALUES (?, ?, ?, ?, ?)
            """,
            datos_iniciales,
        )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print(f"Base de datos lista en: {DB_PATH}")