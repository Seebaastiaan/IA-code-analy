import type { AppChange, AppChangesView, RuleFix } from '@/features/editor/types'
import { getRepo } from './db'

/** Cambios guardados en la app que no están en GitHub (app.editor.cambios del backend), por repo. */
interface ChangeRecord extends AppChange {
  base: string
  content: string
}

const changes = new Map<string, Map<string, ChangeRecord>>()
const ruleFixes = new Map<string, Map<string, RuleFix>>()

const of = <T,>(map: Map<string, Map<string, T>>, repoId: string) => {
  if (!map.has(repoId)) map.set(repoId, new Map())
  return map.get(repoId)!
}

function counts(base: string, content: string) {
  const before = new Set(base.split('\n'))
  const after = new Set(content.split('\n'))
  return { added: [...after].filter((l) => !before.has(l)).length, removed: [...before].filter((l) => !after.has(l)).length }
}

/** Como cambios.record: la versión original es la del primer guardado; volver a ella borra el cambio. */
export function record(repoId: string, path: string, before: string, after: string, ruleIds: string[] = []) {
  const repoChanges = of(changes, repoId)
  const base = repoChanges.get(path)?.base ?? before
  if (after === base) {
    repoChanges.delete(path)
    return
  }
  repoChanges.set(path, { path, branch: getRepo(repoId).branch, status: 'pendiente', updated_at: new Date().toISOString(), base, content: after, ...counts(base, after) })
  for (const id of ruleIds) {
    const fixes = of(ruleFixes, repoId)
    fixes.set(id, { rule_id: id, files: [...new Set([...(fixes.get(id)?.files ?? []), path])], created_at: new Date().toISOString() })
  }
}

export function view(repoId: string): AppChangesView {
  return {
    changes: [...of(changes, repoId).values()].map(({ base: _base, content: _content, ...c }) => c),
    rule_fixes: [...of(ruleFixes, repoId).values()],
  }
}

/** Descarta el cambio: el archivo vuelve a su versión original. */
export function discard(repoId: string, path: string): AppChangesView {
  const change = of(changes, repoId).get(path)
  if (change) {
    getRepo(repoId).content[path] = change.base
    of(changes, repoId).delete(path)
    for (const [id, fix] of of(ruleFixes, repoId)) {
      const files = fix.files.filter((f) => f !== path)
      if (files.length) fix.files = files
      else of(ruleFixes, repoId).delete(id)
    }
  }
  return view(repoId)
}

export function patch(repoId: string): string {
  return [...of(changes, repoId).values()]
    .map((c) => `diff --git a/${c.path} b/${c.path}\n--- a/${c.path}\n+++ b/${c.path}\n`)
    .join('')
}
