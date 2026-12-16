export type PlanNode = {
  id: string
  type: string
  title: string
  operationId: string
  parameters: Record<string, string | number>
  fields: { x: string | null; y: string | null }
  layout: { order: number; width: 'third' | 'half' | 'full'; height: string }
  treatment?: 'standard' | 'explore' | 'spotlight' | 'compact'
  sort?: { field: string; direction: 'asc' | 'desc' } | null
}

export type Plan = {
  version: number
  revision: number
  design?: { palette: string; appearance: string; density: string; surface: string; typography?: string; corners?: string }
  shell?: { navigation: string; header: string; composer: string; composition?: string; inspection?: string }
  components: PlanNode[]
}
export type Experience = {
  plan: Plan
  data: Record<string, unknown>
  diagnostics: { mode: string; model: string | null; candidateCount: number; selectedCount: number }
}

export type Catalog = {
  service: string
  operations: { id: string; method: string; description: string; fields: { name: string; kind: string; currency: string | null }[]; requestFields: { name: string; kind: string }[] }[]
  components: string[]
}
