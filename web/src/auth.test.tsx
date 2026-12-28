import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { User, UserManager } from 'oidc-client-ts'
import createClient from 'openapi-fetch'
import { afterEach, expect, test, vi } from 'vitest'
import { authMiddleware } from './api/client'
import type { paths } from './api/schema'
import { AuthGate } from './components/AuthGate'

const user = new User({
  access_token: 'token-123',
  token_type: 'Bearer',
  profile: { sub: 'user-1', iss: 'https://issuer.example', aud: 'web', exp: 0, iat: 0 },
  expires_at: Math.floor(Date.now() / 1000) + 300,
})

function makeManager() {
  return new UserManager({
    authority: 'https://issuer.example',
    client_id: 'web',
    redirect_uri: 'http://localhost/',
  })
}

afterEach(() => sessionStorage.clear())

test('without a provider the app shows directly', () => {
  render(<AuthGate userManager={null}>the app</AuthGate>)
  expect(screen.getByText('the app')).toBeInTheDocument()
})

test('signed-out visitors only see the sign-in button', async () => {
  const manager = makeManager()
  const signin = vi.spyOn(manager, 'signinRedirect').mockResolvedValue()
  render(<AuthGate userManager={manager}>the app</AuthGate>)

  await userEvent.click(await screen.findByRole('button', { name: 'Sign in' }))
  expect(signin).toHaveBeenCalled()
  expect(screen.queryByText('the app')).not.toBeInTheDocument()
})

test('signed-in users see the app', async () => {
  const manager = makeManager()
  await manager.storeUser(user)
  render(<AuthGate userManager={manager}>the app</AuthGate>)
  expect(await screen.findByText('the app')).toBeInTheDocument()
})

test('requests carry the access token, and a 401 signs the user out', async () => {
  const users = { getUser: vi.fn().mockResolvedValue(user), removeUser: vi.fn() }
  const fetch = vi.fn(async (_request: Request) => Response.json({}, { status: 401 }))
  const api = createClient<paths>({ baseUrl: 'http://api.test', fetch })
  api.use(authMiddleware(users))

  await api.GET('/applications')
  expect(fetch.mock.calls[0][0].headers.get('Authorization')).toBe('Bearer token-123')
  expect(users.removeUser).toHaveBeenCalled()
})
