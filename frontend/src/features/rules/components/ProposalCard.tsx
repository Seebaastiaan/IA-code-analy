import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { toast } from '@/shared/hooks/useToast'
import { Button, Card, Icon, Spinner } from '@/shared/ui'
import { cn } from '@/shared/utils/cn'
import { projectRulesQuery, proposalQuery, rulesApi } from '../api/rules.api'
import type { DoubtAnswer, ProjectRules, ProposalOptions, ProposalView, RulePreview } from '../types'

/**
 * Reglas propuestas para un repo sin requisitos (docs/AGENTE_REGLAS_SIN_DOCUMENTO.md §2). Pensada para quien casi no usa
 * una computadora: botones grandes, una pregunta a la vez y nada que escribir. Primero el giro del sistema, luego las
 * reglas agrupadas por tema con «Sí, todas aplican».
 */
export function ProposalCard({ repoId, data }: { repoId: string; data: ProjectRules }) {
  const source = data.active === 'repo' ? data.repo : data.uploaded
  const rules = source?.valid ? source.rules : []
  const proposal = data.active === 'app' && data.uploaded?.valid ? (data.uploaded.proposal ?? null) : null
  // Sin reglas, sin documento y con IA: el análisis no pudo proponerlas (o todavía no se ha analizado con esta versión)
  const empty = !rules.length && data.active === null && data.cloned && !data.documents.length && data.can_import
  const [changing, setChanging] = useState(false)
  if (!proposal && !empty) return null
  const unconfirmed = rules.filter((r) => r.unconfirmed)
  const askService = !proposal || !proposal.confirmed || changing
  return (
    <div className="space-y-4">
      {askService ? (
        <ServiceCard repoId={repoId} empty={!proposal} onDone={() => setChanging(false)} />
      ) : unconfirmed.length > 0 ? (
        <TopicsCard repoId={repoId} rules={unconfirmed} />
      ) : null}
      {proposal?.confirmed && !changing && (
        <p className="text-sm text-slate-500">
          ¿Me equivoqué de giro?{' '}
          <button type="button" className="underline" onClick={() => setChanging(true)}>
            Cambiarlo
          </button>
        </p>
      )}
    </div>
  )
}

const BIG = 'text-base px-5 py-3'

function ServiceCard({ repoId, empty, onDone }: { repoId: string; empty: boolean; onDone: () => void }) {
  const { data: options, isPending, error } = useQuery(proposalQuery(repoId))
  if (isPending) return <Card className="p-6"><Spinner className="w-5 h-5" /></Card>
  if (error || !options) return null
  if (!options.can_propose)
    return empty && options.reason ? (
      <Card className="p-5 sm:p-6">
        <h2 className="text-lg font-semibold">Tu proyecto no trae reglas</h2>
        <p className="mt-1 text-slate-600 dark:text-slate-300">{options.reason}</p>
      </Card>
    ) : null
  // key: al cambiar lo guardado, las respuestas marcadas empiezan otra vez de lo del servidor
  return <ServiceSteps key={JSON.stringify(options.current)} repoId={repoId} options={options} empty={empty} onDone={onDone} />
}

