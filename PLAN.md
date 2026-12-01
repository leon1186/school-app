# Week 3 Plan

## Current system
- **App purpose:** Read-only JSON API for school data: students, teachers, and the subjects that link them.
- **Main routes:** `GET /` (health), `GET /students`, `GET /teachers`, `GET /subjects` (all in `app.py`).
- **Models/tables:** `Subject` / `subjects`, `Teacher` / `teachers`, `Student` / `students`. Teachers and students each belong to one subject via `subject_id` → `subjects.id`.
- **How to run:** `source venv/bin/activate` → `psql -d school -f school.sql` (first time) → `python app.py` → `http://localhost:8000`.
- **What a user still cannot do in a browser:** Anything beyond reading raw JSON. There is no UI, no way to look up one student, and no way to add, edit or remove a student. Nothing is spoken aloud.

## Requirements (must-have)
1. The Flask + PostgreSQL API stays the **system of record**. React never talks to the database directly.
2. A **React (Vite)** frontend running locally that can:
   - list students, teachers and subjects
   - view one student
   - add, edit and delete a student
3. A **"Listen" button** that uses **AWS Polly** to read a subject's class roster aloud
   (e.g. "Mathematics, taught by David Miller. Students: Sophia Wright, Anna Robinson, Michael Brown.").
4. AWS credentials never appear in the browser or in git.
5. Everything runs **locally**: Flask on `http://localhost:8000`, Vite on `http://localhost:5173`.

