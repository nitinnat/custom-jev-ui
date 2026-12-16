import { Activity, Database, Table2 } from 'lucide-react'
import DataExplorer from './DataExplorer'
import PresentationBlock from './PresentationBlock'
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs'
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from './ui/accordion'
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { formatter } from '../lib/format'
import type { Catalog, PlanNode } from '../lib/types'

const palette = ['#635bff', '#27b4a8', '#f2a75b', '#eb7189', '#7f93c7']
const chartMargin = { top: 12, right: 32, bottom: 8, left: 0 }

type RendererProps = {
  composition?: string
  inspection?: string
  portal: HTMLElement | null
  components: PlanNode[]
  data: Record<string, unknown>
  catalog: Catalog | null
  drafts: Record<string, Record<string, string>>
  actionResults: Record<string, string>
  onDraftChange: (id: string, field: string, value: string) => void
  onAction: (node: PlanNode) => void
}

type ContentProps = Pick<RendererProps, 'catalog' | 'drafts' | 'actionResults' | 'onDraftChange' | 'onAction' | 'inspection' | 'portal'> & { node: PlanNode; data: unknown }

function componentLabel(type: string) {
  if (type === 'metrics' || type === 'detail') return 'Overview'
  if (type.includes('chart')) return 'Insight'
  if (type === 'form') return 'Action'
  return 'Explore'
}

function Content({ node, data, catalog, drafts, actionResults, onDraftChange, onAction, inspection, portal }: ContentProps) {
  if (node.type === 'form') {
    const fields = catalog?.operations.find(operation => operation.id === node.operationId)?.requestFields ?? []
    return <form className="action-form" onSubmit={event => { event.preventDefault(); onAction(node) }}>
      {fields.map(field => <label key={field.name}>{field.name.replaceAll('_', ' ')}<input
        type={field.kind === 'number' ? 'number' : 'text'}
        value={drafts[node.id]?.[field.name] ?? ''}
        onChange={event => onDraftChange(node.id, field.name, event.target.value)}
        required
      /></label>)}
      <button type="submit">Run action</button>
      {actionResults[node.id] && <p role="status">{actionResults[node.id]}</p>}
    </form>
  }
  const format = formatter(catalog, node.operationId)
  if (data && typeof data === 'object' && 'error' in data) {
    return <div className="state">{format(data.error)}</div>
  }
  if (data === undefined) return <div className="state">Waiting for data</div>
  if (node.type === 'metrics' && data && !Array.isArray(data) && typeof data === 'object') {
    return <div className="metrics">{Object.entries(data).map(([key, metric]) => (
      <div className="metric" key={key}><span>{key.replaceAll('_', ' ')}</span><strong>{format(metric, key)}</strong></div>
    ))}</div>
  }
  if (node.type === 'detail' && data && !Array.isArray(data) && typeof data === 'object') {
    return <div className="details">{Object.entries(data).map(([key, item]) => (
      <div key={key}><span>{key.replaceAll('_', ' ')}</span><strong>{format(item, key)}</strong></div>
    ))}</div>
  }
  if (!Array.isArray(data) || data.length === 0) return <div className="state">No matching data for this view.</div>
  const rows = data as Record<string, unknown>[]
  if (node.type === 'table' || node.type === 'list' || node.type === 'cards' || node.type === 'timeline') return <DataExplorer key={JSON.stringify(node.sort)} rows={rows} variant={node.type} sort={node.sort} inspection={inspection} portal={portal} format={format} />
  const x = node.fields.x
  const y = node.fields.y
  if (!x || !y) return <div className="state">This chart has no compatible fields.</div>
  const chartRows = rows.map(row => ({ ...row, [y]: Number(row[y]) || 0 }))
  if (node.type === 'donut-chart' || node.type === 'radial-chart') {
    return <div className="chart" role="img" aria-label={`${node.title} donut chart`}><ResponsiveContainer width="100%" height="100%"><PieChart>
      <Pie data={chartRows} dataKey={y} nameKey={x} innerRadius={66} outerRadius={108} paddingAngle={3} isAnimationActive={false}>
        {chartRows.map((_, index) => <Cell key={index} fill={palette[index % palette.length]} />)}
      </Pie><Tooltip formatter={item => format(item, y)} /><Legend iconType="circle" iconSize={8} /></PieChart></ResponsiveContainer></div>
  }
  if (node.type === 'bar-chart') {
    return <div className="chart" role="img" aria-label={`${node.title} bar chart`}><ResponsiveContainer width="100%" height="100%"><BarChart data={chartRows} margin={chartMargin}>
      <CartesianGrid stroke="var(--border)" vertical={false} /><XAxis dataKey={x} tickLine={false} axisLine={false} minTickGap={36} tick={{ fontSize: 11, fill: 'var(--muted)' }} /><YAxis tickLine={false} axisLine={false} tick={{ fontSize: 11, fill: 'var(--muted)' }} /><Tooltip formatter={item => format(item, y)} /><Bar dataKey={y} fill="var(--accent)" radius={[5, 5, 0, 0]} isAnimationActive={false} /></BarChart></ResponsiveContainer></div>
  }
  if (node.type === 'area-chart') {
    return <div className="chart" role="img" aria-label={`${node.title} area chart`}><ResponsiveContainer width="100%" height="100%"><AreaChart data={chartRows} margin={chartMargin}>
      <CartesianGrid stroke="var(--border)" vertical={false} /><XAxis dataKey={x} tickLine={false} axisLine={false} minTickGap={36} tick={{ fontSize: 11, fill: 'var(--muted)' }} /><YAxis tickLine={false} axisLine={false} tick={{ fontSize: 11, fill: 'var(--muted)' }} /><Tooltip formatter={item => format(item, y)} /><Area dataKey={y} stroke="var(--accent)" fill="var(--accent-soft)" strokeWidth={3} isAnimationActive={false} /></AreaChart></ResponsiveContainer></div>
  }
  return <div className="chart" role="img" aria-label={`${node.title} line chart`}><ResponsiveContainer width="100%" height="100%"><LineChart data={chartRows} margin={chartMargin}>
    <CartesianGrid stroke="var(--border)" vertical={false} /><XAxis dataKey={x} tickLine={false} axisLine={false} minTickGap={36} tick={{ fontSize: 11, fill: 'var(--muted)' }} /><YAxis tickLine={false} axisLine={false} tick={{ fontSize: 11, fill: 'var(--muted)' }} /><Tooltip formatter={item => format(item, y)} /><Line dataKey={y} stroke="var(--accent)" strokeWidth={3} dot={false} isAnimationActive={false} /></LineChart></ResponsiveContainer></div>
}

