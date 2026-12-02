import { queryOptions, useQuery } from '@tanstack/react-query'
import { EP } from '@/shared/api/endpoints'
import { download, http } from '@/shared/api/http'
import type { AppChangesView } from '../types'

export const changesQuery = (repoId: string) =>
  queryOptions({
    queryKey: ['changes', repoId],
    queryFn: () => http.get<AppChangesView>(EP.changes(repoId)),
  })

/** Lo guardado en la app que no está en GitHub y las reglas corregidas que faltan por comprobar. */
export const useAppChanges = (repoId: string) => useQuery({ ...changesQuery(repoId), enabled: Boolean(repoId) })

export const changesApi = {
  /** Vuelve el archivo a su versión original (si la copia tiene la guardada) y deja de seguir el cambio */
  discard: (repoId: string, path: string) => http.delete<AppChangesView>(`${EP.changes(repoId)}?path=${encodeURIComponent(path)}`),
  /** Parche para `git apply`: así los cambios llegan al repositorio */
  downloadPatch: (repoId: string) => download(EP.changesPatch(repoId), {}, 'cambios.patch'),
}
