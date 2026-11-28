import { useCallback, useState } from 'react'
import { Button, Card, Icon, Modal, Spinner } from '@/shared/ui'
import { cn } from '@/shared/utils/cn'
import { useAutoVerify, type AutoStatus } from '../hooks/useAutoVerify'

function StepIcon({ status }: { status: AutoStatus }) {
  if (status === 'haciendo') return <Spinner className="w-4 h-4 text-brand-600" />
  if (status === 'hecho') return <Icon name="check" className="w-4 h-4 text-emerald-600" />
  if (status === 'fallo') return <Icon name="alert" className="w-4 h-4 text-rose-600" />
  return <span className="w-2 h-2 rounded-full bg-slate-300 dark:bg-slate-600" />
}

/**
 * «Preparar todo» (docs/PLAN_REGLAS_AUTOMATICO.md): un botón que hace lo técnico. El equipo solo decide lo que el
 * programa no puede decidir solo (reglas con dudas, errores que explica en una frase).
 */
export function AutoVerifyCard({ repoId }: { repoId: string }) {
  const { steps, running, summary, run, stop } = useAutoVerify(repoId)
  const started = steps.some((s) => s.status !== 'pendiente')
  const failed = steps.some((s) => s.status === 'fallo')
  const [help, setHelp] = useState(false)
  const closeHelp = useCallback(() => setHelp(false), [])

  return (
    <Card className="p-5 sm:p-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="max-w-xl">
          <h2 className="font-semibold">Preparar todo para verificar las reglas</h2>
          <p className="mt-1 text-sm text-slate-500">
            El programa aprueba las reglas sin dudas, prepara el entorno, escribe y ejecuta una prueba por regla y comprueba que detecten fallos. Solo te pide decidir lo que no puede resolver solo.
          </p>
          <button type="button" onClick={() => setHelp(true)} className="mt-1 inline-flex items-center gap-1 text-xs text-brand-600 dark:text-brand-400 hover:underline">
            <Icon name="info" className="w-3.5 h-3.5" />
            ¿Cómo se hacen las pruebas?
          </button>
          <p className="mt-1 text-xs text-slate-400">Puede tardar de 3 a 8 minutos. Sigue aunque cierres esta pestaña. Si la IA está saturada, reintenta en un rato: lo ya hecho se conserva.</p>
        </div>
        {running ? (
          <Button variant="secondary" onClick={() => void stop()}>
            Detener
          </Button>
        ) : (
          <Button onClick={() => void run()}>
            <Icon name="bolt" className="w-4 h-4" />
            {started ? (failed ? 'Reintentar' : 'Volver a preparar') : 'Preparar todo'}
          </Button>
        )}
      </div>
      {started && (
        <ol className="mt-4 space-y-2" aria-label="Avance de la preparación">
          {steps.map((s) => (
            <li key={s.id} className="flex items-start gap-2.5 text-sm">
              <span className="mt-1 w-4 h-4 grid place-items-center shrink-0">
                <StepIcon status={s.status} />
              </span>
              <span>
                <span className={cn(s.status === 'pendiente' ? 'text-slate-400' : 'text-slate-700 dark:text-slate-200')}>{s.label}</span>
                {s.note && <span className={cn('block text-xs', s.status === 'fallo' ? 'text-rose-600 dark:text-rose-400' : 'text-slate-500')}>{s.note}</span>}
              </span>
            </li>
          ))}
        </ol>
      )}
      {summary && <p className="mt-3 text-sm font-medium text-emerald-700 dark:text-emerald-300">{summary}</p>}
      {help && <TestsHelp onClose={closeHelp} />}
    </Card>
  )
}

const HOW = [
  ['Casos', 'Cada regla trae casos «Dado… cuando… entonces…», por ejemplo: dado un pedido cancelado, cuando se intenta pagar, entonces se rechaza.'],
  ['Prueba', 'La IA escribe una prueba que reproduce esos casos contra tu código.'],
  ['Ejecución aislada', 'La prueba corre en un entorno separado y con una base de datos vacía: no toca tu código ni tus datos.'],
  ['Prueba de fuerza', 'Se mete un error a propósito en el código. Si la prueba no lo detecta, es floja y no se aprueba sola.'],
  ['Segunda opinión', 'La IA lee el código sin ver la prueba y dice si cree que la regla se cumple.'],
  ['Aprobación', 'Si la prueba es fuerte y la segunda opinión coincide, la regla se aprueba sola. Si no, queda en el resultado de «Preparar todo» esperando tu revisión.'],
] as const

function TestsHelp({ onClose }: { onClose: () => void }) {
  return (
    <Modal onClose={onClose}>
      <div className="p-5 sm:p-6">
        <div className="flex items-start justify-between gap-3">
          <h2 className="font-semibold">¿Cómo se hacen las pruebas?</h2>
          <button type="button" onClick={onClose} aria-label="Cerrar" className="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200">
            <Icon name="x" className="w-5 h-5" />
          </button>
        </div>
        <ol className="mt-4 space-y-3">
          {HOW.map(([title, text], i) => (
            <li key={title} className="flex gap-3 text-sm">
              <span className="w-6 h-6 shrink-0 grid place-items-center rounded-full bg-brand-50 dark:bg-brand-500/10 text-brand-700 dark:text-brand-300 text-xs font-semibold">{i + 1}</span>
              <span>
                <span className="font-medium">{title}.</span> <span className="text-slate-600 dark:text-slate-300">{text}</span>
              </span>
            </li>
          ))}
        </ol>
        <p className="mt-4 text-sm text-slate-500">Al terminar, vuelve a analizar y mira el resultado por regla en la vista Reglas del reporte.</p>
        <div className="mt-5 flex justify-end">
          <Button onClick={onClose}>Entendido</Button>
        </div>
      </div>
    </Modal>
  )
}
