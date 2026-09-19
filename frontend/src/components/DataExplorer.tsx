import { useMemo, useState } from 'react'
import { ArrowDown, ArrowUp, Search } from 'lucide-react'
import { Button } from './ui/button'
import { Input } from './ui/input'
import { Dialog, DialogContent, DialogHeader, DialogTitle } from './ui/dialog'
import { Sheet, SheetContent, SheetHeader, SheetTitle } from './ui/sheet'

function display(value: unknown) {
  if (value == null) return '—'
  return typeof value === 'number' ? new Intl.NumberFormat('en-US', { maximumFractionDigits: 2 }).format(value) : String(value)
}

export default function DataExplorer({ rows, variant, inspection = 'dialog' }: { rows: Record<string, unknown>[]; variant: 'table' | 'list' | 'cards' | 'timeline'; inspection?: string }) {
  const [query, setQuery] = useState('')
  const [sortField, setSortField] = useState('')
  const [descending, setDescending] = useState(false)
  const [page, setPage] = useState(0)
  const [selected, setSelected] = useState<Record<string, unknown> | null>(null)
  const columns = Object.keys(rows[0] ?? {})
  const pageSize = variant === 'table' ? 8 : 6
  const filtered = useMemo(() => rows.filter(row => Object.values(row).some(value => display(value).toLowerCase().includes(query.toLowerCase()))).sort((a, b) => {
    if (!sortField) return 0
    const left = a[sortField]
    const right = b[sortField]
    const result = typeof left === 'number' && typeof right === 'number' ? left - right : String(left ?? '').localeCompare(String(right ?? ''))
    return descending ? -result : result
  }), [rows, query, sortField, descending])
  const shown = filtered.slice(page * pageSize, page * pageSize + pageSize)

  return <div className="data-explorer">
    <div className="explorer-toolbar"><Search size={16} /><Input aria-label="Search rows" placeholder="Search this view" value={query} onChange={event => { setQuery(event.target.value); setPage(0) }} /><span>{filtered.length} results</span></div>
    {variant === 'table' ? <div className="table-scroll"><table><thead><tr>{columns.map(column => <th key={column}><button onClick={() => { setDescending(sortField === column ? !descending : false); setSortField(column) }}>{column.replaceAll('_', ' ')} {sortField === column && (descending ? <ArrowDown size={13} /> : <ArrowUp size={13} />)}</button></th>)}</tr></thead><tbody>{shown.map((row, index) => <tr key={String(row.id ?? index)} onClick={() => setSelected(row)}>{columns.map(column => <td key={column}>{display(row[column])}</td>)}</tr>)}</tbody></table></div> : <div className={variant === 'cards' ? 'explorer-cards' : variant === 'timeline' ? 'explorer-timeline' : 'explorer-list'}>{shown.map((row, index) => { const headline = row.merchant !== undefined ? 'merchant' : row.name !== undefined ? 'name' : row.category !== undefined ? 'category' : row.date !== undefined ? 'date' : columns[0]; return <button key={String(row.id ?? index)} onClick={() => setSelected(row)}><strong>{display(row[headline])}</strong><span>{Object.entries(row).filter(([key]) => key !== 'id' && key !== headline).slice(0, 3).map(([, value]) => display(value)).join(' · ')}</span></button> })}</div>}
    <div className="explorer-pages"><Button variant="outline" size="sm" disabled={page === 0} onClick={() => setPage(page - 1)}>Previous</Button><span>Page {page + 1} of {Math.max(1, Math.ceil(filtered.length / pageSize))}</span><Button variant="outline" size="sm" disabled={(page + 1) * pageSize >= filtered.length} onClick={() => setPage(page + 1)}>Next</Button></div>
    {inspection === 'sheet' ? <Sheet open={selected !== null} onOpenChange={open => { if (!open) setSelected(null) }}><SheetContent className="record-panel"><SheetHeader><SheetTitle>Record details</SheetTitle></SheetHeader><div className="details">{selected && Object.entries(selected).map(([key, value]) => <div key={key}><span>{key.replaceAll('_', ' ')}</span><strong>{display(value)}</strong></div>)}</div></SheetContent></Sheet> : <Dialog open={selected !== null} onOpenChange={open => { if (!open) setSelected(null) }}><DialogContent className="record-panel"><DialogHeader><DialogTitle>Record details</DialogTitle></DialogHeader><div className="details">{selected && Object.entries(selected).map(([key, value]) => <div key={key}><span>{key.replaceAll('_', ' ')}</span><strong>{display(value)}</strong></div>)}</div></DialogContent></Dialog>}
  </div>
}
