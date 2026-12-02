import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { toast } from '@/shared/hooks/useToast'
import { Button, Card, Icon, Spinner } from '@/shared/ui'
import { ruleTestsQuery, rulesApi, useRuleTests } from '../api/rules.api'
import { useAutoVerify } from '../hooks/useAutoVerify'
import type { RuleTestsView } from '../types'
import { brokenReason, reviewPlan, type Decision } from '../utils/review'

const plural = (n: number, one: string, many: string) => `${n} ${n === 1 ? one : many}`

function DecisionItem({ item, busy, onYes, onNo }: { item: Decision; busy: boolean; onYes: () => void; onNo: () => void }) {
  const { row } = item
  const blocked = row.test?.blocked ?? null
  return (
    <li className="py-4 first:pt-0 last:pb-0">
      <p className="text-sm">
        <span className="font-mono text-xs text-slate-500 mr-2">{row.id}</span>
        <span className="font-medium">{row.title}</span>
      </p>
      <p className="mt-2 rounded-lg bg-slate-50 dark:bg-slate-800/60 px-3 py-2 text-sm text-slate-700 dark:text-slate-200">{item.finding}</p>
      {item.notes.map((n) => (
        <p key={n} className="mt-1 text-xs text-slate-500">
          {n}
        </p>
      ))}
      <p className="mt-2 text-sm font-medium">{item.question}</p>
      <div className="mt-2 flex flex-wrap gap-2">
        <Button variant="secondary" onClick={onYes} disabled={busy || Boolean(blocked)} title={blocked ?? undefined}>
          <Icon name="check" className="w-4 h-4" />
          {item.yes}
        </Button>
        <Button variant="secondary" onClick={onNo} disabled={busy}>
          <Icon name="x" className="w-4 h-4" />
          {item.no}
        </Button>
      </div>
    </li>
  )
}

/**
 * Lo que dejó «Preparar todo», separado por lo que hay que hacer: preguntas de sí o no que solo una persona puede
 * contestar, y lo que el programa arregla solo con un botón. Aprobar se puede deshacer desde el aviso.
 */