## Non-goals (this week)
- No Docker, EC2, Launch Templates, ASGs, or any cloud deploy (that's Week 4).
- No new backend framework (no FastAPI, Django, Node). Flask stays.
- No login / auth / user accounts.
- No create/edit/delete for **teachers** or **subjects**. They stay read-only (seeded by `school.sql`).
- No schema changes to the three tables.
- No UI styling framework decisions beyond "readable". Function before looks.
- No storing Polly audio files. Audio is generated on request and played, not saved.

## Architecture
```text
React (Vite, :5173)
   |  fetch() JSON
   v
Flask JSON API (:8000)  ---->  PostgreSQL (school)
   |  boto3 (server-side, local AWS profile)
   +----> AWS Polly  →  MP3 bytes back to React
```
- `frontend/` folder inside this repo holds the Vite app. Flask stays at the repo root.

## Decisions and alternatives

### A. API contract for the UI
| Purpose | Method + path | Exists? | Day 3 adds? |
|---|---|---|---|
| List students (with class + teacher) | `GET /students` | ✅ | — |
| List teachers (with students) | `GET /teachers` | ✅ | — |
| List subjects (with teacher + students) | `GET /subjects` | ✅ | — |
| Get one student | `GET /students/<id>` | ❌ | ✅ |
| Create student | `POST /students` | ❌ | ✅ |
| Update student | `PUT /students/<id>` | ❌ | ✅ |
| Delete student | `DELETE /students/<id>` | ❌ | ✅ |
| Roster audio for a subject | `GET /subjects/<id>/speech` | ❌ | Day 4 (see B) |

- **Request body for POST/PUT:** `{"first_name", "last_name", "age", "subject_id"}`
- **Responses:** `201` + new student on create, `200` on read/update, `204` on delete, `404` if id not found, `400` if a field is missing, `age <= 0`, or `subject_id` doesn't exist.
- **Choice:** write routes for **students only**.
  **Alternative:** full CRUD for students, teachers and subjects.
  **Why rejected:** triples Day 3 work and testing; students alone proves the full read/write loop.
- **Choice:** keep current paths (`/students`, not `/api/v1/students`).
  **Alternative:** move everything under `/api/v1/`.
  **Why rejected:** it would break the documented Week 2 contract and README for no benefit this week. Revisit if a second API version is ever needed.

### B. Polly placement
- **Choice: Flask proxy.** React calls `GET /subjects/<id>/speech`; Flask builds the sentence from the database, calls Polly with `boto3`, and returns `audio/mpeg`.
- **Alternative:** Browser SDK (React calls Polly directly with the AWS JS SDK).
- **Why rejected:** the browser would need AWS credentials, and anything shipped to the browser can be read in DevTools. A proxy keeps keys on the server and adds just one route.
- **Second choice:** the **server builds the text** from DB data, rather than accepting free text via `POST /speak {"text": ...}`.
  **Why:** the client can't make Polly say arbitrary things or run up cost with huge inputs.
- **Security notes:**
  - Credentials come from the local AWS profile (`aws configure` → `~/.aws/credentials`) or env vars, **never** from code.
  - `.gitignore` covers `.env`, `.env.*` and `frontend/.env*`. No AWS keys in any committed file.
  - The IAM user/role is limited to `polly:SynthesizeSpeech` where possible.
- **Voice/engine:** picked on Day 2 (default plan: `neural` engine, voice `Joanna`, region `us-east-1`).

### C. CORS (local dev)
- **Allowed origin:** `http://localhost:5173` only (not `*`).
- **Choice:** **Flask-CORS** on the Flask app, restricted to that origin.
- **Alternative:** Vite dev-server proxy (`/students` → `:8000`), so the browser sees one origin.
- **Why rejected (for now):** Flask-CORS makes the cross-origin rule explicit and is what the course practices. The Vite proxy is a fallback if CORS causes trouble.
- **Baseline (Day 1, verified):** a request with `Origin: http://localhost:5173` gets `200` but **no** `Access-Control-Allow-Origin` header, so a browser at `:5173` would be blocked today.
- **How we test:**
  1. `curl -si -H "Origin: http://localhost:5173" http://localhost:8000/students | grep -i access-control` → shows `Access-Control-Allow-Origin: http://localhost:5173` (empty output = not fixed yet)
  2. In the browser: open the React app → DevTools → **Network** tab → the request to `:8000/students` is `200` with no CORS error in the **Console**.

### D. Frontend location and tooling
- **Choice:** `frontend/` folder in this same repo, created with Vite's React template.
- **Alternative:** a separate repo for the frontend.
- **Why rejected:** one repo keeps the API contract and UI changes in the same commits/PRs; easier for a one-person week.

## Build order

### Day 2 (Polly practice: Console/CLI only, no app code)
- Voices / engines to try: `Joanna` and `Matthew` (neural), one standard voice for comparison; `mp3` output.
- Try with the CLI: `aws polly synthesize-speech --text "..." --voice-id Joanna --engine neural --output-format mp3 roster.mp3`
- Try one real roster sentence built from `/subjects` output.
- Notes to capture for Decision B:
  - Which voice/engine sounded best, and which region supports it
  - Any errors (credentials, region, engine not supported)
  - Confirm `aws sts get-caller-identity` works locally (proves credentials are set up for boto3)
  - Character limits / cost notes from the Polly docs

### Day 3 (Flask UI prep, then React)
1. **Phase 1 (Flask):** the first coding task below: student write routes + Flask-CORS.
2. **Phase 2 (React):** scaffold `frontend/` with Vite, build the screens below against the real API.

### Day 4
1. Add `GET /subjects/<id>/speech` (Flask → Polly) and the "Listen" button on the subject screen.
2. Error states in the UI (API down, 400 validation messages, Polly failure).
3. Update README: how to run Flask + Vite together, new endpoints, AWS setup.
4. Optimize / explain: be ready to walk through every route and decision.

## Day 3 first coding task (Flask UI prep)
- **Goal:** the API supports the full student read/write loop and accepts browser requests from `http://localhost:5173`.
- **Files likely touched:** `app.py`, `requirements.txt` (add `flask-cors`), `README.md` (new endpoints).
- **Test commands (curl):**
  ```bash
  curl -i http://localhost:8000/students/1
  curl -i -X POST http://localhost:8000/students -H "Content-Type: application/json" \
       -d '{"first_name":"Test","last_name":"Student","age":20,"subject_id":1}'
  curl -i -X PUT http://localhost:8000/students/16 -H "Content-Type: application/json" \
       -d '{"first_name":"Test","last_name":"Renamed","age":21,"subject_id":2}'
  curl -i -X DELETE http://localhost:8000/students/16
  curl -i http://localhost:8000/students/999
  curl -i -X POST http://localhost:8000/students -H "Content-Type: application/json" -d '{"first_name":"NoAge"}'
  curl -si -H "Origin: http://localhost:5173" http://localhost:8000/students | grep -i access-control
  ```
- **Definition of done:**
  - [ ] `GET /students/1` → `200` with the same shape as one item from `GET /students`
  - [ ] `POST` → `201`, and the new student appears in `GET /students` and `GET /subjects`
  - [ ] `PUT` → `200` with updated fields; changing `subject_id` moves the student to the other subject
  - [ ] `DELETE` → `204`; a second `GET` of that id → `404`
  - [ ] Unknown id → `404` JSON; missing field / bad `age` / bad `subject_id` → `400` JSON with a message
  - [ ] Request with `Origin: http://localhost:5173` gets `Access-Control-Allow-Origin: http://localhost:5173`
  - [ ] Existing `GET /students`, `/teachers`, `/subjects` responses unchanged
  - [ ] README lists the new routes

## Day 3 UI follow-on
- React screens to build first:
  1. **Students list:** table from `GET /students` (name, age, subject, teacher) with Edit/Delete buttons
  2. **Add/Edit student form:** first name, last name, age, subject dropdown (from `GET /subjects`) → `POST` / `PUT`
  3. **Subjects view:** each subject with its teacher and students (from `GET /subjects`); the "Listen" button lands here on Day 4
  4. **Teachers view:** read-only list from `GET /teachers` (lowest priority)

## Risks
| Risk | Impact | Mitigation |
|---|---|---|
| CORS misconfigured | React can't load any data | Test with the curl `Origin` header first; Vite proxy as fallback |
| AWS credentials missing/wrong region | Polly route fails | Verify on Day 2 with `aws sts get-caller-identity` and the CLI before writing the route |
| Keys accidentally committed | Security incident | Never put keys in code; `.gitignore` for `.env*`; check `git diff` before every commit |
| `school.sql` re-run wipes added students | Lost test data | Expected behavior; document it in the README |
| ID counter out of sync after manual inserts | `POST` fails with duplicate key | `school.sql` already resets sequences with `setval` |
| Port 8000 already in use (old server running) | Testing the wrong app | Stop old servers (Ctrl + C); check with `lsof -i :8000` and `kill <PID>` |
| Hardcoded DB URL in `app.py:10` | Breaks on another machine | Acceptable locally this week; move to `DATABASE_URL` env var in Week 4 |
| Scope creep (teacher CRUD, styling, auth) | Day 3 not finished | Non-goals list above; finish the DoD before extras |
