import { ArrowDown, ArrowDownRight, ArrowLeft, ArrowRight, ArrowUpRight, AudioLines, BookOpen, BriefcaseBusiness, Check, CirclePlay, Compass, FileText, Fingerprint, Layers3, Map, Orbit, Search, Sparkles, Target, Waypoints } from 'lucide-react'
import { motion, useReducedMotion } from 'motion/react'
import { Link, useLocation, useNavigate } from 'react-router'
import { useEffect, useState, type PointerEvent } from 'react'
import { send, useAction, useData, type Person, type Persona, type Showcase } from '@/api'
import { ActionLink, Brand, Busy, Empty, Entrance, Feedback, MatchView, Surface, Wait } from './shared'
import { Button } from './ui/button'
import { Badge } from './ui/badge'
import { Input } from './ui/input'
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs'

const MotionLink = motion.create(Link)

const stages = [
  {id:'resume',label:'Resume intake', icon:FileText, route:'profile', title:'Start with your resume', description:'Upload a PDF or DOCX to extract skills, education and project details.'},
  {id:'profile',label:'Profile review', icon:Fingerprint, route:'profile',title:'Check the extracted details', description:'Edit the draft and confirm the records you want to use.'},
  {id:'career',label:'Career discovery', icon:Compass, route:'career',title:'Explore careers that fit your interests',description:'Compare role requirements and see how they connect to your profile.'},
  {id:'jobs',label:'Job discovery', icon:Search, route:'opportunities',title:'Find source-linked jobs and internships',description:'Search public employer feeds and open the original application page.'},
  {id:'eligibility',label:'Eligibility', icon:Check, route:'opportunities/orbit-swe',title:'Check the stated requirements',description:'See whether explicit criteria match or need more information.'},
  {id:'match',label:'Skill matching', icon:Target, route:'opportunities/orbit-swe',title:'See the evidence behind a match',description:'Compare employer requirements against your confirmed profile.'},
  {id:'gaps',label:'Skill gaps', icon:Layers3, route:'gaps',title:'Find the next skill to work on',description:'See where your profile needs practice or stronger evidence.'},
  {id:'roadmap',label:'Learning roadmap', icon:Map, route:'roadmap',title:'Build a preparation plan',description:'Turn your priorities and available time into weekly work.'},
  {id:'coach',label:'Resume feedback', icon:Sparkles, route:'coach',title:'Improve the way you show your work',description:'Get feedback and draft suggestions for a target role.'},
  {id:'interview',label:'Mock interview', icon:AudioLines, route:'interview',title:'Practice explaining your thinking',description:'Answer role-focused prompts and review the practice rubric.'},
  {id:'applications',label:'Application tracking', icon:BriefcaseBusiness, route:'applications',title:'Keep every application in sight',description:'Track your progress, reminders and next steps in one place.'},
] as const

