import { useApplications } from '../api/applications'
import { STATUS_LABELS } from '../statuses'

export function ApplicationList() {
  const { data, isPending, isError } = useApplications()

  if (isPending) return <p>Loading…</p>
  if (isError) return <p role="alert">Could not load applications. Is the API running?</p>
  if (data.length === 0) return <p className="empty">No applications yet. Add your first one.</p>

  return (
    <table className="card">
      <thead>
        <tr>
          <th>Company</th>
          <th>Role</th>
          <th>Status</th>
          <th>Applied</th>
        </tr>
      </thead>
      <tbody>
        {data.map((a) => (
          <tr key={a.id}>
            <td>{a.company.name}</td>
            <td>
              {a.posting_url ? (
                <a href={a.posting_url} target="_blank" rel="noreferrer">
                  {a.role_title}
                </a>
              ) : (
                a.role_title
              )}
            </td>
            <td>
              <span className={`status status-${a.current_status}`}>
                {STATUS_LABELS[a.current_status]}
              </span>
            </td>
            <td>{a.applied_at ?? '—'}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
