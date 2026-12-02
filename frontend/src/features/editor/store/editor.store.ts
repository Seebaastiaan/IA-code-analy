import { create } from 'zustand'

export const fileKey = (repoId: string, path: string) => `${repoId}:${path}`

interface EditorState {
  /** Borradores sin guardar por archivo (clave repo:ruta) */
  drafts: Record<string, string>
  /** Hallazgos con fix aplicado en el borrador, aún sin guardar */
  pending: Record<string, number[]>
  /** Reglas que «Corregir con IA» arregló en el borrador: se mandan al guardar */
  rules: Record<string, string[]>
  setDraft: (key: string, content: string) => void
  applyFix: (key: string, content: string, findingIds: number[], ruleIds?: string[]) => void
  discard: (key: string) => void
}

export const useEditorStore = create<EditorState>((set) => ({
  drafts: {},
  pending: {},
  rules: {},
  setDraft: (key, content) => set((s) => ({ drafts: { ...s.drafts, [key]: content } })),
  applyFix: (key, content, ids, ruleIds = []) =>
    set((s) => ({
      drafts: { ...s.drafts, [key]: content },
      pending: { ...s.pending, [key]: [...new Set([...(s.pending[key] ?? []), ...ids])] },
      rules: ruleIds.length ? { ...s.rules, [key]: [...new Set([...(s.rules[key] ?? []), ...ruleIds])] } : s.rules,
    })),
  discard: (key) =>
    set((s) => {
      const drafts = { ...s.drafts }
      const pending = { ...s.pending }
      const rules = { ...s.rules }
      delete drafts[key]
      delete pending[key]
      delete rules[key]
      return { drafts, pending, rules }
    }),
}))
