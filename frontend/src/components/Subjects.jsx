import { useEffect, useState } from 'react'
import { getSubjects, speechUrl } from '../api.js'

export default function Subjects() {
  const [subjects, setSubjects] = useState([])
  const [playingId, setPlayingId] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    getSubjects().then(setSubjects).catch((err) => setError(err.message))
  }, [])

  const listen = (id) => {
    setError('')
    setPlayingId(id)
    // The browser asks Flask for the MP3; Flask asks Polly. No AWS keys in React.
    const audio = new Audio(speechUrl(id))
    audio.onended = () => setPlayingId(null)
    audio.play().catch(() => {
      setPlayingId(null)
      setError('Could not play the roster. Is Flask running and is AWS set up?')
    })
  }

  return (
    <section>
      {error && <p className="error">{error}</p>}
      <div className="grid">
        {subjects.map((sub) => (
          <div className="card" key={sub.id}>
            <h2>{sub.subject}</h2>
            <p className="muted">Teacher: {sub.teacher ?? 'none yet'}</p>
            <ul>
              {sub.students.map((name) => (
                <li key={name}>{name}</li>
              ))}
            </ul>
            <button className="primary" onClick={() => listen(sub.id)} disabled={playingId !== null}>
              {playingId === sub.id ? 'Playing...' : 'Listen'}
            </button>
          </div>
        ))}
      </div>
    </section>
  )
}
