import { useEffect, useState } from 'react'
import {
  createStudent,
  deleteStudent,
  getStudents,
  getSubjects,
  updateStudent,
} from '../api.js'

const EMPTY_FORM = { first_name: '', last_name: '', age: '', subject_id: '' }

export default function Students() {
  const [students, setStudents] = useState([])
  const [subjects, setSubjects] = useState([])
  const [form, setForm] = useState(EMPTY_FORM)
  const [editingId, setEditingId] = useState(null)
  const [error, setError] = useState('')

  // Load students + subjects (subjects fill the dropdown).
  const load = () =>
    Promise.all([getStudents(), getSubjects()])
      .then(([studentList, subjectList]) => {
        setStudents(studentList)
        setSubjects(subjectList)
      })
      .catch((err) => setError(err.message))

  useEffect(() => {
    load()
  }, [])

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const startEdit = (student) => {
    // GET /students gives the subject name, so look up its id for the dropdown.
    const subject = subjects.find((sub) => sub.subject === student.class.subject)
    setForm({
      first_name: student.first_name,
      last_name: student.last_name,
      age: student.age ?? '',
      subject_id: subject ? subject.id : '',
    })
    setEditingId(student.id)
    setError('')
  }

  const resetForm = () => {
    setForm(EMPTY_FORM)
    setEditingId(null)
    setError('')
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    // Inputs give strings; Flask expects numbers for age and subject_id.
    const body = { ...form, age: Number(form.age), subject_id: Number(form.subject_id) }
    try {
      if (editingId) {
        await updateStudent(editingId, body)
      } else {
        await createStudent(body)
      }
      resetForm()
      load()
    } catch (err) {
      setError(err.message)
    }
  }

  const handleDelete = async (student) => {
    if (!window.confirm(`Delete ${student.first_name} ${student.last_name}?`)) return
    try {
      await deleteStudent(student.id)
      if (editingId === student.id) resetForm()
      load()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <section>
      <form className="card form" onSubmit={handleSubmit}>
        <h2>{editingId ? `Edit student #${editingId}` : 'Add a student'}</h2>
        <div className="fields">
          <input name="first_name" placeholder="First name" value={form.first_name} onChange={handleChange} required />
          <input name="last_name" placeholder="Last name" value={form.last_name} onChange={handleChange} required />
          <input name="age" type="number" min="1" placeholder="Age" value={form.age} onChange={handleChange} required />
          <select name="subject_id" value={form.subject_id} onChange={handleChange} required>
            <option value="">Choose a subject</option>
            {subjects.map((sub) => (
              <option key={sub.id} value={sub.id}>{sub.subject}</option>
            ))}
          </select>
        </div>
        <div className="actions">
          <button type="submit" className="primary">{editingId ? 'Save changes' : 'Add student'}</button>
          {editingId && <button type="button" onClick={resetForm}>Cancel</button>}
        </div>
        {error && <p className="error">{error}</p>}
      </form>

      <div className="card">
        <h2>Students ({students.length})</h2>
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Name</th>
              <th>Age</th>
              <th>Subject</th>
              <th>Teacher</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {students.map((s) => (
              <tr key={s.id}>
                <td>{s.id}</td>
                <td>{s.first_name} {s.last_name}</td>
                <td>{s.age}</td>
                <td>{s.class.subject}</td>
                <td>{s.class.teacher ?? '-'}</td>
                <td className="row-actions">
                  <button onClick={() => startEdit(s)}>Edit</button>
                  <button className="danger" onClick={() => handleDelete(s)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