export function ReviewCard({ repoId }: { repoId: string }) {
  const queryClient = useQueryClient()
  const { data } = useRuleTests(repoId)
  const { running, run } = useAutoVerify(repoId)
  const [showWeak, setShowWeak] = useState(false)
  const save = (view: RuleTestsView) => queryClient.setQueryData(ruleTestsQuery(repoId).queryKey, view)

  const approve = useMutation({
    mutationFn: (id: string) => rulesApi.approveTests(repoId, [id]),
    onSuccess: (view, id) => {
      save(view)
      // Más tiempo que un aviso normal: da para leerlo y deshacer
      toast(`${id}: prueba aprobada. Cuenta desde el siguiente análisis.`, {
        ms: 10_000,
        action: { label: 'Deshacer', onClick: () => void rulesApi.unapproveTests(repoId, [id]).then(save, (e: Error) => toast(e.message, { tone: 'err' })) },
      })
    },
    onError: (e) => toast(e.message, { tone: 'err' }),
  })
  const discard = useMutation({
    mutationFn: (id: string) => rulesApi.removeTest(repoId, id),
    onSuccess: (view, id) => {
      save(view)
      toast(`${id}: prueba descartada. «Arreglarlas» escribe una nueva.`)
    },
    onError: (e) => toast(e.message, { tone: 'err' }),
  })
  const busy = approve.isPending || discard.isPending

  const plan = reviewPlan(data)
  const toFix = plan.weak.length + plan.broken.length + plan.missing
  // Sin ninguna prueba todavía no hay resultado: lo que toca es «Preparar todo», en la tarjeta de arriba
  const started = (data?.rules ?? []).some((r) => r.test)
  if (running || data?.busy || !started || (!plan.decisions.length && !toFix)) return null

  return (
    <Card className="p-5 sm:p-6">
      <h2 className="font-semibold">Resultado de «Preparar todo»</h2>
      {plan.ready > 0 && (
        <p className="mt-1 flex items-center gap-1.5 text-sm text-emerald-700 dark:text-emerald-300">
          <Icon name="check" className="w-4 h-4" />
          {plural(plan.ready, 'regla lista', 'reglas listas')}: se comprueban en el siguiente análisis.
        </p>
      )}

      {plan.decisions.length > 0 && (
        <section className="mt-5" aria-label="Necesito que decidas">
          <h3 className="text-sm font-semibold text-slate-700 dark:text-slate-200">Necesito que decidas ({plan.decisions.length})</h3>
          <ul className="mt-3 divide-y divide-slate-100 dark:divide-slate-800">
            {plan.decisions.map((item) => (
              <DecisionItem key={item.row.id} item={item} busy={busy} onYes={() => approve.mutate(item.row.id)} onNo={() => discard.mutate(item.row.id)} />
            ))}
          </ul>
        </section>
      )}

      {toFix > 0 && (
        <section className="mt-5 rounded-xl border border-slate-200 dark:border-slate-800 p-4" aria-label="Las arreglo yo">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <h3 className="text-sm font-semibold text-slate-700 dark:text-slate-200">Las arreglo yo ({toFix})</h3>
              <ul className="mt-1 space-y-0.5 text-sm text-slate-600 dark:text-slate-300">
                {plan.weak.length > 0 && <li>{plural(plan.weak.length, 'prueba no detectó', 'pruebas no detectaron')} errores puestos a propósito</li>}
                {plan.broken.length > 0 && <li>{plural(plan.broken.length, 'prueba no pudo', 'pruebas no pudieron')} preparar sus datos (no es culpa del código)</li>}
                {plan.missing > 0 && <li>{plural(plan.missing, 'regla todavía no tiene', 'reglas todavía no tienen')} prueba</li>}
              </ul>
            </div>
            <Button onClick={() => void run()}>
              <Icon name="bolt" className="w-4 h-4" />
              Arreglarlas (3 a 8 min)
            </Button>
          </div>
          {plan.weak.length > 0 && (
            <>
              <button type="button" onClick={() => setShowWeak(!showWeak)} aria-expanded={showWeak} className="mt-2 text-xs text-slate-500 hover:underline">
                {showWeak ? 'Ocultar' : 'Ver cuáles no detectaron errores'}
              </button>
              {showWeak && (
                <ul className="mt-2 space-y-1.5">
                  {plan.weak.map((r) => (
                    <li key={r.id} className="flex flex-wrap items-center justify-between gap-2 text-xs">
                      <span>
                        <span className="font-mono text-slate-500 mr-1.5">{r.id}</span>
                        {r.title}
                        {r.test?.strength && <span className="text-slate-500"> · no detectó {r.test.strength.total - r.test.strength.killed} de {r.test.strength.total} errores</span>}
                      </span>
                      <button
                        type="button"
                        onClick={() => approve.mutate(r.id)}
                        disabled={busy || Boolean(r.test?.blocked)}
                        className="text-slate-500 hover:text-slate-700 dark:hover:text-slate-200 hover:underline disabled:opacity-50"
                      >
                        {approve.isPending && approve.variables === r.id ? <Spinner className="w-3 h-3" /> : 'Aprobar de todos modos'}
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </>
          )}
          {plan.broken.length > 0 && (
            <div className="mt-3">
              <p className="text-xs font-medium text-slate-600 dark:text-slate-300">Por qué se rompieron</p>
              <ul className="mt-1.5 space-y-1.5" aria-label="Pruebas rotas">
                {plan.broken.map((r) => (
                  <li key={r.id} className="text-xs">
                    <span className="font-mono text-slate-500 mr-1.5">{r.id}</span>
                    <span className="font-medium">{r.title}</span>
                    <span className="block mt-0.5 text-slate-500 break-words">{brokenReason(r)}</span>
                  </li>
                ))}
              </ul>
              {/* «Arreglarlas» las reescribe una vez por corrida con el error a la vista; si vuelven a romperse se queda igual */}
              <p className="mt-2 text-xs text-slate-500">
                «Arreglarlas» las reescribe una vez viendo este error. Si después siguen aquí, la IA no supo crear esos datos: revisa el arnés en
                «Herramientas avanzadas» o déjalas sin verificar (no suben ni bajan el score).
              </p>
            </div>
          )}
        </section>
      )}

      <p className="mt-4 text-xs text-slate-500">Si no decides nada, esas reglas salen «Sin verificar» en el reporte.</p>
    </Card>
  )
}
