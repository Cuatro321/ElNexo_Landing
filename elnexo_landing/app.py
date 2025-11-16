import os
import sqlite3
from flask import Flask, render_template, jsonify

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "stats.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Crea tabla y filas de contadores si no existen."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stats (
            name TEXT PRIMARY KEY,
            value INTEGER NOT NULL
        )
    """)
    for key in ("visits", "signups"):
        cur.execute(
            "INSERT OR IGNORE INTO stats (name, value) VALUES (?, 0)",
            (key,)
        )
    conn.commit()
    conn.close()


def increment(counter_name):
    init_db()
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "UPDATE stats SET value = value + 1 WHERE name = ?",
        (counter_name,)
    )
    conn.commit()
    conn.close()


def get_stats():
    init_db()
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT name, value FROM stats")
    data = {row["name"]: row["value"] for row in cur.fetchall()}
    conn.close()
    return data


@app.route("/")
def index():
    # Cada vez que alguien entra a la landing => +1 viaje al Nexo
    increment("visits")
    stats = get_stats()
    return render_template(
        "index.html",
        visits=stats.get("visits", 0),
        signups=stats.get("signups", 0),
    )


@app.route("/registrar", methods=["POST"])
def registrar():
    # Al hacer clic en "Registrarme":
    #   - SOLO +1 registro (exploradores apuntados)
    #   - NO toca el contador de visitas
    increment("signups")
    stats = get_stats()
    # Devolvemos JSON, NO redirigimos, así no se recarga la página
    return jsonify(stats)


@app.route("/api/stats")
def api_stats():
    return jsonify(get_stats())


if __name__ == "__main__":
    app.run(debug=True)
