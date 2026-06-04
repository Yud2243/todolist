from flask import Flask, render_template, request, redirect
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'todo.db')


# format tanggal
def format_datetime(dt):
    if not dt:
        return ""

    try:
        d = datetime.fromisoformat(dt)
        return d.strftime("%A, %d %B %Y %H:%M")
    except:
        return dt


# init database
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # buat tabel
    c.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL
        )
    """)

    # cek kolom
    c.execute("PRAGMA table_info(todos)")
    columns = [col[1] for col in c.fetchall()]

    if 'done' not in columns:
        c.execute(
            "ALTER TABLE todos ADD COLUMN done INTEGER DEFAULT 0"
        )

    if 'due_date' not in columns:
        c.execute(
            "ALTER TABLE todos ADD COLUMN due_date TEXT"
        )

    conn.commit()
    conn.close()


# halaman utama
@app.route('/')
def index():

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # tugas belum selesai
    c.execute("""
        SELECT * FROM todos
        WHERE done = 0
        ORDER BY id DESC
    """)
    todos = c.fetchall()

    # tugas selesai
    c.execute("""
        SELECT * FROM todos
        WHERE done = 1
        ORDER BY id DESC
    """)
    completed_todos = c.fetchall()

    conn.close()

    # format tanggal
    todos = [
        (
            t[0],
            t[1],
            t[2],
            format_datetime(t[3])
        )
        for t in todos
    ]

    completed_todos = [
        (
            t[0],
            t[1],
            t[2],
            format_datetime(t[3])
        )
        for t in completed_todos
    ]

    return render_template(
        'index.html',
        todos=todos,
        completed_todos=completed_todos
    )


# tambah task
@app.route('/add', methods=['POST'])
def add():

    task = request.form['task']
    due_date = request.form.get('due_date')

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute(
        """
        INSERT INTO todos (task, due_date)
        VALUES (?, ?)
        """,
        (task, due_date)
    )

    conn.commit()
    conn.close()

    return redirect('/')


# hapus task
@app.route('/delete/<int:id>')
def delete(id):

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute(
        "DELETE FROM todos WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/')


# checklist selesai
@app.route('/toggle/<int:id>')
def toggle(id):

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
        UPDATE todos
        SET done =
        CASE
            WHEN done = 1 THEN 0
            ELSE 1
        END
        WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect('/')


# edit task
@app.route('/edit/<int:id>', methods=['POST'])
def edit(id):

    new_task = request.form['task']

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute(
        "UPDATE todos SET task=? WHERE id=?",
        (new_task, id)
    )

    conn.commit()
    conn.close()

    return redirect('/')


if __name__ == '__main__':
    init_db()
    app.run(debug=True)