from datetime import datetime
from flask import Flask, request, render_template, redirect, url_for
import sqlite3

app = Flask(__name__)
FILE = "notes.json"

# Connect to database
def get_db_connection():
    conn=sqlite3.connect("notes.db")
    conn.row_factory=sqlite3.Row
    return conn

# Create table if not exists
def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

create_table()

# Home page
@app.route("/", methods=["GET", "POST"])
def home():
    conn = get_db_connection()

    if request.method == "POST":
        text = request.form.get("note")

        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        conn.execute(
            "INSERT INTO notes (text, created_at) VALUES (?, ?)",
            (text, created_at)
        )
        conn.commit()

    notes = conn.execute(
        "SELECT * FROM notes"
    ).fetchall()

    conn.close()

    return render_template("index.html", notes=notes)

# Delete note
@app.route("/delete/<int:note_id>")
def delete(note_id):
    conn = get_db_connection()

    conn.execute(
        "DELETE FROM notes WHERE id = ?",
        (note_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("home"))

# Edit note
@app.route("/edit/<int:note_id>", methods=["GET", "POST"])
def edit(note_id):
    conn = get_db_connection()

    note = conn.execute(
        "SELECT * FROM notes WHERE id = ?",
        (note_id,)
    ).fetchone()

    if note is None:
        return "Note not found"

    if request.method == "POST":
        new_text = request.form.get("note")

        conn.execute(
            "UPDATE notes SET text = ? WHERE id = ?",
            (new_text, note_id)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("home"))

    conn.close()

    return render_template("edit.html", note=note)

if __name__ == "__main__":
    app.run(debug=True)