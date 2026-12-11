import createClient from 'openapi-fetch'
import type { components, paths } from './schema'

export type Application = components['schemas']['ApplicationRead']
export type ApplicationCreate = components['schemas']['ApplicationCreate']
export type ApplicationStatus = components['schemas']['ApplicationStatus']

// Typed from the FastAPI OpenAPI schema (`npm run gen:api`). If the API contract changes,
// regenerating schema.d.ts turns every mismatch here into a TypeScript compile error.
export const api = createClient<paths>({
  baseUrl: import.meta.env.VITE_API_BASE_URL ?? '/api',
  // Look fetch up on each call (not once at import) so tests can stub it.
  fetch: (request) => globalThis.fetch(request),
})

// Auth seam: once a sign-in provider is chosen, attach its access token here, e.g.
// api.use({ onRequest: ({ request }) => { request.headers.set('Authorization', `Bearer ${token}`) } })
