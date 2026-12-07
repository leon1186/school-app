import { useEffect, useState } from 'react'
import { getTeachers } from '../api.js'

export default function Teachers() {
  const [teachers, setTeachers] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    getTeachers().then(setTeachers).catch((err) => setError(err.message))
  }, [])

  return (
    <section>
      {error && <p className="error">{error}</p>}
      <div className="grid">
        {teachers.map((t) => (
          <div className="card" key={`${t.first_name}-${t.last_name}`}>
            <h2>{t.first_name} {t.last_name}</h2>
            <p className="muted">Age {t.age} - teaches {t.subject.subject}</p>
            <ul>
              {t.subject.students.map((name) => (
                <li key={name}>{name}</li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </section>
  )
}
