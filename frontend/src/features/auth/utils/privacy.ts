import type { PrivacyNotice } from '../types'

/**
 * Aviso de privacidad que se acepta antes de iniciar sesión (backend: app/privacidad.py). La versión vigente la da el
 * backend; esta es la que se muestra si todavía no responde. Si el texto del aviso cambia en algo que importe, sube la
 * versión en los dos lados: a quien aceptó la anterior se le vuelve a preguntar.
 */
export const PRIVACY_VERSION = 'aviso-privacidad-v1'

/** Lo que dice el aviso si el backend no responde: la cadena de IA completa de la configuración de ejemplo. */
export const DEFAULT_NOTICE: PrivacyNotice = {
  version: PRIVACY_VERSION,
  providers: [
    { company: 'OpenAI', models: ['GPT-6 Luna'], role: 'principal' },
    { company: 'Google (Gemini)', models: ['Gemini 3.8 Flash'], role: 'respaldo' },
    { company: 'Groq', models: ['Groq · Llama 3.3'], role: 'respaldo' },
  ],
}

const KEY = 'iavoy-aviso-privacidad'

interface StoredAcceptance {
  version: string
  /** ISO 8601 */
  accepted_at: string
}

/** Versión del aviso que aceptó esta persona en este navegador, o null. */
export function acceptedVersion(): string | null {
  try {
    const raw = localStorage.getItem(KEY)
    if (!raw) return null
    const stored = JSON.parse(raw) as Partial<StoredAcceptance>
    return typeof stored.version === 'string' ? stored.version : null
  } catch {
    return null
  }
}

/** true si ya aceptó `version` (si cambió la versión, hay que volver a preguntar). */
export function hasAccepted(version: string): boolean {
  return acceptedVersion() === version
}

/** Guarda la aceptación para no preguntar en cada visita. Sin almacenamiento, vale solo mientras la página esté abierta. */
export function saveAcceptance(version: string, now = new Date()) {
  try {
    localStorage.setItem(KEY, JSON.stringify({ version, accepted_at: now.toISOString() } satisfies StoredAcceptance))
  } catch {
    /* almacenamiento bloqueado */
  }
}

export function clearAcceptance() {
  try {
    localStorage.removeItem(KEY)
  } catch {
    /* almacenamiento bloqueado */
  }
}
