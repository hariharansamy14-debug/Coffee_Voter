import os
import sqlite3
from contextlib import contextmanager

from flask import Flask, abort, jsonify, render_template

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
COFFEES = ["Espresso", "Cappuccino", "Latte", "Cold Brew", "Mocha", "South Indian Filter Coffee"]
MAX_SQLITE_INT = 2**63 - 1


def create_app(db_path=None):
    app = Flask(__name__)
    db_path = db_path or os.environ.get("DATABASE_PATH") or os.path.join(BASE_DIR, "data", "coffee.db")
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)

    @contextmanager
    def database():
        conn = sqlite3.connect(db_path, timeout=10)
        conn.row_factory = sqlite3.Row
        try:
            with conn:  # commits on success, rolls back on error
                yield conn
        finally:
            conn.close()

    with database() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS items (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   name TEXT NOT NULL UNIQUE,
                   votes INTEGER NOT NULL DEFAULT 0
               )"""
        )
        # Unique names mean restarts never reset or duplicate rows.
        conn.executemany(
            "INSERT OR IGNORE INTO items (name) VALUES (?)",
            [(name,) for name in COFFEES],
        )

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/items")
    def list_items():
        with database() as conn:
            rows = conn.execute("SELECT id, name, votes FROM items ORDER BY votes DESC, id").fetchall()
        response = jsonify([dict(row) for row in rows])
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.post("/items/<int:item_id>/vote")
    def vote(item_id):
        if item_id > MAX_SQLITE_INT:
            abort(404)
        with database() as conn:
            # The increment happens inside SQLite, so concurrent votes are not lost.
            cursor = conn.execute("UPDATE items SET votes = votes + 1 WHERE id = ?", (item_id,))
            if cursor.rowcount == 0:
                abort(404)
            row = conn.execute("SELECT id, name, votes FROM items WHERE id = ?", (item_id,)).fetchone()
        return jsonify(dict(row))

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify(error="Item not found"), 404

    return app


app = create_app()

if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", 8000)))
