export interface FileResponse {
  path: string
  language: string
  content: string
}

export interface SaveFileRequest {
  repo_id: string
  path: string
  content: string
  /** Reglas que «Corregir con IA» arregló en este archivo: quedan corregidas hasta el siguiente análisis */
  rule_ids?: string[]
}

/**
 * Archivo guardado en la app que todavía no está en GitHub. Un análisis nuevo vuelve a clonar y lo aplica de nuevo:
 * pendiente = se aplica en el siguiente análisis; aplicado = el último análisis ya lo usó; conflicto = el archivo cambió
 * en GitHub y no se pisó; otra_rama = se guardó en otra rama.
 */
export type AppChangeStatus = 'pendiente' | 'aplicado' | 'conflicto' | 'otra_rama'

export interface AppChange {
  path: string
  branch: string
  status: AppChangeStatus
  updated_at: string
  added: number
  removed: number
}

export interface RuleFix {
  rule_id: string
  files: string[]
  created_at: string
}

export interface AppChangesView {
  changes: AppChange[]
  /** Reglas corregidas con IA después del último análisis: se comprueban en el siguiente */
  rule_fixes: RuleFix[]
}

/** El backend guarda (con respaldo), re-analiza el archivo y devuelve el efecto en el score. */
export interface SaveFileResponse {
  resolved_ids: number[]
  score_before: number
  score_after: number
}