function ServiceSteps({ repoId, options, empty, onDone }: { repoId: string; options: ProposalOptions; empty: boolean; onDone: () => void }) {
  const queryClient = useQueryClient()
  const current: ProposalView = options.current ?? { services: ['otro'], roles: [], charges: null, confirmed: false }
  const [screen, setScreen] = useState<'ask' | 'pick' | 'more'>('ask')
  const [services, setServices] = useState<string[]>(current.services)
  const roleChoices = [...new Set([...options.detected_roles, ...current.roles])]
  const [roles, setRoles] = useState<string[]>(current.roles.length ? current.roles : options.detected_roles)
  const [charges, setCharges] = useState<boolean | null>(current.charges)
  const byKey = new Map(options.services.map((s) => [s.key, s]))
  const names = services.map((k) => byKey.get(k)).filter(Boolean)

  const propose = useMutation({
    mutationFn: () => rulesApi.propose(repoId, services, roles, charges),
    onSuccess: (next) => {
      queryClient.setQueryData(projectRulesQuery(repoId).queryKey, next)
      void queryClient.invalidateQueries({ queryKey: proposalQuery(repoId).queryKey })
      if (next.messages?.length) toast(next.messages[0])
      onDone()
    },
    onError: (e) => toast(e.message, { tone: 'err' }),
  })
  const toggle = <T,>(list: T[], value: T) => (list.includes(value) ? list.filter((v) => v !== value) : [...list, value])

  if (propose.isPending)
    return (
      <Card className="p-6" aria-live="polite">
        <p className="flex items-center gap-3 text-base">
          <Spinner className="w-5 h-5" />
          Preparando tus reglas… puede tardar hasta un minuto.
        </p>
      </Card>
    )

  return (
    <Card className="p-5 sm:p-6" aria-label="De qué trata tu sistema">
      <h2 className="text-lg font-semibold">{empty ? 'Tu proyecto no trae reglas. Te propongo unas.' : 'Tu proyecto no traía reglas. Te propuse unas.'}</h2>
      {options.limits && (
        <p className="mt-2 flex items-start gap-2 text-sm text-amber-700 dark:text-amber-300">
          <Icon name="alert" className="w-4 h-4 mt-0.5 shrink-0" />
          {options.limits}
        </p>
      )}

      {screen === 'ask' && (
        <>
          <p className="mt-3 text-base">Creo que tu sistema es de:</p>
          <p className="mt-2 text-2xl font-semibold">{names.map((s) => `${s!.emoji} ${s!.label}`).join(' y ')}</p>
          <div className="mt-5 flex flex-wrap gap-3">
            <Button className={BIG} onClick={() => setScreen('more')}>
              <Icon name="check" className="w-5 h-5" />
              Sí, es eso
            </Button>
            <Button className={BIG} variant="secondary" onClick={() => setScreen('pick')}>
              No, es de otra cosa
            </Button>
          </div>
        </>
      )}

      {screen === 'pick' && (
        <>
          <p className="mt-3 text-base">¿De qué es tu sistema? Puedes tocar más de uno.</p>
          <div className="mt-3 grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-2">
            {options.services.map((s) => {
              const on = services.includes(s.key)
              return (
                <button
                  key={s.key}
                  type="button"
                  aria-pressed={on}
                  disabled={!on && services.length >= 3}
                  onClick={() => setServices(toggle(services, s.key))}
                  className={cn(
                    'rounded-xl border-2 p-3 text-left text-base transition disabled:opacity-40',
                    on ? 'border-brand-500 bg-brand-50 dark:bg-brand-500/10' : 'border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-800/40',
                  )}
                >
                  <span className="block text-2xl" aria-hidden>{s.emoji}</span>
                  {s.label}
                </button>
              )
            })}
          </div>
          <Button className={cn(BIG, 'mt-5')} disabled={!services.length} onClick={() => setScreen('more')}>
            Seguir
          </Button>
        </>
      )}

      {screen === 'more' && (
        <>
          {roleChoices.length > 0 && (
            <fieldset className="mt-4">
              <legend className="text-base font-medium">¿Quién usa el sistema?</legend>
              <div className="mt-2 flex flex-wrap gap-2">
                {roleChoices.map((r) => (
                  <label key={r} className="flex items-center gap-2 rounded-xl border-2 border-slate-200 dark:border-slate-700 px-4 py-2.5 text-base cursor-pointer has-[:checked]:border-brand-500">
                    <input type="checkbox" className="w-5 h-5" checked={roles.includes(r)} onChange={() => setRoles(toggle(roles, r))} />
                    {r.charAt(0).toUpperCase() + r.slice(1)}
                  </label>
                ))}
              </div>
            </fieldset>
          )}
          <fieldset className="mt-5">
            <legend className="text-base font-medium">¿El sistema cobra dinero?</legend>
            <div className="mt-2 flex gap-3">
              {([
                [true, 'Sí'],
                [false, 'No'],
              ] as const).map(([value, label]) => (
                <Button key={label} className={BIG} variant={charges === value ? 'primary' : 'secondary'} aria-pressed={charges === value} onClick={() => setCharges(value)}>
                  {label}
                </Button>
              ))}
            </div>
          </fieldset>
          <div className="mt-6 flex flex-wrap items-center gap-3">
            <Button className={BIG} onClick={() => propose.mutate()}>
              <Icon name="check" className="w-5 h-5" />
              Correcto
            </Button>
            <button type="button" className="text-sm underline text-slate-500" onClick={() => setScreen('pick')}>
              Cambiar el giro
            </button>
          </div>
        </>
      )}
    </Card>
  )
}

