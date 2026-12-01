-- school.sql
-- Creates the school database schema and loads it from the CSV files.
-- Run from the project folder with:  psql -d school -f school.sql

-- 1. Remove old tables so this script can be run again safely.
--    Children (students, teachers) go first because they depend on subjects.
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS teachers;
DROP TABLE IF EXISTS subjects;

-- 2. Subjects: the "parent" table that the other two point to.
CREATE TABLE subjects (
    id   SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- 3. Teachers: each teacher teaches one subject.
CREATE TABLE teachers (
    id         SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name  VARCHAR(50) NOT NULL,
    age        INTEGER CHECK (age > 0),
    subject_id INTEGER NOT NULL REFERENCES subjects(id)
);

-- 4. Students: each student studies one subject.
CREATE TABLE students (
    id         SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name  VARCHAR(50) NOT NULL,
    age        INTEGER CHECK (age > 0),
    subject_id INTEGER NOT NULL REFERENCES subjects(id)
);

-- 5. Load the CSVs. Column lists follow the column ORDER in each file.
--    Subjects load first so the foreign keys have rows to point to.
\copy subjects (id, name) FROM 'subjects.csv' WITH (FORMAT csv, HEADER true)
\copy teachers (id, first_name, last_name, age, subject_id) FROM 'teachers.csv' WITH (FORMAT csv, HEADER true)
\copy students (id, first_name, last_name, age, subject_id) FROM 'students.csv' WITH (FORMAT csv, HEADER true)

-- 6. We supplied our own ids, so move each auto-number counter past them.
SELECT setval('subjects_id_seq', (SELECT MAX(id) FROM subjects));
SELECT setval('teachers_id_seq', (SELECT MAX(id) FROM teachers));
SELECT setval('students_id_seq', (SELECT MAX(id) FROM students));
