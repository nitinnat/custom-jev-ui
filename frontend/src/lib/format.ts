import type { Catalog } from './types'

export type Format = (value: unknown, field?: string) => string

export function formatter(catalog: Catalog | null, operationId: string): Format {
  const fields = catalog?.operations.find(operation => operation.id === operationId)?.fields ?? []
  return (value, field) => {
    if (value == null) return '—'
    if (typeof value !== 'number') return String(value)
    const currency = fields.find(item => item.name === field)?.currency
    return new Intl.NumberFormat('en-US', currency ? { style: 'currency', currency } : { maximumFractionDigits: 2 }).format(value)
  }
}
