import type { UserManager } from 'oidc-client-ts'
import type { ReactNode } from 'react'
import { AuthProvider, useAuth } from 'react-oidc-context'

function SignedInOnly({ children }: { children: ReactNode }) {
  const auth = useAuth()

  if (auth.isAuthenticated) return children
  if (auth.isLoading) return <main>Loading…</main>
  return (
    <main>
      <h1>Job Tracker</h1>
      {auth.error && <p role="alert">Sign-in did not finish. Please try again.</p>}
      <button type="button" onClick={() => void auth.signinRedirect()}>
        Sign in
      </button>
    </main>
  )
}

/** Shows the app only after sign-in. Without a configured provider (local dev) it is a no-op. */
export function AuthGate({
  userManager,
  children,
}: {
  userManager: UserManager | null
  children: ReactNode
}) {
  if (!userManager) return children
  return (
    <AuthProvider
      userManager={userManager}
      // Drop ?code=...&state=... from the address bar once the sign-in has been completed.
      onSigninCallback={() => window.history.replaceState({}, '', window.location.pathname)}
    >
      <SignedInOnly>{children}</SignedInOnly>
    </AuthProvider>
  )
}
