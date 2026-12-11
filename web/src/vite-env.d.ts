/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Base URL of the API. Defaults to the local dev proxy at /api. */
  readonly VITE_API_BASE_URL?: string
}