export default function Renderer({ composition = 'grid', inspection, portal, components, data, catalog, drafts, actionResults, onDraftChange, onAction }: RendererProps) {
  const order: Record<string, number> = { 'mega-nav': 0, announcement: 1, hero: 2, 'logo-cloud': 3, 'stat-strip': 4, 'feature-grid': 5, 'media-panel': 6, steps: 7, 'pricing-table': 8, 'comparison-table': 9, testimonial: 10, carousel: 11, 'article-grid': 12, faq: 13, 'cta-banner': 14, footer: 15 }
  const arranged = [...components].sort((a, b) => {
    const aPresentation = a.operationId === '__presentation__'
    const bPresentation = b.operationId === '__presentation__'
    if (aPresentation && bPresentation) return (order[a.type] ?? 8) - (order[b.type] ?? 8)
    return a.layout.order - b.layout.order
  })
  const block = (node: PlanNode) => node.operationId === '__presentation__' ? <section className={`presentation-section presentation-${node.type}`} key={node.id}>
    <PresentationBlock type={node.type} catalog={catalog} />
  </section> : <section className={`block span-${node.layout.width} height-${node.layout.height} treatment-${node.treatment ?? 'standard'}`} key={node.id}>
    <header className="block-header"><div className="block-icon">{node.type.includes('chart') ? <Activity size={18} /> : node.type === 'table' ? <Table2 size={18} /> : <Database size={18} />}</div>
      <div><span className="block-kicker">{componentLabel(node.type)}</span><h3>{node.title}</h3></div></header>
    <Content node={node} data={data[node.id]} catalog={catalog} drafts={drafts} actionResults={actionResults} onDraftChange={onDraftChange} onAction={onAction} inspection={inspection} portal={portal} />
  </section>
  const hasPresentation = arranged.some(node => node.operationId === '__presentation__')
  if (!hasPresentation && composition === 'tabs' && arranged.length > 1) return <Tabs defaultValue={arranged[0].id} className="composed-tabs"><TabsList>{arranged.map(node => <TabsTrigger key={node.id} value={node.id}>{node.type.replaceAll('-', ' ')}</TabsTrigger>)}</TabsList>{arranged.map(node => <TabsContent key={node.id} value={node.id}>{block(node)}</TabsContent>)}</Tabs>
  if (!hasPresentation && composition === 'accordion' && arranged.length > 1) return <Accordion type="multiple" defaultValue={[arranged[0].id]} className="composed-accordion">{arranged.map(node => <AccordionItem key={node.id} value={node.id}><AccordionTrigger>{node.title}</AccordionTrigger><AccordionContent>{block(node)}</AccordionContent></AccordionItem>)}</Accordion>
  return <div className={hasPresentation ? 'presentation-flow' : 'canvas-grid'}>{arranged.map(block)}</div>
}
