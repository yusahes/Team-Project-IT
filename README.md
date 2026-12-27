
Daria Dolzhenko 79825
Andrii Kryvonosiuk 79756

A shared task board: add tasks, assign them, move them between To do / In progress / Done.

**Live application:** https://yusahe.pythonanywhere.com/


## Architecture
Browser (HTML + JavaScript) → REST API (Python, Flask) → SQLite file

- `app.py`: routes, validation, database access
- `static/index.html`: user interface
- `tests/test_api.py`: API tests

Table `tasks`: `id`, `title` (max 120), `assignee` (max 40), `status` (todo, doing, done).

## REST API
| Method | Path | Body | Result |
|---|---|---|---|
| GET | /api/tasks | | 200, list |
| POST | /api/tasks | title, assignee?, status? | 201 / 400 |
| PATCH | /api/tasks/{id} | any of the fields | 200 / 400 / 404 |
| DELETE | /api/tasks/{id} | | 204 / 404 |

## Setup
    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python app.py                  # http://localhost:5000
    python -m unittest discover -s tests -t .

## Deployment (PythonAnywhere)
1. Clone the repository in a Bash console.
2. Create a virtualenv and install `requirements.txt`.
3. Web → Add a new web app → Manual configuration; set the virtualenv path.
4. In the WSGI file add the project folder to `sys.path`, then `from app import app as application`.
5. Reload and open the URL.

## Screenshots
<img width="1246" height="571" alt="image" src="https://github.com/user-attachments/assets/63bc1280-2609-4594-815f-7e3b02ec161f" />



## Known limitations
No user accounts: anyone with the URL can edit the board.

## Team contributions
| Member | Contribution | Pull Requests |
| Daria Dolzhenko | Repository setup, deployment on PythonAnywhere, screenshots | no PR (direct commits) |
| Andrii Kryvonosiuk | Moved API tests into tests/ folder and ran them | #1 |
