import { EP } from '@/shared/api/endpoints'
import { http } from '@/shared/api/http'
import type { GithubAuthorizeResponse, GithubCallbackRequest, LoginResponse, PrivacyNotice, User } from '../types'

export const authApi = {
  privacy: () => http.get<PrivacyNotice>(EP.auth.privacy, undefined, { anonymous: true }),
  /** `privacyNotice`: la versión del aviso de privacidad que la persona aceptó; sin ella el backend no deja entrar */
  githubAuthorize: (privacyNotice: string) =>
    http.post<GithubAuthorizeResponse>(EP.auth.githubAuthorize, { privacy_notice: privacyNotice }, { anonymous: true }),
  githubCallback: (body: GithubCallbackRequest) => http.post<LoginResponse>(EP.auth.githubCallback, body, { anonymous: true }),
  logout: () => http.post<void>(EP.auth.logout),
  me: () => http.get<User>(EP.auth.me),
}
