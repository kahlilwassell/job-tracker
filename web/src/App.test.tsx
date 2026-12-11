import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import App from './App'
import type { Application } from './api/client'

// A tiny in-memory fake of the API, so the test exercises the real fetch client and hooks.
let applications: Application[] = []

function fakeApi(input: RequestInfo | URL): Promise<Response> {
  const request = input as Request
  const json = (body: unknown, status = 200) =>
    new Response(JSON.stringify(body), {
      status,
      headers: { 'Content-Type': 'application/json' },
    })

  if (request.method === 'GET') return Promise.resolve(json(applications))

  return request.json().then((body) => {
    const created: Application = {
      id: crypto.randomUUID(),
      company: { id: crypto.randomUUID(), name: body.company_name },
      role_title: body.role_title,
      posting_url: body.posting_url,
      current_status: body.status,
      applied_at: body.applied_at,
      notes: null,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    }
    applications = [created, ...applications]
    return json(created, 201)
  })
}

function renderApp() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <App />
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  applications = []
  vi.stubGlobal('fetch', vi.fn(fakeApi))
})

afterEach(() => {
  vi.unstubAllGlobals()
})

test('shows an empty state when there are no applications', async () => {
  renderApp()
  expect(await screen.findByText(/no applications yet/i)).toBeInTheDocument()
})

test('adds an application and shows it in the list', async () => {
  const user = userEvent.setup()
  renderApp()

  await user.type(screen.getByLabelText('Company'), 'Acme')
  await user.type(screen.getByLabelText('Role'), 'Backend Engineer')
  await user.selectOptions(screen.getByLabelText('Status'), 'screening')
  await user.click(screen.getByRole('button', { name: /add application/i }))

  expect(await screen.findByRole('cell', { name: 'Acme' })).toBeInTheDocument()
  expect(screen.getByRole('cell', { name: 'Backend Engineer' })).toBeInTheDocument()
  expect(screen.getByText('Screening', { selector: '.status' })).toBeInTheDocument()
})
