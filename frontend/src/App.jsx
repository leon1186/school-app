import { useState } from 'react'
import Students from './components/Students.jsx'
import Subjects from './components/Subjects.jsx'
import Teachers from './components/Teachers.jsx'
import './App.css'

// Tab name -> the page component it shows.
const PAGES = { Students, Subjects, Teachers }

export default function App() {
  const [tab, setTab] = useState('Students')
  const Page = PAGES[tab]

  return (
    <div className="app">
      <header className="topbar">
        <h1>School</h1>
        <nav>
          {Object.keys(PAGES).map((name) => (
            <button
              key={name}
              className={name === tab ? 'tab active' : 'tab'}
              onClick={() => setTab(name)}
            >
              {name}
            </button>
          ))}
        </nav>
      </header>
      <main>
        <Page />
      </main>
    </div>
  )
}