export function PublicNav() {
  return <header className="public-nav wrap"><Brand light/><nav aria-label="Public navigation">
    <Link className="desktop-nav-link" to="/#features">Features</Link><Link to="/showcase">Showcase</Link><Link className="desktop-nav-link" to="/#how">How it works</Link>
  </nav><div className="nav-actions"><Link to="/login" className="login-link">Sign in</Link><ActionLink to="/signup">Get started <ArrowUpRight size={14}/></ActionLink></div></header>
}
function HeroVisual({data}:{data:Showcase|null}) {
  const reduced = useReducedMotion()
  function moveLight(event: PointerEvent<HTMLDivElement>) {
    if (reduced || event.pointerType !== 'mouse') return
    const surface = event.currentTarget
    const bounds = surface.getBoundingClientRect()
    const x = (event.clientX - bounds.left) / bounds.width
    const y = (event.clientY - bounds.top) / bounds.height
    surface.style.setProperty('--light-x', `${x * 100}%`)
    surface.style.setProperty('--light-y', `${y * 100}%`)
    surface.style.setProperty('--glass-x', `${(x - .5) * 24}px`)
    surface.style.setProperty('--glass-y', `${(y - .5) * 19}px`)
  }
  return <div className="hero-visual" onPointerMove={moveLight} onPointerLeave={event => {
    for (const property of ['--light-x', '--light-y', '--glass-x', '--glass-y']) {
      event.currentTarget.style.removeProperty(property)
    }
  }}>
    <div className="hero-stage" aria-hidden="true">
      <span className="stage-guides horizontal"/><span className="stage-guides vertical"/>
      <div className="hero-halo"/><div className="hero-prism"/><div className="hero-orb-offset"><div className="hero-orb"><div/><div/><div/></div></div>
      <span className="stage-dot d1"/><span className="stage-dot d2"/><span className="stage-dot d3"/>
    </div>
    <MotionLink to="/showcase?stage=resume" className="floating-card float-resume" initial={reduced?false:{opacity:0,x:-8,y:8}} animate={{opacity:1,x:0,y:0}} transition={{delay:.18,duration:.48}}>
      <span className="float-icon violet"><FileText size={18}/></span><span><strong>Resume review</strong><small>{data ? data.resume.filename : 'Review extracted details'}</small></span><Check size={15} className="float-check"/>
    </MotionLink>
    <MotionLink to="/showcase?stage=match" className="floating-card float-match" initial={reduced?false:{opacity:0,x:8,y:8}} animate={{opacity:1,x:0,y:0}} transition={{delay:.29,duration:.48}}>
      <span className="float-icon mint"><Target size={18}/></span><span><strong>Skill compatibility</strong><small>{data ? data.job.company+' · Internship' : 'Compare role requirements'}</small></span>{data?.match.compatibility!=null&&<b>{data.match.compatibility}%</b>}
    </MotionLink>
    <MotionLink to="/showcase?stage=roadmap" className="floating-card float-plan" initial={reduced?false:{opacity:0,y:12}} animate={{opacity:1,y:0}} transition={{delay:.43,duration:.48}}>
      <span className="float-icon blue"><Map size={18}/></span><span><strong>Preparation roadmap</strong><small>{data?data.plan.weeks+' weeks · '+data.plan.tasks.length+' tasks':'Weekly goals'}</small></span><ArrowUpRight size={15}/>
    </MotionLink>
    <div className="visual-caption"><span/><span>{data?'SYNTHETIC PRODUCT PREVIEW':'PRODUCT PREVIEW'}</span></div>
  </div>
}
export function Landing() {
  const preview = useData<Showcase>('/showcase')
  const {hash} = useLocation()
  const panels = [
    {icon:Compass,title:'Find a direction',copy:'Compare paths from software and data to quant and research. Explore even when you’re starting with a blank profile.',key:'career'},
    {icon:Search,title:'Discover real opportunities',copy:'Search supported employer feeds. Check the source, open the listing and save the roles worth a closer look.',key:'jobs'},
    {icon:Target,title:'See where you stand',copy:'Review eligibility and see which skills your profile supports. Spot what you can practise or demonstrate next.',key:'match'},
    {icon:Map,title:'Know what to do next',copy:'Build a weekly roadmap around your time. Practise interviews and keep track of each application.',key:'roadmap'},
  ]
  return <div className="public dark-landing"><PublicNav/><main>
    <section className="hero wrap">
      <Entrance className="hero-copy"><div className="hero-eyebrow"><span/><span>THE STUDENT CAREER WORKSPACE</span></div>
        <h1>Find your<br/>next <em>move.</em></h1>
        <p>Explore careers, find real opportunities, and build the skills to go after them. All from one student workspace.</p>
        <div className="hero-actions"><ActionLink to="/signup">Build my career plan <ArrowRight size={17}/></ActionLink><ActionLink to="/showcase" quiet><CirclePlay size={17}/> Watch the workflow</ActionLink></div>
        <div className="hero-foot"><Check size={15}/> Start with or without a resume <span/> <Link to="/demo">Try the live demo <ArrowUpRight size={13}/></Link></div>
      </Entrance>
      <HeroVisual data={preview.data}/>
    </section>
    <div className="process-strip"><div className="wrap process-inner"><span>THE CAREERBRIDGE WORKFLOW</span><div><span><FileText/> Profile</span><ArrowRight/><span><Compass/> Explore</span><ArrowRight/><span><Target/> Match</span><ArrowRight/><span><Map/> Prepare</span><ArrowRight/><span><BriefcaseBusiness/> Apply</span></div><a href="#features" aria-label="Explore features"><ArrowDown size={17}/></a></div></div>
    <section id="features" className="marketing-section wrap">
      <div className="marketing-heading"><span className="section-kicker"><span/> YOUR CAREER, IN FOCUS</span><h2>From figuring it out<br/>to following through.</h2><p>A place to make sense of career paths, find opportunities and prepare for the ones you care about.</p></div>
      <div className="feature-grid">{panels.map(({icon:Icon,title,copy,key})=><Link className="feature-tile" key={key} to={'/showcase?stage='+key}><Icon size={22}/><div><h3>{title}</h3><p>{copy}</p></div><ArrowUpRight className="tile-arrow" size={17}/></Link>)}</div>
    </section>
    <section id="how" className="marketing-section wrap how-section"><div className="marketing-heading"><span className="section-kicker"><span/> HOW NEXORA WORKS</span><h2>Build your next step.</h2><p>Start wherever you are and pick up from the same workspace when you return.</p></div>
      <div className="workflow-grid">{stages.map(({icon:Icon,id,label})=><Link className="workflow-mini" to={'/showcase?stage='+id} key={id}><Icon size={19}/><strong>{label}</strong><ArrowDownRight size={15}/></Link>)}</div></section>
    <section className="wrap marketing-section"><div className="final-cta"><Orbit size={36}/><h2>Take the next step.</h2><div className="hero-actions"><ActionLink to="/signup">Create a workspace <ArrowRight size={17}/></ActionLink><ActionLink to="/demo" quiet>Open demo</ActionLink><Link to="/login">Sign in</Link></div></div></section>
  </main><footer className="wrap marketing-footer"><Brand light/><span>A workspace for student career preparation.</span><Link to="/showcase">Showcase</Link></footer><HashScroll hash={hash}/></div>
}
function HashScroll({hash}:{hash:string}) {
  useEffect(() => {
    if (hash.length < 2) return
    const frame = requestAnimationFrame(() => document.getElementById(hash.slice(1))?.scrollIntoView())
    return () => cancelAnimationFrame(frame)
  }, [hash])
  return null
}
export function ShowcasePage() {
  const sample = useData<Showcase>('/showcase')
  const navigate = useNavigate()
  const location = useLocation()
  const key = new URLSearchParams(location.search).get('stage')
  const stage = stages.find(item=>item.id===key) || stages[0]
  const stageIndex = stages.indexOf(stage)
  const previous = stages[stageIndex - 1]
  const next = stages[stageIndex + 1]
  const action = useAction()
  const data = sample.data
  function openDemo() {
    void action.run(async()=>{ await send<Person>('/demo/arjun','POST'); navigate('/workspace/'+stage.route) })
  }
  return <div className="public dark-landing showcase"><PublicNav/><main className="wrap"><header className="showcase-title"><Link to="/" className="back-link"><ArrowLeft size={15}/> Back to Nexora</Link><div className="section-kicker"><span/> PRODUCT SHOWCASE</div><h1>See the journey unfold.</h1><p>Choose a step to explore a synthetic student’s records and open the actual feature in the demo workspace.</p></header>
    <Tabs orientation="vertical" value={stage.id} onValueChange={value=>navigate('/showcase?stage='+value,{replace:true,preventScrollReset:true})} className="showcase-tabs">
      <TabsList className="stage-list" aria-label="Career workflow steps">{stages.map(({id,label,icon:Icon})=><TabsTrigger className="stage-button" key={id} value={id}><Icon size={17}/>{label}<ArrowRight size={13}/></TabsTrigger>)}</TabsList>
      {stages.map(item=><TabsContent className="stage-content" key={item.id} value={item.id}>{item.id===stage.id&&<Entrance id={stage.id}>
        <div className="stage-intro"><Badge variant="outline">Synthetic demonstration</Badge><h2>{stage.title}</h2><p>{stage.description}</p></div>
        <Wait loading={sample.loading} error={sample.error} retry={sample.reload}>{data&&<Surface className="stage-sample"><StageSample stage={stage.id} data={data}/></Surface>}</Wait>
        <Feedback error={action.error}/><Button onClick={openDemo} disabled={action.busy||!data} className="stage-cta"><Busy busy={action.busy}>Open in demo workspace <ArrowUpRight size={16}/></Busy></Button>
        <nav aria-label="Showcase stage navigation" className="stage-navigation">
          {previous ? <Link to={'/showcase?stage='+previous.id} preventScrollReset><ArrowLeft size={15}/>{previous.label}</Link> : <span/>}
          {next && <Link to={'/showcase?stage='+next.id} preventScrollReset>{next.label}<ArrowRight size={15}/></Link>}
        </nav>
      </Entrance>}</TabsContent>)}
    </Tabs></main></div>
}
function StageSample({stage,data}:{stage:typeof stages[number]['id'];data:Showcase}) {
  if (stage==='match'||stage==='eligibility'||stage==='gaps') return <MatchView value={data.match}/>
  if (stage==='jobs') return <div className="stack"><strong>{data.job.title}</strong><span>{data.job.company} · {data.job.location}</span><p>{data.job.description}</p><Badge variant="outline">{data.job.source}</Badge></div>
  if (stage==='career') return <div className="stack">{data.careers.slice(0,3).map(item=><div key={item.id} className="evidence-row"><div><strong>{item.title}</strong><small>{item.description}</small></div><Compass size={15}/></div>)}</div>
  if (stage==='roadmap') return <div className="stack">{data.plan.tasks.map(task=><div className="evidence-row" key={task.id}><div><strong>{task.title}</strong><small>Week {task.week} · {task.minutes} min</small></div>{task.done?<Check size={17}/>:<BookOpen size={17}/>}</div>)}</div>
  if (stage==='applications') return <div className="stack"><strong>{data.application.job.title}</strong>{data.application.history.map(item=><div className="evidence-row" key={item.id}>{item.stage}<Check size={16}/></div>)}</div>
  if (stage==='interview') return <div className="stack"><strong>{data.interview.questions[0].prompt}</strong><p>{data.interview.answers[0].answer}</p><p className="muted">{data.interview.answers[0].feedback.explanation}</p></div>
  if (stage==='coach') return <div className="stack"><strong>Portfolio evidence from {data.profile.name}</strong><p>{data.profile.projects[0]}</p><p className="muted">Open the resume coach to submit this evidence for a role-specific suggestion.</p></div>
  return <div className="stack"><div className="evidence-row"><div><strong>{data.resume.filename}</strong><small>Version {data.resume.version} · {data.resume.status}</small></div><FileText size={20}/></div><div className="evidence-row"><div><strong>{data.profile.name}</strong><small>{data.profile.education[0]}</small></div><Check size={16}/></div><div className="tag-row">{data.resume.extracted.skills?.map(skill=><Badge key={skill.name} variant="outline">{skill.name}</Badge>)}</div></div>
}
export function DemoPage() {
  const personas = useData<Persona[]>('/demo/personas')
  const action = useAction()
  const navigate = useNavigate()
  return <div className="public dark-landing showcase"><PublicNav/><main className="wrap"><header className="showcase-title"><Link to="/" className="back-link"><ArrowLeft size={15}/> Back to Nexora</Link><div className="section-kicker"><span/> LIVE DEMO</div><h1>Choose a student profile.</h1><p>Each persona opens a private demo workspace with synthetic records. You can edit profiles, generate plans and try the student tools.</p></header>
    <Feedback error={action.error}/><Wait loading={personas.loading} error={personas.error} retry={personas.reload}>{personas.data&&
      (personas.data.length?<div className="persona-grid">{personas.data.map(persona=><Surface key={persona.id}><div className="avatar">{persona.name.split(' ').map(part=>part[0]).join('')}</div><h2>{persona.name}</h2><Badge variant="outline">{persona.role}</Badge><p>{persona.description}</p><Button disabled={action.busy} onClick={()=>void action.run(async()=>{await send('/demo/'+persona.id,'POST'); navigate('/workspace')})}>Open workspace <ArrowRight size={16}/></Button></Surface>)}</div>:<Empty title="Demo is unavailable">Create an account to use a personal workspace.</Empty>)}</Wait></main></div>
}
export function AuthPage({register}:{register:boolean}) {
  const action=useAction()
  const navigate=useNavigate()
  return <div className="public dark-landing auth"><PublicNav/><main className="wrap auth-main"><Entrance><Surface className="auth-panel"><div className="section-kicker"><span/> STUDENT WORKSPACE</div><h1>{register?'Create your workspace':'Welcome back'}</h1><p>{register?'Explore career paths and start a plan at your own pace.':'Sign in to your Nexora workspace.'}</p>
    <form className="stack" onSubmit={event=>{event.preventDefault();const form=new FormData(event.currentTarget);void action.run(async()=>{await send('/auth/'+(register?'register':'login'),'POST',Object.fromEntries(form));navigate(register?'/workspace/profile':'/workspace')})}}>
      {register&&<label>Full name<Input name="name" autoComplete="name" maxLength={100} required/></label>}
      <label>Email<Input name="email" type="email" autoComplete="email" required/></label>
      <label>Password<Input name="password" type="password" autoComplete={register?'new-password':'current-password'} minLength={8} maxLength={128} required/></label>
      <Feedback error={action.error}/><Button type="submit" disabled={action.busy}><Busy busy={action.busy}>{register?'Create account':'Sign in'} <ArrowRight size={16}/></Busy></Button>
    </form><div className="auth-foot"><Link to={register?'/login':'/signup'}>{register?'Already have an account? Sign in':'New to Nexora? Create an account'}</Link><Link to="/demo">Try demo</Link></div></Surface></Entrance></main></div>
}
