# NOTES

Messy working notes. The official plan lives in `PLAN.md`.

## Activity 1: Inventory (Prompt A answer from the agent)

### 1) What the app does for a user

A read-only JSON API for school data. You can see every student with their subject and teacher, every teacher with their students, and every subject with its teacher and students. There is no UI and no way to add, edit or delete anything.

### 2) Main folders / files

| Path                                           | Purpose                                            |
| ---------------------------------------------- | -------------------------------------------------- |
| `app.py`                                       | The whole Flask app: DB connection, models, routes |
| `school.sql`                                   | Creates the 3 tables and loads the CSVs            |
| `students.csv`, `teachers.csv`, `subjects.csv` | Seed data (15 students, 5 teachers, 5 subjects)    |
| `requirements.txt`                             | Python packages                                    |
| `README.md`                                    | Setup + endpoint docs                              |
| `venv/`                                        | Virtual environment (not in git)                   |
| `text.txt`                                     | Old scratch notes (not in git)                     |

No subfolders for routes/models. Everything is in one file.

### 3) Flask routes

| Method | Path        | Returns                                              | Where        |
| ------ | ----------- | ---------------------------------------------------- | ------------ |
| GET    | `/`         | `{"message": "School API is running"}`               | `app.py:71`  |
| GET    | `/students` | 15 students, each with `class{subject, teacher}`     | `app.py:77`  |
| GET    | `/teachers` | 5 teachers, each with `subject{subject, students[]}` | `app.py:96`  |
| GET    | `/subjects` | 5 subjects, each with `teacher` and `students[]`     | `app.py:114` |

### 4) Models / tables

| Model (`app.py`)        | Table (`school.sql`)         | Key columns                                                          |
| ----------------------- | ---------------------------- | -------------------------------------------------------------------- |
| `Subject` (`app.py:21`) | `subjects` (`school.sql:12`) | `id`, `name`                                                         |
| `Teacher` (`app.py:37`) | `teachers` (`school.sql:18`) | `id`, `first_name`, `last_name`, `age`, `subject_id` → `subjects.id` |
| `Student` (`app.py:53`) | `students` (`school.sql:27`) | `id`, `first_name`, `last_name`, `age`, `subject_id` → `subjects.id` |

### 5) How to start (per README)

```bash
source venv/bin/activate
createdb school                # first time only
psql -d school -f school.sql   # first time only / to reset data
python app.py                  # http://localhost:8000
```

### Unclear / things to watch

- DB connection string is hardcoded in `app.py:10` (`postgresql+psycopg://localhost/school`), not read from an env var.
- One teacher per subject is assumed in the JSON (`Subject.teacher` returns the first teacher), but the DB allows several.
- Folder is `venv`, not `.venv` like the lab examples.
- Port 8000 is hardcoded in `app.py:130`.

## Verification by hand (do this yourself)

- [x] Opened `app.py` and confirmed the route at line 77 (`/students`)
- [x] Opened `app.py` and confirmed the route at line 114 (`/subjects`)
- [x] `curl -i http://localhost:8000/students` → 200, JSON
- [x] `curl -i http://localhost:8000/subjects` → 200, JSON
- [x] CORS baseline: `curl -si -H "Origin: http://localhost:5173" http://localhost:8000/students | grep -i access-control` → status 200, but **no** `Access-Control-Allow-Origin` header (expected before Flask-CORS; a browser at :5173 would be blocked). Re-run on Day 3 to prove the fix.

Corrections to the agent's inventory:

-

## Supervisor pass (Activity 3)

-
