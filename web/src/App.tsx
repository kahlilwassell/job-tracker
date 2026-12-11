import { ApplicationForm } from './components/ApplicationForm'
import { ApplicationList } from './components/ApplicationList'

export default function App() {
  return (
    <main>
      <header>
        <h1>Job Tracker</h1>
      </header>
      <ApplicationForm />
      <section>
        <h2>Applications</h2>
        <ApplicationList />
      </section>
    </main>
  )
}
