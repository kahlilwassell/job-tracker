import { UserManager, WebStorageStateStore } from 'oidc-client-ts'

const authority = import.meta.env.VITE_OIDC_AUTHORITY
const clientId = import.meta.env.VITE_OIDC_CLIENT_ID

/**
 * Standard OIDC sign-in (authorization code + PKCE), so any compliant provider works.
 * Null when no provider is configured, which is the local default: the API then runs with
 * AUTH_MODE=dev and needs no token. A deployed API rejects requests without one.
 */
export const userManager =
  authority && clientId
    ? new UserManager({
        authority,
        client_id: clientId,
        redirect_uri: `${window.location.origin}/`,
        scope: 'openid email',
        userStore: new WebStorageStateStore({ store: window.sessionStorage }),
      })
    : null
