import { useState } from 'react'
import { Link } from 'react-router'
import { paths } from '@/shared/constants/paths'
import { Button, Card, Chip, EmptyState, ErrorState, Icon, InfoTip, PageLoader, SegmentedControl, SeverityBadge, Spinner } from '@/shared/ui'
import { cn } from '@/shared/utils/cn'
import { useAppChanges } from '@/features/editor/api/changes.api'
import { useProjectRules, useReportRules } from '../api/rules.api'
import { useFixRule } from '../hooks/useFixRule'
import type { BusinessRuleResult, BusinessRules } from '../types'
import { draftCount, filterRules, LEVEL, LIGHT, OUTCOME, plain, plainSummary, RESULTS_ID, STATUS, testFunction, type StatusFilter } from '../utils/rules'
import { RulesSettings } from './RulesSettings'

const FILTERS: { value: StatusFilter; label: string }[] = [
  { value: 'todas', label: 'Todas' },
  { value: 'no_cumple', label: 'No cumple' },
  { value: 'prueba_rota', label: 'Prueba rota' },
  { value: 'sin_verificar', label: 'Sin verificar' },
  { value: 'cumple', label: 'Cumple' },
]

function Notices({ data, repoId }: { data: BusinessRules; repoId: string }) {
  const withTests = data.rules.some((r) => r.tests.length)
  return (
    <>
      {data.origin === 'app' && data.repo_error && (
        <div className="px-5 py-2.5 text-sm bg-amber-50 text-amber-800 dark:bg-amber-500/10 dark:text-amber-200 border-b border-amber-200/60 dark:border-amber-500/20">
          <p>
            Reglas corregidas en la app: el archivo del repositorio tiene errores y no se usó.{' '}
            <Link to={paths.settings(repoId, 'reglas')} className="font-medium underline">
              Descarga las corregidas para subirlas al repo
            </Link>
            .
          </p>
          <p className="mt-1 font-mono text-xs">{data.repo_error}</p>
        </div>
      )}
      {withTests && !data.tests_ran && (
        <p className="px-5 py-2.5 text-sm text-slate-500 bg-slate-50/60 dark:bg-slate-950/40 border-b border-slate-100 dark:border-slate-800">
          Las pruebas ligadas a reglas no se ejecutaron en este análisis (sin sandbox o sin pytest): sus reglas quedan sin verificar.
        </p>
      )}
      {data.warnings.length > 0 && (
        <div className="px-5 py-2.5 text-sm border-b border-slate-100 dark:border-slate-800">
          <p className="font-medium text-amber-700 dark:text-amber-300">Avisos</p>
          <ul className="mt-1 list-disc pl-5 text-slate-500 space-y-0.5">
            {data.warnings.map((w) => (
              <li key={w} className="font-mono text-xs">
                {w}
              </li>
            ))}
          </ul>
        </div>
      )}
    </>
  )
}

/** Reglas corregidas con IA después del último análisis: todavía no se comprueban */
function useFixedRules(repoId: string): Set<string> {
  const { data } = useAppChanges(repoId)
  return new Set((data?.rule_fixes ?? []).map((f) => f.rule_id))
}

