import { useState, type FormEvent } from 'react'
import { useCreateApplication } from '../api/applications'
import type { ApplicationStatus } from '../api/client'
import { STATUSES, STATUS_LABELS } from '../statuses'

// Local date as YYYY-MM-DD (toISOString would give the UTC date, which is "tomorrow" on a US evening).
const today = () => new Date().toLocaleDateString('en-CA')

export function ApplicationForm() {
  const create = useCreateApplication()
  const [companyName, setCompanyName] = useState('')
  const [roleTitle, setRoleTitle] = useState('')
  const [postingUrl, setPostingUrl] = useState('')
  const [status, setStatus] = useState<ApplicationStatus>('applied')
  const [appliedAt, setAppliedAt] = useState(today())

  function onSubmit(e: FormEvent) {
    e.preventDefault()
    create.mutate(
      {
        company_name: companyName,
        role_title: roleTitle,
        posting_url: postingUrl || null,
        status,
        applied_at: appliedAt || null,
      },
      {
        onSuccess: () => {
          setCompanyName('')
          setRoleTitle('')
          setPostingUrl('')
        },
      },
    )
  }

  return (
    <form className="card form" onSubmit={onSubmit} aria-label="Add application">
      <h2>Add an application</h2>
      <label>
        Company
        <input required value={companyName} onChange={(e) => setCompanyName(e.target.value)} />
      </label>
      <label>
        Role
        <input required value={roleTitle} onChange={(e) => setRoleTitle(e.target.value)} />
      </label>
      <label>
        Posting URL
        <input type="url" value={postingUrl} onChange={(e) => setPostingUrl(e.target.value)} />
      </label>
      <div className="row">
        <label>
          Status
          <select value={status} onChange={(e) => setStatus(e.target.value as ApplicationStatus)}>
            {STATUSES.map((s) => (
              <option key={s} value={s}>
                {STATUS_LABELS[s]}
              </option>
            ))}
          </select>
        </label>
        <label>
          Applied on
          <input type="date" value={appliedAt} onChange={(e) => setAppliedAt(e.target.value)} />
        </label>
      </div>
      <button type="submit" disabled={create.isPending}>
        {create.isPending ? 'Saving…' : 'Add application'}
      </button>
      {create.isError && <p role="alert">{create.error.message}</p>}
    </form>
  )
}
