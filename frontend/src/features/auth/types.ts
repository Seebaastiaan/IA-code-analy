export interface User {
  id: string
  name: string
  initials: string
  email: string
  team: { name: string; members: number }
  /** Usuario de GitHub (la cuenta de GitHub es la cuenta de la app) */
  login?: string
  avatar_url?: string | null
}

export interface LoginResponse {
  token: string
  user: User
}

/** Empresa de IA que recibe datos de la app (sale de la configuración del backend). */
export interface PrivacyProvider {
  company: string
  /** Como los muestra la app: «GPT-6 Luna» */
  models: string[]
  role: 'principal' | 'respaldo'
}

/** Aviso de privacidad vigente: se acepta antes de iniciar sesión (GET /api/auth/privacy). */
export interface PrivacyNotice {
  version: string
  providers: PrivacyProvider[]
}

/** URL de autorización de GitHub y el `state` que el frontend comprueba al volver. */
export interface GithubAuthorizeResponse {
  url: string
  state: string
}

/** Lo que GitHub devuelve en la redirección a /github/callback. */
export interface GithubCallbackRequest {
  code: string
  state: string
}
