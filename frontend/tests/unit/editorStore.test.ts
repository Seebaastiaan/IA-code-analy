import { beforeEach, describe, expect, it } from 'vitest'
import { fileKey, useEditorStore } from '@/features/editor/store/editor.store'

const key = fileKey('r1', 'api.py')

describe('editor.store', () => {
  beforeEach(() => useEditorStore.setState({ drafts: {}, pending: {}, rules: {} }))

  it('recuerda qué reglas corrigió la IA en el borrador, sin repetirlas', () => {
    const { applyFix } = useEditorStore.getState()
    applyFix(key, 'v1', [], ['RN-001'])
    applyFix(key, 'v2', [7], ['RN-001', 'RN-002'])
    const s = useEditorStore.getState()
    expect(s.drafts[key]).toBe('v2')
    expect(s.pending[key]).toEqual([7])
    expect(s.rules[key]).toEqual(['RN-001', 'RN-002'])
  })

  it('una corrección de hallazgos no marca reglas y descartar el borrador las olvida', () => {
    const { applyFix, discard } = useEditorStore.getState()
    applyFix(key, 'v1', [3])
    expect(useEditorStore.getState().rules[key]).toBeUndefined()
    applyFix(key, 'v2', [], ['RN-004'])
    discard(key)
    const s = useEditorStore.getState()
    expect([s.drafts[key], s.pending[key], s.rules[key]]).toEqual([undefined, undefined, undefined])
  })
})
