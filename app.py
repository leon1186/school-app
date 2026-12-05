"""
School API: a Flask + PostgreSQL service exposing students, teachers and subjects.
"""
from flask import Flask, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
CORS(app, origins=['http://localhost:5173'])

# Connect to the local "school" database using the psycopg (v3) driver.
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql+psycopg://localhost/school'

# Keep JSON keys in the order we build them instead of alphabetizing them.
app.json.sort_keys = False

db = SQLAlchemy(app)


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


@app.route('/students', methods=['GET'])
def get_students():
    """List every student with their subject and that subject's teacher."""
    students = db.session.scalars(db.select(Student).order_by(Student.id)).all()
    return jsonify([
        {
            'id': s.id,
            'first_name': s.first_name,
            'last_name': s.last_name,
            'age': s.age,
            'class': {
                'subject': s.subject.name,
                'teacher': s.subject.teacher.full_name if s.subject.teacher else None,
            },
        }
        for s in students
    ])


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


if __name__ == '__main__':
    app.run(debug=True, port=8000)
