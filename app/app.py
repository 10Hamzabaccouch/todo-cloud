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
    font-family: "Segoe UI", system-ui, Arial, sans-serif;
    color: #e8ecff;
    background:
      radial-gradient(circle at 100% 0%, rgba(0,200,255,0.55) 0%, transparent 35%),
      radial-gradient(circle at 90% 100%, rgba(70,30,230,0.65) 0%, transparent 45%),
      radial-gradient(circle at 0% 100%, rgba(120,30,160,0.35) 0%, transparent 40%),
      radial-gradient(rgba(255,255,255,0.07) 1px, transparent 1.2px) 0 0 / 5px 5px,
      linear-gradient(135deg, #0b0a1f, #14102e);
    background-attachment: fixed;
    display: flex;
    justify-content: center;
    align-items: flex-start;
    padding: 48px 16px;
  }
  .card {
    width: 100%;
    max-width: 600px;
    padding: 32px;
    border-radius: 20px;
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.14);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    box-shadow: 0 20px 50px rgba(0,0,0,0.45);
    animation: appear 0.6s ease;
  }
  @keyframes appear {
    from { opacity: 0; transform: translateY(14px); }
    to { opacity: 1; transform: translateY(0); }
  }
  h1 {
    margin: 0 0 6px;
    font-size: 30px;
    background: linear-gradient(90deg, #7fd8ff, #9d8bff);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
  }
  .sub { margin: 0 0 24px; color: #9aa3d6; font-size: 14px; letter-spacing: 0.5px; }
  form { display: flex; gap: 10px; margin-bottom: 24px; }
  input[name="title"] {
    flex: 1;
    padding: 12px 14px;
    border-radius: 10px;
    border: 1px solid rgba(255,255,255,0.18);
    background: rgba(255,255,255,0.07);
    color: #fff;
    font-size: 15px;
    outline: none;
    transition: border-color 0.2s, box-shadow 0.2s;
  }
  input[name="title"]::placeholder { color: #8e97c9; }
  input[name="title"]:focus {
    border-color: #00c3ff;
    box-shadow: 0 0 0 3px rgba(0,195,255,0.25);
  }
  button {
    padding: 12px 22px;
    border: none;
    border-radius: 10px;
    background: linear-gradient(135deg, #00b4ff, #5a3df0);
    color: #fff;
    font-size: 15px;
    font-weight: 600;
    cursor: pointer;
    transition: transform 0.15s, box-shadow 0.15s;
  }
  button:hover { transform: translateY(-2px); box-shadow: 0 8px 20px rgba(0,180,255,0.35); }
  ul { list-style: none; padding: 0; margin: 0; }
  li {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 14px 16px;
    margin-bottom: 10px;
    background: rgba(255,255,255,0.07);
    border-left: 4px solid #00c3ff;
    border-radius: 10px;
    transition: transform 0.15s, background 0.15s;
  }
  li:hover { transform: translateX(4px); background: rgba(255,255,255,0.11); }
  li.done { border-left-color: #2ecc71; }
  li.done span:first-child { text-decoration: line-through; color: #7d86b5; }
  .actions { display: flex; gap: 6px; flex-shrink: 0; }
  .actions a {
    text-decoration: none;
    font-size: 13px;
    padding: 6px 12px;
    border-radius: 8px;
    color: #fff;
    transition: filter 0.15s;
  }
  .actions a:hover { filter: brightness(1.2); }
  .ok { background: linear-gradient(135deg, #1fb86a, #12945a); }
  .del { background: linear-gradient(135deg, #f0405a, #c92a45); }
  .empty { justify-content: center; color: #8e97c9; border-left: none; }
  .count { margin-top: 18px; font-size: 13px; color: #9aa3d6; text-align: right; }
  @media (max-width: 480px) {
    .card { padding: 22px; }
    form { flex-direction: column; }
    li { flex-direction: column; align-items: flex-start; }
  }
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
