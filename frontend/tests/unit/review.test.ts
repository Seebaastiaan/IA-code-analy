import { describe, expect, it } from 'vitest'
import type { GeneratedTest, RuleTestRow, RuleTestsView, StrengthStatus } from '@/features/rules/types'
import { brokenReason, reviewPlan } from '@/features/rules/utils/review'

const test = (verdict: 'cumple' | 'no_cumple' | 'prueba_rota', strength: StrengthStatus | null, extra: Partial<GeneratedTest> = {}): GeneratedTest => ({
  kind: 'prueba', tipo: 'datos', file: 'f.py', code: '', origin: 'ia', assumptions: [], endpoints: [], reason: null, model: null, errors: [], warnings: [],
  tests: [], outdated: false, run_status: 'hecho', approved: false, approved_by: null, approved_at: null, blocked: null, updated_at: '',
  strength_status: 'hecho', strength_blocked: null, has_matrix: false,
  run: { verdict, detail: '', tests: verdict === 'no_cumple' ? [{ name: 't', outcome: 'failed', message: 'assert 200 == 409' }] : [] },
  strength: strength ? { status: strength, detail: '', killed: strength === 'fuerte' ? 3 : 1, total: 3, survivors: [], source: '' } : null,
  ...extra,
})

const row = (id: string, t: GeneratedTest | null, cross: 'coincide' | 'discrepa' | 'sin_revisar'): RuleTestRow => ({
  id, title: id, description: '', severity: 'media', criterion: null, repo_tests: 0, state: 'pendiente' as RuleTestRow['state'], test: t,
  permissions: false, evidence: null, crosscheck: { status: cross, note: '' },
})

const view = (rules: RuleTestRow[]) => ({ rules }) as RuleTestsView

describe('reviewPlan', () => {
  it('un «no se cumple» de una regla que el repo ya prueba avisa que compare con sus pruebas (f1-pitwall)', () => {
    const { decisions } = reviewPlan(view([{ ...row('RN-001', test('no_cumple', null), 'coincide'), repo_tests: 3 }]))
    expect(decisions).toHaveLength(1)
    expect(decisions[0].notes).toEqual(['El repositorio trae 3 pruebas propias de esta regla: compara con su resultado en el análisis.'])
  })

  it('separa lo que decide una persona de lo que el programa arregla solo', () => {
    const plan = reviewPlan(
      view([
        row('RN-001', test('cumple', 'parcial'), 'coincide'),
        row('RN-002', test('no_cumple', null), 'discrepa'),
        row('RN-003', test('cumple', 'fuerte', { approved: true }), 'coincide'),
        row('RN-004', test('prueba_rota', null), 'sin_revisar'),
        row('RN-005', null, 'sin_revisar'),
        row('RN-006', test('cumple', 'fuerte'), 'sin_revisar'),
      ]),
    )
    // Floja: no se le pregunta a nadie, «Arreglarlas» la reescribe
    expect(plan.weak.map((r) => r.id)).toEqual(['RN-001'])
    expect(plan.decisions.map((d) => d.row.id)).toEqual(['RN-002', 'RN-006'])
    const [falla, sinLeer] = plan.decisions
    // Falla y la lectura del código dice lo contrario: se muestra el fallo y una pregunta del negocio
    expect(falla.passes).toBe(false)
    expect(falla.finding).toBe('La prueba encontró esto: assert 200 == 409')
    expect(falla.question).toBe('¿Eso es lo que pide el documento?')
    expect([falla.yes, falla.no]).toEqual(['Sí, es un error del código', 'No, la prueba se equivocó'])
    expect(falla.notes).toEqual(['La IA leyó el código y cree que la regla sí está implementada.'])
    // Pasa, pero sin segunda opinión
    expect(sinLeer.passes).toBe(true)
    expect(sinLeer.finding).toBe('La prueba dice que se cumple, pero no se pudo confirmar con una segunda revisión.')
    expect(sinLeer.question).toBe('¿El resultado te parece correcto?')
    expect([plan.broken.length, plan.missing, plan.ready]).toEqual([1, 1, 1])
    expect(plan.broken.map((r) => r.id)).toEqual(['RN-004'])
  })

  it('sin pruebas no hay nada que revisar', () => {
    expect(reviewPlan(undefined)).toEqual({ decisions: [], weak: [], broken: [], missing: 0, ready: 0 })
  })

  it('una prueba rota dice por qué se rompió: el error del caso o el resumen de la corrida', () => {
    const conError = test('prueba_rota', null, { run: { verdict: 'prueba_rota', detail: 'resumen', tests: [{ name: 't', outcome: 'error', message: 'KeyError: id' }] } })
    expect(brokenReason(row('RN-001', conError, 'sin_revisar'))).toBe('KeyError: id')
    const soloResumen = test('prueba_rota', null, { run: { verdict: 'prueba_rota', detail: 'El escenario no se pudo crear', tests: [] } })
    expect(brokenReason(row('RN-002', soloResumen, 'sin_revisar'))).toBe('El escenario no se pudo crear')
    expect(brokenReason(row('RN-003', test('prueba_rota', null), 'sin_revisar'))).toBe('La prueba no dijo por qué se rompió.')
  })
})
