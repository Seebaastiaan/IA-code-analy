import { Link } from 'react-router'
import { STATUS } from '@/features/rules/utils/rules'
import { paths } from '@/shared/constants/paths'
import { Card, Chip, Icon, SeverityBadge } from '@/shared/ui'
import { cn } from '@/shared/utils/cn'
import type { RuleChange, RuleChangeKind, RulesDiff } from '../types'

const GROUPS: { kind: RuleChangeKind; title: string }[] = [
  { kind: 'empeoro', title: 'Dejaron de cumplirse' },
  { kind: 'mejoro', title: 'Ahora se cumplen' },
  { kind: 'otro', title: 'Cambiaron de estado' },
  { kind: 'nueva', title: 'Reglas nuevas en B' },
  { kind: 'quitada', title: 'Ya no están en B' },
]

const TONE: Record<RuleChangeKind, string> = {
  empeoro: 'text-rose-700 dark:text-rose-300',
  mejoro: 'text-emerald-700 dark:text-emerald-300',
  otro: 'text-slate-700 dark:text-slate-200',
  nueva: 'text-slate-700 dark:text-slate-200',
  quitada: 'text-slate-700 dark:text-slate-200',
}

function StatusChip({ status }: { status: RuleChange['before'] }) {
  if (!status) return <span className="text-xs text-slate-400">—</span>
  return <Chip tone={STATUS[status].tone}>{STATUS[status].label}</Chip>
}

/**
 * Regla por regla, qué cambió de A a B (como «Nuevos» y «Resueltos» para los hallazgos). Lo primero es lo que dejó de
 * cumplirse: algo que cambió en el código la rompió.
 */
export function RulesChanges({ repoId, reportB, rules }: { repoId: string; reportB: string; rules: RulesDiff }) {
  const side = (checked: boolean, cumplen: number, total: number) => (checked ? `${cumplen} de ${total}` : 'sin reglas revisadas')
  return (
    <Card className="mt-4 overflow-hidden" aria-label="Reglas de negocio: qué cambió">
      <div className="p-5 border-b border-slate-200 dark:border-slate-800 flex flex-wrap items-center gap-x-3 gap-y-1">
        <span className="w-7 h-7 rounded-lg grid place-items-center bg-violet-100 text-violet-600 dark:bg-violet-500/15 dark:text-violet-300">
          <Icon name="check" className="w-4 h-4" />
        </span>
        <h2 className="font-semibold">Reglas de negocio</h2>
        <p className="text-sm text-slate-500">
          Se cumplen: <b className="tabular-nums">{side(rules.a_checked, rules.a_cumplen, rules.a_total)}</b> en A →{' '}
          <b className="tabular-nums">{side(rules.b_checked, rules.b_cumplen, rules.b_total)}</b> en B
        </p>
        <Link to={paths.report(repoId, reportB, { tab: 'reglas' })} className="ml-auto text-sm text-brand-600 dark:text-brand-300 hover:underline">
          Ver las reglas de B
        </Link>
      </div>
      {!rules.a_checked || !rules.b_checked ? (
        <p className="px-5 py-4 text-sm text-slate-500">
          {rules.a_checked ? 'B' : 'A'} no revisó reglas de negocio (es anterior a aprobarlas o no había reglas listas): compara dos análisis que
          las tengan para ver qué cambió.
        </p>
      ) : !rules.changes.length ? (
        <p className="px-5 py-4 text-sm text-slate-400">Ninguna regla cambió de estado</p>
      ) : (
        <div className="divide-y divide-slate-100 dark:divide-slate-800">
          {GROUPS.map(({ kind, title }) => {
            const items = rules.changes.filter((c) => c.kind === kind)
            if (!items.length) return null
            return (
              <section key={kind} className="px-5 py-3" aria-label={title}>
                <h3 className={cn('text-sm font-semibold', TONE[kind])}>
                  {title} ({items.length})
                </h3>
                <ul className="mt-2 space-y-2">
                  {items.map((c) => (
                    <li key={c.id} className="flex flex-wrap items-center gap-x-3 gap-y-1 text-sm">
                      <SeverityBadge sev={c.severity} />
                      <span className="min-w-0 flex-1">
                        <span className="font-mono text-xs text-slate-500 mr-2">{c.id}</span>
                        {c.title}
                      </span>
                      <span className="flex items-center gap-1.5">
                        <StatusChip status={c.before} />
                        <Icon name="arrow" className="w-3.5 h-3.5 text-slate-400" />
                        <StatusChip status={c.after} />
                      </span>
                    </li>
                  ))}
                </ul>
              </section>
            )
          })}
        </div>
      )}
    </Card>
  )
}
