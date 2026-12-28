/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Base URL of the API. Defaults to the local dev proxy at /api. */
  readonly VITE_API_BASE_URL?: string
  /** OIDC issuer URL. Leave unset locally to skip sign-in. */
  readonly VITE_OIDC_AUTHORITY?: string
  readonly VITE_OIDC_CLIENT_ID?: string
}
