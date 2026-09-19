import { useState } from 'react'
import { ArrowRight, Check, ChevronLeft, ChevronRight, Play, Quote, Sparkles } from 'lucide-react'
import { Button } from './ui/button'
import type { Catalog } from '../lib/types'

const copy: Record<string, { kicker: string; title: string; body: string }> = {
  hero: { kicker: 'A clearer way forward', title: 'Build the experience your users need.', body: 'Compose a polished product surface from a service definition, with every section selected for the task at hand.' },
  announcement: { kicker: 'New', title: 'A better way to work with your data.', body: 'Explore the latest capabilities and bring them into your workflow.' },
  'feature-grid': { kicker: 'Capabilities', title: 'Everything important, in the right order.', body: 'Highlight the capabilities that matter with a responsive set of focused feature cards.' },
  'logo-cloud': { kicker: 'Trusted by teams', title: 'Built for the way modern teams work.', body: '' },
  'stat-strip': { kicker: 'At a glance', title: 'The numbers that matter.', body: '' },
  testimonial: { kicker: 'Customer story', title: '“This changed how our team works.”', body: 'A great interface makes complex work feel obvious and approachable.' },
  'pricing-table': { kicker: 'Plans', title: 'Choose the right starting point.', body: 'Compare what is included and move forward with confidence.' },
  'comparison-table': { kicker: 'Compare', title: 'See the differences clearly.', body: 'Put the important choices side by side.' },
  'media-panel': { kicker: 'See it in action', title: 'A closer look at what is possible.', body: 'Use video, imagery, or an interactive preview to make the idea tangible.' },
  'article-grid': { kicker: 'Latest thinking', title: 'Ideas for what comes next.', body: 'Keep useful stories, guides, and updates close at hand.' },
  carousel: { kicker: 'Explore', title: 'One idea at a time.', body: 'Move through the most relevant highlights.' },
  steps: { kicker: 'How it works', title: 'A simple path from question to outcome.', body: '' },
  faq: { kicker: 'Questions', title: 'Answers when you need them.', body: '' },
  'cta-banner': { kicker: 'Ready when you are', title: 'Make your next move.', body: 'Start with a question and shape the experience from there.' },
  footer: { kicker: 'Keep exploring', title: 'Everything in one place.', body: 'Helpful links and next steps for the journey ahead.' },
  'mega-nav': { kicker: 'Navigation', title: 'Find the right path quickly.', body: 'Organize products, solutions, resources, and actions into a clear information architecture.' },
}