function RuleDetail({ rule, repoId }: { rule: BusinessRuleResult; repoId: string }) {
  const fix = useFixRule(repoId)
  const fixed = useFixedRules(repoId).has(rule.id)
  const violated = rule.status === 'no_cumple' || rule.status === 'no_implementada'
  // Las reglas propuestas sin documento no tienen «documento» que mande: la persona confirmó que aplican
  const { data: project } = useProjectRules(repoId)
  const active = project?.active === 'repo' ? project.repo : project?.uploaded
  const proposed = active?.rules.some((r) => r.id === rule.id && r.origin === 'propuesta') ?? false
  return (
    <div className="px-4 sm:px-5 pb-4 pt-1 space-y-3 text-sm break-words bg-slate-50/60 dark:bg-slate-950/30">
      {violated && (
        <div className="rounded-xl border border-rose-200 dark:border-rose-500/30 bg-rose-50/60 dark:bg-rose-500/10 p-3.5">
          <p className="font-medium text-rose-700 dark:text-rose-300">
            {proposed ? 'Tú confirmaste esta regla: el código tiene que seguirla.' : 'El documento manda: el código tiene que seguir a la regla.'}
          </p>
          <p className="mt-0.5 text-xs text-slate-600 dark:text-slate-300">
            La IA propone el cambio mínimo en el código (nunca en la regla ni en su prueba) y lo ves como diff en el editor antes de guardar.
          </p>
          {fixed && (
            <p className="mt-2 text-xs font-medium text-brand-700 dark:text-brand-300">
              Ya la corregiste en la app: el siguiente análisis aplica el cambio y vuelve a correr su prueba.
            </p>
          )}
          <Button className="mt-2" variant={fixed ? 'secondary' : 'primary'} onClick={() => fix.mutate(rule.id)} disabled={fix.isPending}>
            {fix.isPending ? <Spinner className="w-4 h-4" /> : <Icon name="sparkle" className="w-4 h-4" />}
            {fixed ? 'Corregir otra vez con IA' : 'Corregir con IA'}
          </Button>
        </div>
      )}
      <p className="text-slate-600 dark:text-slate-300 break-words">{rule.description}</p>
      {rule.criterion && (
        <p>
          <span className="text-slate-400">Criterio de aceptación: </span>
          {rule.criterion}
        </p>
      )}
      {(rule.story || rule.owner || rule.paths.length > 0) && (
        <p className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-500">
          {rule.story && <span>Historia: {rule.story}</span>}
          {rule.owner && <span>Responsable: {rule.owner}</span>}
          {rule.paths.length > 0 && <span className="font-mono">Rutas: {rule.paths.join(', ')}</span>}
        </p>
      )}
      <p className="text-slate-500">{rule.detail}</p>

      {rule.tests.length > 0 && (
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-400 mb-1.5">Pruebas</p>
          <ul className="space-y-1">
            {rule.tests.map((t) => (
              <li key={t.name} className="flex flex-wrap items-center gap-2">
                <Chip tone={OUTCOME[t.outcome]?.tone ?? 'neutral'}>{OUTCOME[t.outcome]?.label ?? t.outcome}</Chip>
                <Link to={paths.editor(repoId, { file: t.file, line: t.line })} className="font-mono text-xs hover:underline" title={t.name}>
                  {t.file}:{t.line} · {testFunction(t.name)}
                </Link>
                {t.message && <span className="text-xs text-rose-600 dark:text-rose-400 truncate max-w-full">{t.message}</span>}
              </li>
            ))}
          </ul>
        </div>
      )}

      {rule.evidence.length > 0 && (
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-400 mb-1.5">
            Evidencia del patrón{rule.evidence_total > rule.evidence.length && ` (${rule.evidence.length} de ${rule.evidence_total})`}
          </p>
          <ul className="space-y-1">
            {rule.evidence.map((e) => (
              <li key={`${e.file}:${e.line}:${e.text}`} className="font-mono text-xs flex gap-2 min-w-0">
                <Link to={paths.editor(repoId, { file: e.file, line: e.line })} className="shrink-0 text-brand-600 dark:text-brand-300 hover:underline">
                  {e.file}:{e.line}
                </Link>
                <span className="truncate text-slate-500">{e.text}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {rule.level === 'ninguno' && rule.status === 'sin_verificar' && (
        <p className="text-xs text-slate-500">
          Para comprobarla, pulsa «Preparar todo» en{' '}
          <Link to={paths.settings(repoId, 'reglas')} className="text-brand-600 dark:text-brand-300 hover:underline">
            Configuración → Reglas
          </Link>
          : el programa le escribe una prueba.
        </p>
      )}
    </div>
  )
}

/**
 * Pestaña Reglas del reporte: arriba todo el flujo de reglas de negocio de ESTE proyecto (los cuatro pasos de
 * Configuración → Reglas: importar, preguntas y aprobación, preparar todo y resultado), y abajo lo que dijo este análisis.
 */
export function RulesTab({ repoId, reportId, weight = 0 }: { repoId: string; reportId: string; weight?: number }) {
  return (
    <div className="mt-4 space-y-6">
      <section aria-label="Reglas de negocio de este proyecto">
        <RulesSettings repoId={repoId} inReport />
      </section>
      <RuleResults repoId={repoId} reportId={reportId} weight={weight} />
    </div>
  )
}

/**
 * Lo que dijo este análisis de las reglas: matriz regla → estado → evidencia (prueba o archivo:línea). Sin reglas o con
 * todas en borrador no muestra nada: el flujo de arriba ya dice qué hacer.
 */
function RuleResults({ repoId, reportId, weight }: { repoId: string; reportId: string; weight: number }) {
  const { data, error, isPending, refetch } = useReportRules(repoId, reportId)
  const [status, setStatus] = useState<StatusFilter>('todas')
  const [open, setOpen] = useState<string | null>(null)
  const fixed = useFixedRules(repoId)

  if (error) return <ErrorState error={error} onRetry={() => void refetch()} />
  if (isPending) return <PageLoader />

  const settings = (
    <Link to={paths.settings(repoId, 'reglas')} className="text-brand-600 dark:text-brand-300 hover:underline">
      Configuración → Reglas de negocio
    </Link>
  )
  if (!data.checked)
    return (
      <Card id={RESULTS_ID}>
        <EmptyState icon="clock" title="Este análisis es anterior a las reglas de negocio">
          Vuelve a analizar el repositorio para verificarlas.
        </EmptyState>
      </Card>
    )
  // Sin reglas, o todas en borrador: los pasos de arriba (importar, preguntas y aprobación) dicen qué hacer
  if (!data.source) return null
  if (!data.error && data.summary.total === 0 && draftCount(data.warnings) > 0) return null
  if (data.error)
    return (
      <Card id={RESULTS_ID} className="p-5">
        <h2 className="font-semibold flex items-center gap-2 text-rose-600 dark:text-rose-400">
          <Icon name="alert" className="w-4 h-4" />
          {data.source} no es válido
        </h2>
        <p className="mt-2 font-mono text-sm">{data.error}</p>
        <p className="mt-3 text-sm text-slate-500">Las reglas no se verificaron en este análisis. Valida el archivo en {settings}.</p>
      </Card>
    )

  const list = filterRules(data.rules, status)
  const { summary } = data

  return (
    <Card id={RESULTS_ID} className="overflow-hidden">
      <div className="p-4 sm:px-5 border-b border-slate-200 dark:border-slate-800 flex flex-col lg:flex-row gap-3 lg:items-center lg:justify-between">
        <div className="min-w-0">
          <h2 className="font-semibold">Reglas de negocio · {data.project}</h2>
          <p className="text-xs text-slate-400 mt-0.5 font-mono truncate">{data.source}</p>
        </div>
        <div className="flex flex-wrap items-center gap-2" aria-label="Resumen de reglas">
          <Chip tone="success">{summary.cumple} cumplen</Chip>
          <Chip tone="danger">{summary.no_cumple} no cumplen</Chip>
          {summary.no_implementada > 0 && <Chip tone="danger">{summary.no_implementada} no implementada(s)</Chip>}
          {summary.prueba_rota > 0 && <Chip tone="brand">{summary.prueba_rota} con la prueba rota</Chip>}
          <Chip>{summary.sin_verificar} sin verificar</Chip>
          {summary.fuera_del_codigo > 0 && <Chip>{summary.fuera_del_codigo} fuera del código</Chip>}
        </div>
      </div>
      {summary.total > 0 && (
        <p className="px-4 sm:px-5 py-3 text-sm font-medium border-b border-slate-100 dark:border-slate-800">{plainSummary(data.rules)}</p>
      )}
      {!!data.regressions?.length && (
        <p role="alert" className="px-4 sm:px-5 py-3 text-sm border-b border-rose-100 dark:border-rose-900/50 bg-rose-50 dark:bg-rose-950/30 text-rose-800 dark:text-rose-200">
          {data.regressions.length === 1 ? 'Dejó de cumplirse' : `Dejaron de cumplirse ${data.regressions.length} reglas`} desde el análisis #{data.previous_num}:{' '}
          {data.regressions
            .map((id) => {
              const r = data.rules.find((x) => x.id === id)
              return r ? `${id} · ${r.title}` : id
            })
            .join('; ')}
          . Míralas primero: algo que cambió en el código las rompió.
        </p>
      )}
      <Notices data={data} repoId={repoId} />
      <div className="px-4 sm:px-5 py-3 border-b border-slate-100 dark:border-slate-800 flex items-center justify-between gap-3">
        <SegmentedControl options={FILTERS} value={status} onChange={setStatus} />
        <Link to={paths.settings(repoId)} className="hidden sm:block text-xs text-slate-400 hover:underline" title="El peso de las reglas en el score se cambia en Configuración → General">
          {weight > 0 ? `Pesan ${weight} % en el score: ajustar` : 'Pesan 0 % en el score: ajustar'}
        </Link>
      </div>

      {!summary.total ? (
        <EmptyState icon="doc" title={`${data.source} no declara reglas`} />
      ) : !list.length ? (
        <EmptyState title="Sin reglas con ese estado" />
      ) : (
        <table className="block md:table w-full text-sm">
          <thead className="hidden md:table-header-group text-left text-xs text-slate-400 uppercase tracking-wide">
            <tr className="border-b border-slate-100 dark:border-slate-800">
              <th className="px-5 py-2 font-medium">Regla</th>
              <th className="px-3 py-2 font-medium">
                Severidad{' '}
                <InfoTip label="Severidad">
                  <span className="block mb-1.5">Qué tan grave es que la regla no se cumpla.</span>
                  <span className="block"><b>Alta:</b> toca dinero, seguridad, permisos o datos personales.</span>
                  <span className="block"><b>Media:</b> afecta la operación del negocio.</span>
                  <span className="block"><b>Baja:</b> no toca dinero, seguridad ni datos personales, y el negocio sigue operando aunque falle (por ejemplo, un texto, un formato o un dato opcional).</span>
                  <span className="block mt-1.5 text-slate-500">En la nota de reglas de negocio una alta vale 3, una media 2 y una baja 1.</span>
                </InfoTip>
              </th>
              <th className="px-3 py-2 font-medium">Estado</th>
              <th className="px-3 py-2 font-medium">
                Verificación{' '}
                <InfoTip label="Verificación">
                  <span className="block mb-1.5">Con qué se comprobó la regla. Si se cumple o no lo dice «Estado».</span>
                  <span className="block"><b>Pruebas:</b> se corrió una prueba escrita para esta regla.</span>
                  <span className="block"><b>Patrón:</b> se buscó en el código un texto que debe (o no debe) aparecer.</span>
                  <span className="block"><b>Pruebas y patrón:</b> las dos; es lo más confiable.</span>
                  <span className="block"><b>Sin verificación:</b> no hubo con qué comprobarla.</span>
                </InfoTip>
              </th>
              <th className="px-5 py-2 font-medium">Evidencia</th>
            </tr>
          </thead>
          {list.map((r) => {
            const expanded = open === r.id
            const evidence = r.tests.length ? `${r.tests.length} prueba(s)` : r.evidence_total ? `${r.evidence_total} coincidencia(s)` : '—'
            return (
              <tbody key={r.id} className="block md:table-row-group border-b border-slate-100 dark:border-slate-800 last:border-0">
                <tr
                  className="cursor-pointer hover:bg-slate-50 dark:hover:bg-slate-800/40 flex flex-wrap items-center gap-2 px-4 py-3 md:table-row md:p-0"
                  onClick={() => setOpen(expanded ? null : r.id)}
                >
                  <td className="w-full md:w-auto md:px-5 md:py-3">
                    {/* El clic sube a la fila; el botón da el foco y el estado para teclado y lectores de pantalla */}
                    <button type="button" aria-expanded={expanded} className="text-left flex items-start gap-2 min-w-0">
                      <Icon name="chevron" className={cn('w-4 h-4 mt-0.5 shrink-0 text-slate-400 transition', expanded && 'rotate-90')} />
                      <span className="min-w-0">
                        <span className="font-mono text-xs text-slate-500 mr-2">{r.id}</span>
                        <span className="font-medium break-words">{r.title}</span>
                        <span className="block text-xs font-normal text-slate-500 mt-0.5">
                          {LIGHT[plain(r).light].dot} {plain(r).text}
                        </span>
                      </span>
                    </button>
                  </td>
                  <td className="md:px-3 md:py-3">
                    <SeverityBadge sev={r.severity} />
                  </td>
                  <td className="md:px-3 md:py-3">
                    <Chip tone={STATUS[r.status].tone}>{STATUS[r.status].label}</Chip>
                    {fixed.has(r.id) && (
                      <Chip tone="brand" className="mt-1 md:flex md:w-fit" title="Corregida con IA y guardada: el siguiente análisis aplica el cambio y vuelve a correr su prueba">
                        Corregida · falta analizar
                      </Chip>
                    )}
                  </td>
                  <td className="md:px-3 md:py-3 text-xs text-slate-500">{LEVEL[r.level]}</td>
                  <td className="md:px-5 md:py-3 text-xs text-slate-500">{evidence}</td>
                </tr>
                {expanded && (
                  <tr className="block md:table-row">
                    <td colSpan={5} className="block md:table-cell">
                      <RuleDetail rule={r} repoId={repoId} />
                    </td>
                  </tr>
                )}
              </tbody>
            )
          })}
        </table>
      )}
    </Card>
  )
}
