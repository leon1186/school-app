# School API

A Flask + PostgreSQL REST API that serves school data: students, teachers, and the subjects that connect them. Each student studies one subject and each teacher teaches one subject, so the API can answer questions like "who teaches this student?" and "which students are in this teacher's class?".

## Tech Stack

- **Python 3** / **Flask** – web framework
- **Flask-SQLAlchemy** – ORM for defining models and querying the database
- **PostgreSQL** – relational database
- **psycopg 3** – PostgreSQL driver used by SQLAlchemy

## Project Structure

```
demo-flask/
├── app.py            # Flask app: DB connection, models, endpoints
├── school.sql        # Database schema + CSV data load
├── subjects.csv      # Subject data
├── teachers.csv      # Teacher data
├── students.csv      # Student data
├── requirements.txt  # Python dependencies
└── README.md
```

## Database Schema

Three tables. `subjects` is the parent table; `teachers` and `students` each reference it through a foreign key.

```
 students                subjects               teachers
┌────────────┐         ┌────────────┐         ┌────────────┐
│ id   (PK)  │         │ id   (PK)  │         │ id   (PK)  │
│ first_name │         │ name       │         │ first_name │
│ last_name  │   ┌────▶│            │◀────┐   │ last_name  │
│ age        │   │     └────────────┘     │   │ age        │
│ subject_id ├───┘                        └───┤ subject_id │
└────────────┘                                └────────────┘
```

| Table | Columns |
|---|---|
| `subjects` | `id` (PK), `name` (unique) |
| `teachers` | `id` (PK), `first_name`, `last_name`, `age`, `subject_id` → `subjects.id` |
| `students` | `id` (PK), `first_name`, `last_name`, `age`, `subject_id` → `subjects.id` |

A student's teacher is found through their shared subject.

## Setup

**Prerequisites:** Python 3.10+ and a running PostgreSQL server.

```bash
# 1. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create the database
createdb school

# 4. Build the tables and load the CSV data (run from the project folder)
psql -d school -f school.sql

# 5. Start the server
python app.py
```

The API runs at **http://localhost:8000**.

The connection string in `app.py` is `postgresql+psycopg://localhost/school`, which connects as your current OS user. Edit it if your database needs a username, password, or different host.

`school.sql` drops and recreates the tables, so it can be re-run at any time to reset the data.

## API Endpoints

All endpoints use the **GET** method and return `application/json`.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check |
| GET | `/students` | All students with their subject and teacher |
| GET | `/teachers` | All teachers with their subject and its students |
| GET | `/subjects` | All subjects with their teacher and enrolled students |

### `GET /students`

Returns every student, along with the class they take and who teaches it.

```bash
curl http://localhost:8000/students
```

```json
[
  {
    "id": 1,
    "first_name": "Sophia",
    "last_name": "Wright",
    "age": 30,
    "class": {
      "subject": "Mathematics",
      "teacher": "David Miller"
    }
  },
  {
    "id": 2,
    "first_name": "Anna",
    "last_name": "Robinson",
    "age": 21,
    "class": {
      "subject": "Mathematics",
      "teacher": "David Miller"
    }
  }
]
```

### `GET /teachers`

Returns every teacher, the subject they teach, and the students in that subject.

```bash
curl http://localhost:8000/teachers
```

```json
[
  {
    "first_name": "David",
    "last_name": "Miller",
    "age": 32,
    "subject": {
      "subject": "Mathematics",
      "students": [
        "Sophia Wright",
        "Anna Robinson",
        "Michael Brown"
      ]
    }
  },
  {
    "first_name": "Sarah",
    "last_name": "Johnson",
    "age": 35,
    "subject": {
      "subject": "History",
      "students": [
        "Ethan Wilson",
        "Isabella Moore",
        "Oliver Jones"
      ]
    }
  }
]
```

### `GET /subjects`

Returns every subject with the teacher who teaches it and the students enrolled. `teacher` is `null` if a subject has no teacher assigned.

```bash
curl http://localhost:8000/subjects
```

```json
[
  {
    "id": 1,
    "subject": "Mathematics",
    "teacher": "David Miller",
    "students": [
      "Sophia Wright",
      "Anna Robinson",
      "Michael Brown"
    ]
  },
  {
    "id": 2,
    "subject": "History",
    "teacher": "Sarah Johnson",
    "students": [
      "Ethan Wilson",
      "Isabella Moore",
      "Oliver Jones"
    ]
  }
]
```

| Field | Type | Description |
|---|---|---|
| `id` | integer | Subject ID |
| `subject` | string | Subject name |
| `teacher` | string or null | Full name of the subject's teacher |
| `students` | array of strings | Full names of enrolled students |

## Full Stack (Week 3): React + Flask + AWS Polly

A React website (Vite) now sits on top of the API. You can list, add, edit and delete students, browse subjects and teachers, and press **Listen** to hear a subject's class roster read aloud by AWS Polly.

React (Vite, :5173)  --fetch-->  Flask API (:8000)  -->  PostgreSQL "school"
                                    |
                                    +--boto3-->  AWS Polly  (MP3 back to the browser)

### New endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/students/<id>` | One student (404 if not found) |
| POST | `/students` | Add a student. Body: `{"first_name", "last_name", "age", "subject_id"}` → 201 |
| PUT | `/students/<id>` | Replace a student's fields (same body) → 200 |
| DELETE | `/students/<id>` | Remove a student → 204 |
| GET | `/subjects/<id>/speech` | The subject's roster read aloud by AWS Polly (MP3) |

Bad input returns `400` with `{"error": "..."}`; unknown ids return `404` with `{"error": "Not found"}`.

### AWS setup (once)

Run `aws configure` with an IAM user allowed to call `polly:SynthesizeSpeech`, region `us-east-1`.
Keys stay in `~/.aws/`; they are never in this repo. Flask calls Polly, so the browser never sees AWS keys.

### Run it (3 terminals)

```bash
# Terminal 1 - Flask API on http://localhost:8000
source venv/bin/activate
pip install -r requirements.txt
python app.py

# Terminal 2 - first time only: create the tables and load the CSVs
psql -d school -f school.sql

# Terminal 3 - React on http://localhost:5173
cd frontend
npm install
npm run dev

Open http://localhost:5173. Flask only accepts browser calls from that address (Flask-CORS).
