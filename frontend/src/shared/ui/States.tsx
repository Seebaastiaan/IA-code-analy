import { Link } from 'react-router'
import { ApiError } from '@/shared/api/errors'
import { paths } from '@/shared/constants/paths'
import { cn } from '@/shared/utils/cn'
import { Button } from './Button'
import { EmptyState } from './EmptyState'
import { Spinner } from './Spinner'
import { buttonClass } from './styles'

export function Skeleton({ className }: { className?: string }) {
  return <div className={cn('animate-pulse rounded-2xl bg-slate-200/70 dark:bg-slate-800/70', className)} />
}

export function PageLoader() {
  return (
    <div className="grid place-items-center py-24 text-slate-400">
      <Spinner className="w-6 h-6" />
    </div>
  )
}

interface Nothing {
  title: string
  text: string
  /** Ofrece «Nuevo preanálisis» y «Ver repositorios» (cuando lo que falta es el repo o su análisis) */
  actions: boolean
}

/**
 * Un 404 casi siempre quiere decir «todavía no hay nada» (repo sin análisis, sin clonar, o el repo que se recordaba
 * ya no está), no que algo falló: se muestra como estado vacío, con qué hacer, en lugar de un error con «Reintentar».
 */
function nothingHere(error: unknown): Nothing | null {
  if (!(error instanceof ApiError) || error.status !== 404) return null
  if (error.code === 'not_cloned')
    return { title: 'Este repositorio todavía no está listo', text: 'Haz un preanálisis para poder verlo aquí.', actions: true }
  if (error.code !== 'not_found') return { title: 'Todavía no hay nada aquí', text: error.message, actions: false }
  if (/^Repositorio no encontrado/.test(error.message))
    return {
      title: 'Elige un repositorio',
      text: 'El repositorio que tenías abierto ya no está. Escoge uno de tus repositorios o haz un preanálisis nuevo.',
      actions: true,
    }
  return { title: 'Todavía no hay nada aquí', text: /reportes/.test(error.message) ? `${error.message}. Haz un preanálisis para verlo.` : error.message, actions: true }
}

/** Error de carga con reintento (o, si en realidad no hay nada que mostrar, un estado vacío con qué hacer). */
export function ErrorState({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  const nothing = nothingHere(error)
  if (nothing)
    return (
      <EmptyState icon="folder" title={nothing.title}>
        <p>{nothing.text}</p>
        {nothing.actions && (
          <div className="mt-4 flex flex-wrap justify-center gap-2">
            <Link to={paths.analyze()} className={buttonClass('primary')}>
              Nuevo preanálisis
            </Link>
            <Link to={paths.repos()} className={buttonClass('secondary')}>
              Ver repositorios
            </Link>
          </div>
        )}
      </EmptyState>
    )

  return (
    <EmptyState icon="alert" title="No se pudo cargar la información">
      <p>{error instanceof Error ? error.message : 'Error desconocido'}</p>
      {onRetry && (
        <Button variant="secondary" className="mt-3" onClick={onRetry}>
          Reintentar
        </Button>
      )}
    </EmptyState>
  )
}
