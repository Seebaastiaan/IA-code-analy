import type { RuleTestRow, RuleTestsView } from '../types'

/**
 * Lo que quedó después de «Preparar todo» (como app.projects.preparar.trusted_by_program, al revés), separado por lo que
 * hay que hacer:
 * - `decisions`: lo que solo una persona puede decidir, como una pregunta de sí o no sobre el negocio;
 * - `weak`, `broken`, `missing`: lo que el programa arregla solo al volver a preparar (no se le pregunta a nadie).
 */
export interface Decision {
  row: RuleTestRow
  /** true = la prueba dice que se cumple */
  passes: boolean
  /** Lo que encontró la prueba (o la segunda opinión), en una frase */
  finding: string
  question: string
  /** Botón que aprueba la prueba */
  yes: string
  /** Botón que la descarta para escribirla de nuevo */
  no: string
  /** Contexto que ayuda a decidir */
  notes: string[]
}

export interface ReviewPlan {
  decisions: Decision[]
  /** Pasan, pero no detectaron todos los errores puestos a propósito */
  weak: RuleTestRow[]
  /** No pudieron preparar su caso (no es culpa del código) */
  broken: RuleTestRow[]
  /** Reglas aprobadas que todavía no tienen prueba (p. ej. la descartaron) */
  missing: number
  /** Pruebas aprobadas: se comprueban en el siguiente análisis */
  ready: number
}

const MAX_FINDING = 200

const clip = (text: string) => (text.length > MAX_FINDING ? `${text.slice(0, MAX_FINDING)}…` : text)

const isWeak = (r: RuleTestRow) => r.test?.run?.verdict === 'cumple' && (r.test.strength?.status === 'parcial' || r.test.strength?.status === 'debil')

function decision(row: RuleTestRow): Decision {
  const run = row.test!.run!
  const passes = run.verdict === 'cumple'
  const notes: string[] = []
  if (!passes) {
    const failure = run.tests.find((t) => t.outcome === 'failed' && t.message)?.message ?? run.detail
    if (row.crosscheck.status === 'discrepa') notes.push('La IA leyó el código y cree que la regla sí está implementada.')
    if (row.crosscheck.status === 'sin_revisar') notes.push('No hubo segunda opinión: la IA no respondió.')
    if (row.repo_tests > 0) notes.push(`El repositorio trae ${row.repo_tests === 1 ? 'su propia prueba' : `${row.repo_tests} pruebas propias`} de esta regla: compara con su resultado en el análisis.`)
    return {
      row, passes, notes,
      finding: `La prueba encontró esto: ${clip(failure)}`,
      question: '¿Eso es lo que pide el documento?',
      yes: 'Sí, es un error del código',
      no: 'No, la prueba se equivocó',
    }
  }
  const missingPart = row.crosscheck.status === 'discrepa'
  return {
    row, passes, notes,
    finding: missingPart
      ? `La prueba dice que se cumple, pero la IA leyó el código y cree que falta algo: ${clip(row.evidence?.summary || row.crosscheck.note)}`
      : row.crosscheck.status === 'coincide'
        ? 'La prueba dice que se cumple, pero no se pudo medir si detecta errores.'
        : 'La prueba dice que se cumple, pero no se pudo confirmar con una segunda revisión.',
    question: missingPart ? '¿El código lo cubre?' : '¿El resultado te parece correcto?',
    yes: 'Sí, confío en la prueba',
    no: 'No, vuelve a escribirla',
  }
}

/** Por qué se rompió la prueba, en una frase: el error del primer caso que falló o el resumen de la corrida */
export function brokenReason(row: RuleTestRow): string {
  const run = row.test?.run
  const failure = run?.tests.find((t) => t.outcome !== 'passed' && t.message)?.message || run?.detail || ''
  return failure ? clip(failure) : 'La prueba no dijo por qué se rompió.'
}

export function reviewPlan(view: RuleTestsView | undefined): ReviewPlan {
  const rows = view?.rules ?? []
  const waiting = rows.filter((r) => r.test?.kind === 'prueba' && !r.test.approved && (r.test.run?.verdict === 'cumple' || r.test.run?.verdict === 'no_cumple'))
  return {
    decisions: waiting.filter((r) => !isWeak(r)).map(decision),
    weak: waiting.filter(isWeak),
    broken: rows.filter((r) => r.test?.kind === 'prueba' && !r.test.approved && r.test.run?.verdict === 'prueba_rota'),
    missing: rows.filter((r) => !r.test).length,
    ready: rows.filter((r) => r.test?.kind === 'prueba' && r.test.approved).length,
  }
}
