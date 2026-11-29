import { describe, expect, it } from 'vitest'
import type { RulePreview } from '@/features/rules/types'
import { CONFIRM_DOUBT, currentStep, nextAction, pendingQuestions } from '@/features/rules/utils/steps'

const rule = (over: Partial<RulePreview> = {}): RulePreview => ({ id: 'RN-001', title: 'Regla', severity: 'alta', status: 'borrador', doubts: [], ...over }) as RulePreview

describe('nextAction', () => {
  it('con contradicciones pendientes, lo siguiente es decidir cuál regla vale', () => {
    expect(nextAction([], 2)).toMatchObject({ step: 0, label: 'Decidir' })
    expect(nextAction([], 1).text).toContain('un punto')
  })

  it('sin contradicciones sigue el orden de siempre', () => {
    expect(nextAction([]).label).toBe('Importar')
    expect(nextAction([rule({ doubts: ['¿incluye el valor exacto?'] })]).label).toBe('Contestar')
    expect(currentStep([rule()])).toBe(2)
  })
})

describe('reglas propuestas sin documento', () => {
  const proposed = (doubts: string[]) => rule({ origin: 'propuesta', unconfirmed: doubts.includes(CONFIRM_DOUBT), doubts })

  it('primero pide decir cuáles aplican, en el paso de preguntas', () => {
    const rules = [proposed([CONFIRM_DOUBT]), proposed([CONFIRM_DOUBT, '¿2 horas? (Sí = a; No = b)'])]
    expect(nextAction(rules)).toMatchObject({ step: 1, label: 'Revisar' })
    expect(nextAction(rules).text).toContain('Te propuse 2 reglas')
    expect(currentStep(rules)).toBe(1)
  })

  it('las preguntas de los números salen después de confirmar la regla, nunca la de confirmación', () => {
    expect(pendingQuestions([proposed([CONFIRM_DOUBT, '¿2 horas?'])])).toEqual([])
    const confirmed = proposed(['¿2 horas?'])
    expect(pendingQuestions([confirmed]).map((q) => q.doubt)).toEqual(['¿2 horas?'])
  })
})
