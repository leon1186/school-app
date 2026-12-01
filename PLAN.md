# Week 3 Plan

## Current system
- **App purpose:** Read-only JSON API for school data: students, teachers, and the subjects that link them.
- **Main routes:** `GET /` (health), `GET /students`, `GET /teachers`, `GET /subjects` (all in `app.py`).
- **Models/tables:** `Subject` / `subjects`, `Teacher` / `teachers`, `Student` / `students`. Teachers and students each belong to one subject via `subject_id` → `subjects.id`.
- **How to run:** `source venv/bin/activate` → `psql -d school -f school.sql` (first time) → `python app.py` → `http://localhost:8000`.
- **What a user still cannot do in a browser:** Anything beyond reading raw JSON. There is no UI, no way to look up one student, and no way to add, edit or remove a student. Nothing is spoken aloud.