export default function PresentationBlock({ type, catalog }: { type: string; catalog: Catalog | null }) {
  const [slide, setSlide] = useState(0)
  const section = copy[type] ?? copy.hero
  const service = catalog?.service ?? 'Your service'
  const capabilities = catalog?.operations.slice(0, 4) ?? []
  if (type === 'mega-nav') return <div className="presentation-body generated-nav"><strong>{service.replace(' Service', '')}</strong><nav>{['Product', 'Solutions', 'Resources', 'Company'].map(item => <button key={item}>{item}</button>)}</nav><Button size="sm">Get started</Button></div>
  if (type === 'hero') return <div className="presentation-body generated-hero"><span>BUILT AROUND YOUR GOALS</span><h2>{service.replace('Sample ', '')}, shaped around you.</h2><p>Explore what matters, understand the details, and take action from one adaptive experience.</p><div><Button>Start exploring <ArrowRight size={15} /></Button><Button variant="outline">See capabilities</Button></div><div className="hero-art" aria-hidden="true"><i /><i /><i /></div></div>
  if (type === 'announcement') return <div className="presentation-body announcement"><span>New</span><strong>A more adaptive way to work is here.</strong><Button variant="link">Learn more <ArrowRight size={14} /></Button></div>
  if (type === 'logo-cloud') return <div className="presentation-body logo-cloud">{capabilities.map(operation => <strong key={operation.id}>{operation.id.replace(/([A-Z])/g, ' $1').trim()}</strong>)}</div>
  if (type === 'stat-strip') return <div className="presentation-body stat-strip">{[[String(catalog?.operations.length ?? 0), 'available capabilities'], [String(catalog?.operations.filter(operation => operation.method === 'GET').length ?? 0), 'live data views'], ['1', 'connected service']].map(([value, label]) => <div key={label}><strong>{value}</strong><span>{label}</span></div>)}</div>
  if (type === 'pricing-table' || type === 'comparison-table') return <div className="presentation-body price-grid">{['Starter', 'Growth', 'Scale'].map((name, index) => <div className={index === 1 ? 'price-card featured' : 'price-card'} key={name}><strong>{name}</strong><span>{index === 0 ? 'For getting started' : index === 1 ? 'For growing teams' : 'For complex needs'}</span><b>{index === 0 ? '$0' : index === 1 ? '$49' : 'Custom'}</b>{['Core workspace', 'Unlimited views', 'Priority support'].slice(0, index + 2).map(item => <small key={item}><Check size={13} />{item}</small>)}<Button variant={index === 1 ? 'default' : 'outline'}>Choose {name}</Button></div>)}</div>
  if (type === 'feature-grid' || type === 'article-grid') return <div className="presentation-body"><div className="section-heading"><span>{type === 'article-grid' ? 'Insights' : 'Capabilities'}</span><h3>{type === 'article-grid' ? 'Useful context for what comes next.' : `Everything ${service.replace('Sample ', '')} can do.`}</h3></div><div className="feature-grid">{(capabilities.length ? capabilities.slice(0, 3) : [{ id: 'one', description: 'Understand the signal' }, { id: 'two', description: 'Make the right move' }, { id: 'three', description: 'Keep everyone aligned' }]).map((item, index) => <article key={item.id}><span>0{index + 1}</span><h4>{item.description.replace(/\.$/, '')}</h4><p>Bring this capability into a focused, interactive view with the context needed to act.</p><Button variant="link">Explore <ArrowRight size={14} /></Button></article>)}</div></div>
  if (type === 'steps') return <div className="presentation-body"><div className="section-heading"><span>How it works</span><h3>From question to clarity.</h3></div><div className="steps">{['Ask for what you need', 'Explore the composed view', 'Keep refining in conversation'].map((item, index) => <div key={item}><span>{index + 1}</span><div><strong>{item}</strong><p>Each step keeps the experience focused on the outcome you want.</p></div></div>)}</div></div>
  if (type === 'faq') return <div className="presentation-body faq">{['What can this service do?', 'How does this view adapt?', 'Can I change the layout?'].map(item => <details key={item}><summary>{item}</summary><p>The answer is composed from the service catalog and the current UI plan.</p></details>)}</div>
  if (type === 'carousel') return <div className="presentation-body carousel"><div><span>0{slide + 1}</span><h4>{['Make the complex feel simple.', 'Put the important thing first.', 'Keep the next step obvious.'][slide]}</h4><p>{section.body}</p></div><div><button onClick={() => setSlide((slide + 2) % 3)} aria-label="Previous"><ChevronLeft /></button><button onClick={() => setSlide((slide + 1) % 3)} aria-label="Next"><ChevronRight /></button></div></div>
  if (type === 'testimonial') return <div className="presentation-body quote"><Quote size={32} /><p>“Start with intent. Reveal the right interface. Keep every next step clear.”</p><span>Custom Jev UI design principle</span></div>
  if (type === 'media-panel') return <div className="presentation-body product-preview"><div className="preview-sidebar"><i /><i /><i /></div><div className="preview-canvas"><div className="preview-head"><span>Live workspace</span><b>•••</b></div><div className="preview-metrics"><i /><i /><i /></div><div className="preview-chart"><span /><span /><span /><span /><span /><span /><span /></div></div><button aria-label="Play preview"><Play size={20} /></button></div>
  if (type === 'cta-banner') return <div className="presentation-body cta-banner"><div><h4>{section.title}</h4><p>{section.body}</p></div><Button>Get started <ArrowRight size={15} /></Button></div>
  if (type === 'footer') return <div className="presentation-body footer-links">{['Product', 'Solutions', 'Developers', 'Resources'].map(group => <div key={group}><strong>{group}</strong><span>Overview</span><span>Guides</span><span>Contact</span></div>)}</div>
  return <div className="presentation-body presentation-copy"><div className="presentation-glow"><Sparkles size={24} /></div><span>{section.kicker}</span><h4>{section.title}</h4><p>{section.body}</p><Button>Learn more <ArrowRight size={15} /></Button></div>
}
