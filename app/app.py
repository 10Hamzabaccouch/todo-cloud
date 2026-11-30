import os
import time
import psycopg2
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "db"),
    "dbname": os.environ["POSTGRES_DB"],
    "user": os.environ["POSTGRES_USER"],
    "password": os.environ["POSTGRES_PASSWORD"],
}

def get_conn():
    for _ in range(10):
        try:
            return psycopg2.connect(**DB_CONFIG)
        except psycopg2.OperationalError:
            time.sleep(2)
    raise RuntimeError("Base de donnees inaccessible")

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id SERIAL PRIMARY KEY,
            title TEXT NOT NULL,
            done BOOLEAN DEFAULT FALSE
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

PAGE = PAGE = """
<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Todo Cloud</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0;
    min-height: 100vh;
    font-family: "Segoe UI", Arial, sans-serif;
    background: radial-gradient(circle at 50% 50%, #000510 0%, #020818 14%, transparent 48%), repeating-conic-gradient(from 0deg at 50% 50%, #2e8bff 0deg 1.2deg, #0a1a4a 1.2deg 4deg, #00c3ff 4deg 5deg, #02040f 5deg 9deg); background-attachment: fixed;
    display: flex;
    justify-content: center;
    align-items: flex-start;
    padding: 40px 16px;
  }
  .card {
    background: rgba(2,8,25,0.85); color: #fff; backdrop-filter: blur(6px);
    width: 100%;
    max-width: 560px;
    border-radius: 14px;
    padding: 28px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.25);
  }
  h1 { margin: 0 0 4px; color: #4da6ff; }
  .sub { margin: 0 0 20px; color: #bbb; font-size: 14px; }
  form { display: flex; gap: 8px; margin-bottom: 20px; }
  input[name="title"] {
    flex: 1;
    padding: 10px 12px;
    border: 1px solid #ccd;
    border-radius: 8px;
    font-size: 15px;
  }
  button {
    padding: 10px 18px;
    border: none;
    border-radius: 8px;
    background: #1e6fe0;
    color: #fff;
    font-size: 15px;
    cursor: pointer;
  }
  button:hover { background: #00a2ff; }
  ul { list-style: none; padding: 0; margin: 0; }
  li {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 14px;
    margin-bottom: 8px;
    background: rgba(255,255,255,0.08);
    border-radius: 8px;
  }
  li.done span { text-decoration: line-through; color: #999; }
  .actions a {
    text-decoration: none;
    font-size: 13px;
    padding: 5px 10px;
    border-radius: 6px;
    margin-left: 6px;
    color: #fff;
  }
  .ok { background: #28a745; }
  .del { background: #dc3545; }
  .empty { text-align: center; color: #999; padding: 16px 0; }
  .count { margin-top: 16px; font-size: 13px; color: #bbb; text-align: right; }
</style>
</head>
<body>
<div class="card">
  <h1>Ma liste de taches</h1>
  <p class="sub">Flask + PostgreSQL + Docker Compose</p>
  <form method="post" action="/add">
    <input name="title" placeholder="Nouvelle tache" required>
    <button type="submit">Ajouter</button>
  </form>
  <ul>
  {% for t in tasks %}
    <li class="{% if t[2] %}done{% endif %}">
      <span>{{ t[1] }}</span>
      <span class="actions">
        {% if not t[2] %}<a class="ok" href="/done/{{ t[0] }}">Fait</a>{% endif %}
        <a class="del" href="/delete/{{ t[0] }}">Supprimer</a>
      </span>
    </li>
  {% else %}
    <li class="empty">Aucune tache pour le moment.</li>
  {% endfor %}
  </ul>
  <div class="count">{{ tasks|length }} tache(s)</div>
</div>
</body>
</html>
"""

@app.route("/")
def index():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, title, done FROM tasks ORDER BY id")
    tasks = cur.fetchall()
    cur.close()
    conn.close()
    return render_template_string(PAGE, tasks=tasks)

@app.route("/add", methods=["POST"])
def add():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO tasks (title) VALUES (%s)", (request.form["title"],))
    conn.commit()
    cur.close()
    conn.close()
    return redirect("/")

@app.route("/done/<int:task_id>")
def done(task_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE tasks SET done = TRUE WHERE id = %s", (task_id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect("/")

@app.route("/delete/<int:task_id>")
def delete(task_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect("/")

init_db()
