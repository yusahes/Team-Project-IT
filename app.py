import os, sqlite3
from contextlib import closing
from flask import Flask, jsonify, request

STATUSES = ("todo", "doing", "done")
BASE = os.path.dirname(os.path.abspath(__file__))

def create_app(db_path=None):
    app = Flask(__name__, static_folder="static")
    path = db_path or os.environ.get("DB_PATH", os.path.join(BASE, "tasks.db"))

    def query(sql, args=()):
        with closing(sqlite3.connect(path)) as con, con:
            con.row_factory = sqlite3.Row
            cur = con.execute(sql, args)
            return [dict(r) for r in cur.fetchall()], cur.lastrowid, cur.rowcount

    query("""CREATE TABLE IF NOT EXISTS tasks(
        id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
        assignee TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'todo')""")

    def error(message, code=400):
        return jsonify(error=message), code

    def validate(data, partial=False):
        if not isinstance(data, dict):
            return None, "JSON object required"
        clean = {}
        for key, limit in (("title", 120), ("assignee", 40)):
            if key in data:
                value = data[key]
                if not isinstance(value, str) or len(value.strip()) > limit:
                    return None, f"{key} must be text up to {limit} characters"
                clean[key] = value.strip()
        if "status" in data:
            if data["status"] not in STATUSES:
                return None, "invalid status"
            clean["status"] = data["status"]
        if (not partial or "title" in clean) and not clean.get("title"):
            return None, "title is required"
        if not clean:
            return None, "nothing to change"
        return clean, None

    def find(task_id):
        rows = query("SELECT * FROM tasks WHERE id=?", (task_id,))[0]
        return rows[0] if rows else None

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    @app.get("/api/tasks")
    def list_tasks():
        return jsonify(query("SELECT * FROM tasks ORDER BY id")[0])

    @app.post("/api/tasks")
    def create_task():
        data, problem = validate(request.get_json(silent=True))
        if problem:
            return error(problem)
        _, new_id, _ = query("INSERT INTO tasks(title,assignee,status) VALUES(?,?,?)",
            (data["title"], data.get("assignee", ""), data.get("status", "todo")))
        return jsonify(find(new_id)), 201

    @app.patch("/api/tasks/<int:task_id>")
    def update_task(task_id):
        if not find(task_id):
            return error("not found", 404)
        data, problem = validate(request.get_json(silent=True), partial=True)
        if problem:
            return error(problem)
        # column names come only from the whitelist in validate()
        columns = ",".join(f"{k}=?" for k in data)
        query(f"UPDATE tasks SET {columns} WHERE id=?", (*data.values(), task_id))
        return jsonify(find(task_id))

    @app.delete("/api/tasks/<int:task_id>")
    def delete_task(task_id):
        if not query("DELETE FROM tasks WHERE id=?", (task_id,))[2]:
            return error("not found", 404)
        return "", 204

    return app

app = create_app()

if __name__ == "__main__":
    app.run(port=5000)
