import { useMutation } from '@tanstack/react-query'
import { ApiError } from '@/shared/api/errors'
import { toast } from '@/shared/hooks/useToast'
import { authApi } from '../api/auth.api'
import { acceptedVersion, PRIVACY_VERSION } from '../utils/privacy'

const KEY = 'iavoy-github-login'

interface PendingLogin {
  state: string
  /** Página a la que se vuelve después de iniciar sesión */
  returnTo: string
}

/** Lee y borra el inicio de sesión pendiente (un solo uso). */
export function takePendingLogin(): PendingLogin | null {
  try {
    const raw = sessionStorage.getItem(KEY)
    sessionStorage.removeItem(KEY)
    return raw ? (JSON.parse(raw) as PendingLogin) : null
  } catch {
    return null
  }
}

/**
 * Manda al usuario a autorizar en GitHub. Guarda el `state` para comprobar al volver que el
 * callback corresponde a un login que inició esta pestaña (evita que alguien inyecte su propia cuenta).
 *
 * `mutate(version)` manda la versión del aviso de privacidad que la persona aceptó; sin ella el backend no deja entrar.
 * Sin versión (volver a conectar GitHub con la sesión abierta) va la que aceptó al entrar. `onPrivacyOutdated`: el backend
 * dijo que esa versión ya no es la vigente, hay que volver a mostrar el aviso.
 */
export function useGithubLogin(returnTo: string, onPrivacyOutdated?: () => void) {
  return useMutation({
    mutationFn: (version?: string) => authApi.githubAuthorize(version ?? acceptedVersion() ?? PRIVACY_VERSION),
    onSuccess: ({ url, state }) => {
      try {
        sessionStorage.setItem(KEY, JSON.stringify({ state, returnTo } satisfies PendingLogin))
      } catch {
        /* sin almacenamiento el callback no podrá validar el state y pedirá reintentar */
      }
      window.location.assign(url)
    },
    onError: (e) => {
      if (e instanceof ApiError && e.code === 'privacy_not_accepted') onPrivacyOutdated?.()
      toast(e.message || 'No se pudo iniciar sesión con GitHub', { tone: 'err' })
    },
  })
}
