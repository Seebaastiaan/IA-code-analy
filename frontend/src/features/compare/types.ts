import type { Finding } from '@/features/findings/types'
import type { RuleStatus } from '@/features/rules/types'
import type { Scores, Severity } from '@/shared/types/common'

export interface AnalysisOption {
  /** id de reporte ("r1-127") o "branch:<nombre>" para el último de una rama */
  id: string
  label: string
}

export interface DiffRequest {
  base: string
  target: string
}

/** mejoro = ahora se cumple · empeoro = dejó de cumplirse · nueva / quitada · otro = cualquier otro cambio de estado */
export type RuleChangeKind = 'mejoro' | 'empeoro' | 'nueva' | 'quitada' | 'otro'

export interface RuleChange {
  id: string
  title: string
  severity: Severity
  /** null = la regla no estaba en ese análisis */
  before: RuleStatus | null
  after: RuleStatus | null
  kind: RuleChangeKind
}

export interface RulesDiff {
  /** false = ese análisis no revisó reglas (anterior a ellas o sin reglas aprobadas) */
  a_checked: boolean
  b_checked: boolean
  a_cumplen: number
  b_cumplen: number
  a_total: number
  b_total: number
  /** Solo las que cambiaron, primero las que empeoraron */
  changes: RuleChange[]
}

export interface DiffResponse {
  a: Scores
  b: Scores
  new: Finding[]
  resolved: Finding[]
  /** null/ausente = ninguno de los dos análisis revisó reglas de negocio */
  rules?: RulesDiff | null
  /** Archivos guardados en la app (aún no en GitHub) que midió cada análisis */
  a_app_changes?: string[]
  b_app_changes?: string[]
}