function TopicsCard({ repoId, rules }: { repoId: string; rules: RulePreview[] }) {
  const groups = new Map<string, RulePreview[]>()
  for (const r of rules) {
    const topic = r.topic || 'General'
    groups.set(topic, [...(groups.get(topic) ?? []), r])
  }
  return (
    <Card className="p-5 sm:p-6" aria-label="Reglas propuestas">
      <h2 className="text-lg font-semibold">¿Tu sistema debe cumplir estas reglas?</h2>
      <p className="mt-1 text-slate-600 dark:text-slate-300">Solo se comprueban las que digas que sí. Las que no apliquen, quítalas.</p>
      <div className="mt-4 space-y-3">
        {[...groups].map(([topic, list]) => (
          <TopicGroup key={topic} repoId={repoId} topic={topic} rules={list} />
        ))}
      </div>
    </Card>
  )
}

function TopicGroup({ repoId, topic, rules }: { repoId: string; topic: string; rules: RulePreview[] }) {
  const queryClient = useQueryClient()
  const [oneByOne, setOneByOne] = useState(false)
  const confirm = useMutation({
    mutationFn: ({ ids, answer }: { ids: string[]; answer: DoubtAnswer }) => rulesApi.confirm(repoId, ids, answer),
    onSuccess: (next) => {
      queryClient.setQueryData(projectRulesQuery(repoId).queryKey, next)
      if (next.messages?.length) toast(next.messages[0])
    },
    onError: (e) => toast(e.message, { tone: 'err' }),
  })
  const busy = confirm.isPending
  return (
    <section className="rounded-2xl border border-slate-200 dark:border-slate-800 p-4">
      <h3 className="text-base font-semibold">
        {topic} · {rules.length} regla{rules.length === 1 ? '' : 's'}
      </h3>
      <ul className="mt-2 space-y-2">
        {rules.map((r) => (
          <li key={r.id} className={cn(oneByOne && 'rounded-xl bg-slate-50 dark:bg-slate-900/40 p-3')}>
            <p className="flex items-start gap-2 text-base">
              <Icon name="check" className="w-5 h-5 mt-0.5 shrink-0 text-emerald-600" />
              <span>{r.title}</span>
            </p>
            {oneByOne && (
              <>
                {r.description && r.description !== r.title && <p className="mt-1 ml-7 text-sm text-slate-500">{r.description}</p>}
                <div className="mt-2 ml-7 flex flex-wrap gap-2">
                  <Button disabled={busy} onClick={() => confirm.mutate({ ids: [r.id], answer: 'si' })} aria-label={`Sí aplica: ${r.title}`}>
                    Sí, aplica
                  </Button>
                  <Button variant="secondary" disabled={busy} onClick={() => confirm.mutate({ ids: [r.id], answer: 'no' })} aria-label={`No aplica: ${r.title}`}>
                    No aplica, quitarla
                  </Button>
                </div>
              </>
            )}
          </li>
        ))}
      </ul>
      {!oneByOne && (
        <div className="mt-4 flex flex-wrap gap-3">
          <Button className={BIG} disabled={busy} onClick={() => confirm.mutate({ ids: rules.map((r) => r.id), answer: 'si' })}>
            {busy ? <Spinner className="w-5 h-5" /> : <Icon name="check" className="w-5 h-5" />}
            Sí, todas aplican
          </Button>
          <Button className={BIG} variant="secondary" disabled={busy} onClick={() => setOneByOne(true)}>
            Ver una por una
          </Button>
        </div>
      )}
    </section>
  )
}
