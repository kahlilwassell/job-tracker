import type { UserManager } from 'oidc-client-ts'
import createClient, { type Middleware } from 'openapi-fetch'
import { userManager } from '../auth'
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

/** Send the signed-in user's access token, and sign out locally if the API rejects it. */
export function authMiddleware(users: Pick<UserManager, 'getUser' | 'removeUser'>): Middleware {
  return {
    async onRequest({ request }) {
      const user = await users.getUser()
      if (user) request.headers.set('Authorization', `Bearer ${user.access_token}`)
      return request
    },
    async onResponse({ response }) {
      if (response.status === 401) await users.removeUser()
    },
  }
}

if (userManager) api.use(authMiddleware(userManager))
