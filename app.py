



"""
School API: a Flask + PostgreSQL service exposing students, teachers and subjects.

from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
CORS(app, origins=['http://localhost:5173'])

# Connect to the local "school" database using the psycopg (v3) driver.
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql+psycopg://localhost/school'

# Keep JSON keys in the order we build them instead of alphabetizing them.
app.json.sort_keys = False

db = SQLAlchemy(app)
"""

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from flask import Flask, Response, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
CORS(app, origins=['http://localhost:5173'])

# Connect to the local "school" database using the psycopg (v3) driver.
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql+psycopg://localhost/school'

# Keep JSON keys in the order we build them instead of alphabetizing them.
app.json.sort_keys = False

db = SQLAlchemy(app)

# One Polly client shared by every request. Credentials come from ~/.aws, never from code.
polly = boto3.client('polly', region_name='us-east-1')



# ---------- Models ----------
# Each class maps to one table created in school.sql.

class Subject(db.Model):
    __tablename__ = 'subjects'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)

    # One subject has many students and many teachers.
    students = db.relationship('Student', back_populates='subject', order_by='Student.id')
    teachers = db.relationship('Teacher', back_populates='subject', order_by='Teacher.id')

    @property
    def teacher(self):
        """The teacher of this subject (first one if there are several), or None."""
        return self.teachers[0] if self.teachers else None


class Teacher(db.Model):
    __tablename__ = 'teachers'

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    age = db.Column(db.Integer)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)

    subject = db.relationship('Subject', back_populates='teachers')

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'


class Student(db.Model):
    __tablename__ = 'students'

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    age = db.Column(db.Integer)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)

    subject = db.relationship('Subject', back_populates='students')

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'


# ---------- Endpoints ----------

@app.route('/')
def index():
    """Simple health check."""
    return jsonify({'message': 'School API is running'})


# ---------- Helpers ----------

def student_to_dict(s):
    """One student in the same shape GET /students has always returned."""
    return {
        'id': s.id,
        'first_name': s.first_name,
        'last_name': s.last_name,
        'age': s.age,
        'class': {
            'subject': s.subject.name,
            'teacher': s.subject.teacher.full_name if s.subject.teacher else None,
        },
    }


def validate_student(data):
    """Return an error message for a bad POST/PUT body, or None if it is fine."""
    missing = [f for f in ('first_name', 'last_name', 'age', 'subject_id') if data.get(f) in (None, '')]
    if missing:
        return f"Missing field(s): {', '.join(missing)}"
    if not isinstance(data['age'], int) or data['age'] <= 0:
        return 'age must be a whole number greater than 0'
    if not isinstance(data['subject_id'], int) or db.session.get(Subject, data['subject_id']) is None:
        return f"subject_id {data['subject_id']} does not exist"
    return None


@app.errorhandler(404)
def not_found(error):
    """Answer 404s with JSON instead of Flask's HTML error page."""
    return jsonify({'error': 'Not found'}), 404


# ---------- Student routes ----------

@app.route('/students', methods=['GET'])
def get_students():
    """List every student with their subject and that subject's teacher."""
    students = db.session.scalars(db.select(Student).order_by(Student.id)).all()
    return jsonify([student_to_dict(s) for s in students])


@app.route('/students/<int:student_id>', methods=['GET'])
def get_student(student_id):
    """One student, or 404 if the id does not exist."""
    student = db.get_or_404(Student, student_id)
    return jsonify(student_to_dict(student))


@app.route('/students', methods=['POST'])
def create_student():
    """Add a student from a JSON body: first_name, last_name, age, subject_id."""
    data = request.get_json(silent=True) or {}
    error = validate_student(data)
    if error:
        return jsonify({'error': error}), 400
    student = Student(
        first_name=data['first_name'],
        last_name=data['last_name'],
        age=data['age'],
        subject_id=data['subject_id'],
    )
    db.session.add(student)
    db.session.commit()
    return jsonify(student_to_dict(student)), 201


@app.route('/students/<int:student_id>', methods=['PUT'])
def update_student(student_id):
    """Replace a student's fields with the JSON body (same fields as POST)."""
    student = db.get_or_404(Student, student_id)
    data = request.get_json(silent=True) or {}
    error = validate_student(data)
    if error:
        return jsonify({'error': error}), 400
    student.first_name = data['first_name']
    student.last_name = data['last_name']
    student.age = data['age']
    student.subject_id = data['subject_id']
    db.session.commit()
    return jsonify(student_to_dict(student))


@app.route('/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    """Remove a student. 204 means "done, nothing to send back"."""
    student = db.get_or_404(Student, student_id)
    db.session.delete(student)
    db.session.commit()
    return '', 204



@app.route('/teachers', methods=['GET'])
def get_teachers():
    """List every teacher with their subject and the students in it."""
    teachers = db.session.scalars(db.select(Teacher).order_by(Teacher.id)).all()
    return jsonify([
        {
            'first_name': t.first_name,
            'last_name': t.last_name,
            'age': t.age,
            'subject': {
                'subject': t.subject.name,
                'students': [s.full_name for s in t.subject.students],
            },
        }
        for t in teachers
    ])


@app.route('/subjects', methods=['GET'])
def get_subjects():
    """List every subject with its teacher and enrolled students."""
    subjects = db.session.scalars(db.select(Subject).order_by(Subject.id)).all()
    return jsonify([
        {
            'id': sub.id,
            'subject': sub.name,
            'teacher': sub.teacher.full_name if sub.teacher else None,
            'students': [s.full_name for s in sub.students],
        }
        for sub in subjects
    ])


#if __name__ == '__main__':
#    app.run(debug=True, port=8000)

@app.route('/subjects/<int:subject_id>/speech', methods=['GET'])
def subject_speech(subject_id):
    """Read a subject's roster aloud with AWS Polly and return it as MP3 audio."""
    sub = db.get_or_404(Subject, subject_id)
    teacher = sub.teacher.full_name if sub.teacher else 'no teacher yet'
    names = ', '.join(s.full_name for s in sub.students) or 'no students yet'
    text = f'{sub.name}, taught by {teacher}. Students: {names}.'
    try:
        result = polly.synthesize_speech(
            Text=text, VoiceId='Joanna', Engine='neural', OutputFormat='mp3'
        )
    except (BotoCoreError, ClientError) as err:
        return jsonify({'error': f'Polly failed: {err}'}), 502
    return Response(result['AudioStream'].read(), mimetype='audio/mpeg')


if __name__ == '__main__':
    app.run(debug=True, port=8000)