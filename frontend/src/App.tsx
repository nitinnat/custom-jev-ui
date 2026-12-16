import { useEffect, useState, type FormEvent } from 'react'
import { ArrowRight, Blocks, Command, LoaderCircle, Plus, Send, Sparkles } from 'lucide-react'
import Renderer from './components/Renderer'
import type { Catalog, Experience, PlanNode } from './lib/types'

const apiBase = import.meta.env.VITE_API_BASE || ''

export default function App() {
  const [catalog, setCatalog] = useState<Catalog | null>(null)
  const [experience, setExperience] = useState<Experience | null>(null)
  const [draft, setDraft] = useState('')
  const [messages, setMessages] = useState<string[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [showInspector, setShowInspector] = useState(false)
  const [drafts, setDrafts] = useState<Record<string, Record<string, string>>>({})
  const [actionResults, setActionResults] = useState<Record<string, string>>({})
  const [root, setRoot] = useState<HTMLDivElement | null>(null)
  const examples = catalog?.operations.filter(operation => operation.method === 'GET').slice(0, 4).map(operation => operation.description) ?? []
  const design = experience?.plan.design
  const shell = experience?.plan.shell
  const navigation = shell?.navigation ?? 'top'
  const header = shell?.header ?? 'hero'
  const composer = shell?.composer ?? 'top'
  const hasPresentation = experience?.plan.components.some(node => node.operationId === '__presentation__') ?? false
  const hasHero = experience?.plan.components.some(node => node.operationId === '__presentation__' && node.type === 'hero') ?? false
  const serviceTitle = (catalog?.service ?? 'Workspace').replace(/^Sample /, '').replace(/ Service$/, '')
  const pageTitle = experience?.plan.components.length === 1 ? experience.plan.components[0].title : `${serviceTitle} overview`

  useEffect(() => {
    fetch(`${apiBase}/api/catalog`).then(response => response.json()).then(setCatalog).catch(() => setError('Could not load the connected service.'))
  }, [])

  async function submit(message: string) {
    if (!message.trim() || loading) return
    setMessages(current => [...current, message])
    setDraft('')
    setError('')
    setLoading(true)
    try {
      const response = await fetch(`${apiBase}/api/experience`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message, previousPlan: experience?.plan ?? null }),
      })
      const result = await response.json()
      if (!response.ok) throw new Error(result.detail || `Request failed (${response.status})`)
      setExperience(result)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not build this view.')
    } finally {
      setLoading(false)
    }
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault()
    void submit(draft)
  }

  function onDraftChange(id: string, field: string, value: string) {
    setDrafts(current => ({ ...current, [id]: { ...current[id], [field]: value } }))
  }

  async function onAction(node: PlanNode) {
    try {
      const response = await fetch(`${apiBase}/api/action`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ operationId: node.operationId, input: drafts[node.id] ?? {}, confirmed: true }),
      })
      const result = await response.json()
      setActionResults(current => ({ ...current, [node.id]: response.ok ? 'Action completed.' : result.detail || 'Action failed.' }))
    } catch {
      setActionResults(current => ({ ...current, [node.id]: 'Could not reach the connected service.' }))
    }
  }

  const reset = () => { setExperience(null); setMessages([]); setError('') }
  const command = <form onSubmit={onSubmit} className="command-box">
    <Sparkles size={20} aria-hidden="true" />
    <input aria-label="Ask Custom Jev UI" placeholder="Describe the experience you want..." value={draft} onChange={event => setDraft(event.target.value)} />
    <button type="submit" disabled={loading || !draft.trim()} aria-label="Send request">{loading ? <LoaderCircle className="spin" size={19} /> : <Send size={19} />}</button>
  </form>
  const brand = <div className="brand"><span className="brand-mark"><Blocks size={22} /></span><span>Custom Jev <span>UI</span></span></div>
  const nav = <nav className="navigation" aria-label="Workspace navigation">
    <button onClick={reset}><Plus size={18} /><span>New canvas</span></button>
    <button onClick={() => setShowInspector(value => !value)}><Command size={18} /><span>Decision inspector</span></button>
  </nav>

  return <div ref={setRoot} className="adaptive-app" data-presentation={hasPresentation || undefined} data-palette={design?.palette ?? 'violet'} data-appearance={design?.appearance ?? 'light'} data-density={design?.density ?? 'comfortable'} data-surface={design?.surface ?? 'cards'} data-typography={design?.typography ?? 'geometric'} data-corners={design?.corners ?? 'moderate'} data-navigation={navigation} data-header={header} data-composer={composer}>
    {(navigation === 'sidebar' || navigation === 'rail') && <aside className="side-navigation">{brand}<div className="service-name">{catalog?.service ?? 'Connected service'}</div>{nav}</aside>}
    <div className="page-column">
      <div className="global-bar">{navigation !== 'sidebar' && navigation !== 'rail' && brand}<div className="global-status"><span className="status-dot" />{catalog ? `${catalog.operations.length} API operations connected` : 'Connecting service'}</div>{(navigation === 'top' || navigation === 'minimal') && nav}</div>
      <main className="main-content">
        {header !== 'none' && !hasHero && <header className="page-head"><div><div className="eyebrow"><Sparkles size={14} /> LIVE ADAPTIVE CANVAS</div><h1>{experience ? pageTitle : 'What would you like to explore?'}</h1><p>{experience ? messages.at(-1) : 'Ask for a view, dashboard, action, or a completely different visual direction.'}</p></div><button className="new-view" onClick={reset}><Plus size={16} /> New view</button></header>}
        {composer === 'top' && !hasPresentation && <div className="command-region">{command}</div>}
        {error && <div className="error-banner" role="alert">{error}</div>}
        {!experience && <section className="welcome"><div className="welcome-icon"><Blocks size={30} /></div><h2>Make this workspace yours.</h2><p>The layout, navigation, visual style, components, and API bindings can change with your request.</p><div className="suggestions">{examples.map(example => <button key={example} onClick={() => void submit(example)}>{example}<ArrowRight size={16} /></button>)}</div></section>}
        {experience && <section className={hasPresentation ? 'experience presentation-experience' : 'experience'}>{!hasPresentation && <div className="canvas-heading"><div className="eyebrow">COMPOSED VIEW · {experience.plan.components.length} BLOCKS</div><button onClick={() => setShowInspector(value => !value)}>Inspect decisions <ArrowRight size={14} /></button></div>}{experience.plan.components.length ? <Renderer portal={root} composition={experience.plan.shell?.composition} inspection={experience.plan.shell?.inspection} components={experience.plan.components} data={experience.data} catalog={catalog} drafts={drafts} actionResults={actionResults} onDraftChange={onDraftChange} onAction={node => void onAction(node)} /> : <div className="empty-view"><h2>That view is not available.</h2><p>Try a capability exposed by the connected service.</p></div>}</section>}
        {showInspector && <div className="inspector"><h3>Decision inspector</h3><pre>{JSON.stringify({ diagnostics: experience?.diagnostics, plan: experience?.plan }, null, 2)}</pre></div>}
      </main>
      {!hasPresentation && composer === 'dock' && <div className="composer-dock">{command}</div>}
      {hasPresentation && <div className="presentation-composer">{command}</div>}
    </div>
    {!hasPresentation && composer === 'side' && <aside className="composer-side"><div className="eyebrow">MAKE A CHANGE</div><h2>Keep shaping it.</h2><p>Ask for another view, a different layout, or a new visual style.</p>{command}<div className="conversation">{messages.slice().reverse().map((message, index) => <div key={`${index}-${message}`}>{message}</div>)}</div></aside>}
  </div>
}
