import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { Link } from 'react-router'
import { invalidateAnalysis } from '@/shared/api/invalidate'
import { paths } from '@/shared/constants/paths'
import { toast } from '@/shared/hooks/useToast'
import { Button, Card, Chip, Icon, Spinner } from '@/shared/ui'
import { changesApi, changesQuery, useAppChanges } from '../api/changes.api'
import { fileQuery } from '../api/file.api'
import type { AppChange, AppChangeStatus } from '../types'

const STATUS: Record<AppChangeStatus, { label: string; tone: 'neutral' | 'success' | 'danger' | 'brand'; hint: string }> = {
  pendiente: { label: 'Se aplica en el siguiente análisis', tone: 'brand', hint: 'Guardado después del último análisis' },
  aplicado: { label: 'Incluido en el análisis', tone: 'success', hint: 'El último análisis midió el código con este cambio' },
  conflicto: { label: 'Cambió en GitHub', tone: 'danger', hint: 'El archivo cambió en GitHub y no se pisó: se analizó la versión de GitHub. Vuelve a corregirlo en el editor o descarta el cambio.' },
  otra_rama: { label: 'Otra rama', tone: 'neutral', hint: 'Se guardó en otra rama: se aplica cuando analices esa rama' },
}

function ChangeRow({ repoId, change }: { repoId: string; change: AppChange }) {
  const queryClient = useQueryClient()
  const [confirming, setConfirming] = useState(false)
  const discard = useMutation({
    mutationFn: () => changesApi.discard(repoId, change.path),
    onSuccess: (view) => {
      queryClient.setQueryData(changesQuery(repoId).queryKey, view)
      // El archivo pudo volver a su versión original: el editor y el reporte se vuelven a leer
      void queryClient.invalidateQueries({ queryKey: fileQuery(repoId, change.path).queryKey })
      void invalidateAnalysis(queryClient)
      toast(`${change.path}: cambio descartado`)
    },
    onError: (e) => toast(e.message, { tone: 'err' }),
  })
  const status = STATUS[change.status]
  return (
    <li className="flex flex-wrap items-center gap-x-3 gap-y-1.5 py-2 text-sm">
      <Link to={paths.editor(repoId, { file: change.path })} className="font-mono text-xs hover:underline break-all">
        {change.path}
      </Link>
      <span className="text-xs tabular-nums">
        <span className="text-emerald-600 dark:text-emerald-400">+{change.added}</span> <span className="text-rose-600 dark:text-rose-400">−{change.removed}</span>
      </span>
      <Chip tone={status.tone} title={status.hint}>
        {status.label}
      </Chip>
      <span className="ml-auto flex items-center gap-2">
        {confirming ? (
          <>
            <span className="text-xs text-slate-500">¿Volver al original?</span>
            <Button variant="ghost" onClick={() => discard.mutate()} disabled={discard.isPending}>
              {discard.isPending ? <Spinner className="w-3.5 h-3.5" /> : 'Sí, descartar'}
            </Button>
            <Button variant="ghost" onClick={() => setConfirming(false)} disabled={discard.isPending}>
              No
            </Button>
          </>
        ) : (
          <Button variant="ghost" onClick={() => setConfirming(true)}>
            <Icon name="x" className="w-3.5 h-3.5" />
            Descartar
          </Button>
        )}
      </span>
    </li>
  )
}

/**
 * Lo guardado en la app (editor, «Corregir con IA») que todavía no está en GitHub. Cada análisis vuelve a clonar el repo y
 * lo aplica de nuevo (app.editor.cambios), así el score mide el código corregido; para que quede en el repositorio se
 * descarga como parche.
 */
export function AppChangesCard({ repoId, applied = [] }: { repoId: string; applied?: string[] }) {
  const { data } = useAppChanges(repoId)
  const [downloading, setDownloading] = useState(false)
  const changes = data?.changes ?? []
  if (!changes.length) return null

  const pending = changes.filter((c) => c.status === 'pendiente').length
  const conflicts = changes.filter((c) => c.status === 'conflicto').length
  const download = async () => {
    setDownloading(true)
    try {
      await changesApi.downloadPatch(repoId)
    } catch (e) {
      toast(e instanceof Error ? e.message : 'No se pudo descargar el parche', { tone: 'err' })
    } finally {
      setDownloading(false)
    }
  }

  return (
    <Card className="mt-6 p-5 sm:p-6" aria-label="Cambios guardados en la app">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0">
          <h2 className="font-semibold">Cambios guardados en la app ({changes.length})</h2>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            {applied.length > 0
              ? `Este análisis midió el código con ${applied.length === 1 ? '1 archivo corregido' : `${applied.length} archivos corregidos`} aquí. `
              : ''}
            Todavía no están en GitHub: cada análisis nuevo los vuelve a aplicar
            {pending > 0 ? ` (${pending === 1 ? '1 se aplica' : `${pending} se aplican`} en el siguiente)` : ''}. Para que queden en tu repositorio,
            descarga el parche y aplícalo con <code className="font-mono text-xs">git apply</code> antes de hacer commit.
          </p>
          {conflicts > 0 && (
            <p className="mt-1 text-sm text-rose-700 dark:text-rose-300">
              {conflicts === 1 ? '1 archivo cambió' : `${conflicts} archivos cambiaron`} en GitHub después de guardarlo aquí: no se pisó. Vuelve a corregirlo
              en el editor o descarta el cambio.
            </p>
          )}
        </div>
        <Button variant="secondary" onClick={() => void download()} disabled={downloading}>
          {downloading ? <Spinner className="w-4 h-4" /> : <Icon name="download" className="w-4 h-4" />}
          Descargar parche
        </Button>
      </div>
      <ul className="mt-3 divide-y divide-slate-100 dark:divide-slate-800">
        {changes.map((c) => (
          <ChangeRow key={c.path} repoId={repoId} change={c} />
        ))}
      </ul>
    </Card>
  )
}
