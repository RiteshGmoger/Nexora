import { ArrowRight, ArrowUpRight, Check, ChevronDown, Compass, Map, Plus, Target } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router'
import { type Career, type Match, type ProfileRecord, type Roadmap, type Task, send, useAction, useData } from '@/api'
import { ActionLink, Busy, Empty, EvidenceRows, Feedback, PageTitle, SectionTitle, Surface, Wait } from '@/components/shared'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

const options = [['programming','Programming'],['building','Building products'],['math','Mathematics'],['data','Working with data'],['research','Research'],['systems','Operating systems'],['finance','Finance'],['logic','Logic problems'],['security','Defensive security']]
export const roles = Object.entries({'software':'Software engineering','backend':'Backend development','quant-dev':'Quantitative development','quant-research':'Quantitative research','data':'Data science','ml':'AI and machine learning','security':'Cybersecurity','cloud':'Cloud engineering','fintech':'Financial technology','research':'Research and development'})
export function CareerPage() {
  const profile = useData<ProfileRecord>('/profile')
  const [interests,setInterests] = useState<string[]>([])
  const [strengths,setStrengths] = useState('')
  const [goal,setGoal] = useState('')
  const [results,setResults] = useState<Career[]|null>(null)
  const action = useAction()
  const navigate=useNavigate()
  useEffect(()=>{if(profile.data)setInterests(profile.data.data.interests)},[profile.data])
  return <div className="stack"><PageTitle title="Explore careers" description="Explore several directions based on the kind of work you enjoy."/>
    <Surface><div className="title-icon"><span className="feature-icon purple"><Compass size={19}/></span><div><h2>Start with your interests</h2><p>Choose anything you want to explore. You can change your answers later.</p></div></div>
      <form className="stack" onSubmit={event=>{event.preventDefault();void action.run(async()=>{const list=await send<Career[]>('/careers','POST',{interests,strengths:strengths?[strengths]:[],goal});setResults(list)})}}>
        <div className="tag-row interests">{options.map(([value,label])=><Button type="button" variant={interests.includes(value)?'default':'outline'} aria-pressed={interests.includes(value)} key={value} onClick={()=>setInterests(previous=>previous.includes(value)?previous.filter(v=>v!==value):[...previous,value])}>{interests.includes(value)&&<Check size={14}/>} {label}</Button>)}</div>
        <div className="form-grid"><label>Academic strength<select value={strengths} onChange={event=>setStrengths(event.target.value)}><option value="">Select if you know</option>{options.map(([k,v])=><option value={k} key={k}>{v}</option>)}</select></label><label>Work you want to try<select value={goal} onChange={event=>setGoal(event.target.value)}><option value="">I’m still exploring</option>{options.map(([k,v])=><option value={k} key={k}>{v}</option>)}</select></label></div>
        <div className="actions"><Button type="submit" disabled={action.busy}><Busy busy={action.busy}>Find career paths <ArrowRight size={16}/></Busy></Button></div>
      </form>
    </Surface><Feedback error={action.error}/>
    {results&&<section className="stack" aria-live="polite"><SectionTitle title="Paths to explore"/><div className="career-grid">{results.map((role,i)=><Surface key={role.id}>
      <span className={'feature-icon '+(['purple','mint','peach'][i%3])}><Compass size={18}/></span><div><h2>{role.title}</h2><p>{role.description}</p></div><div className="tag-row">{role.skills.map(skill=><Badge key={skill} variant="outline">{skill}</Badge>)}</div>
      <div className="career-copy"><p><strong>Why explore it</strong> {role.reasons.join(' ')}</p><p><strong>Qualifications</strong> {role.qualifications}</p><p><strong>What to try</strong> {role.explore}</p></div>
      <Button disabled={action.busy||!profile.data} variant="outline" onClick={()=>void action.run(async()=>{if(!profile.data)return;await send('/profile','PUT',{...profile.data.data,target:role.id,interests});navigate('/workspace/gaps?role='+role.id)})}>Choose this role <ArrowRight size={15}/></Button>
    </Surface>)}</div></section>}
    <Feedback error={profile.error}/>
  </div>
}

function RoleSelect({value,onChange}:{value:string;onChange:(v:string)=>void}) {
  return <label>Target role<select value={value} onChange={event=>onChange(event.target.value)}>{roles.map(([key,title])=><option value={key} key={key}>{title}</option>)}</select></label>
}
type Gap = Match & {title:string;practice:{skill:string;task:string}[]}
export function GapPage() {
  const query=new URLSearchParams(useLocation().search)
  const profile=useData<ProfileRecord>('/profile')
  const [chosen,setChosen]=useState(query.get('role')||'')
  const role=chosen||profile.data?.data.target||'software'
  const job=query.get('job')
  const results=useData<Gap>('/gaps/'+role+(job?'?opportunity_id='+encodeURIComponent(job):''))
  return <div className="stack"><PageTitle title="What skills am I missing?" description="Turn the role’s requirements into a short list of evidence to build."/>
    <Surface className="gap-controls"><div className="title-icon"><span className="feature-icon mint"><Target size={20}/></span><div><h2>{job?'Selected opportunity':'Compare role requirements'}</h2><p>{job?'The skills below come from the linked opportunity.':'Choose a role to compare it with your confirmed profile.'}</p></div></div><RoleSelect value={role} onChange={setChosen}/></Surface>
    <Wait loading={results.loading} error={results.error} retry={results.reload}>{results.data&&<><Surface><SectionTitle title="Evidence breakdown"/><EvidenceRows items={results.data.evidence}/></Surface>
      <Surface><SectionTitle title="What to practice" action={<ActionLink to={'/workspace/roadmap?role='+role+(job?'&job='+job:'')}>Build a study plan <ArrowRight size={15}/></ActionLink>}/>{results.data.practice.length?results.data.practice.map(item=><div className="evidence-row" key={item.skill}><div><strong>{item.skill}</strong><small>{item.task}</small></div></div>):<p className="muted">There are no additional priorities in this comparison. Use a roadmap to strengthen your existing evidence.</p>}</Surface></>}</Wait>
  </div>
}

function TaskRow({task,onChange}:{task:Task;onChange:(task:Task)=>void}) {
  const [notes,setNotes]=useState(task.notes)
  const action=useAction()
  const update=(values:Partial<Task>)=>void action.run(async()=>{onChange(await send<Task>('/tasks/'+task.id,'PATCH',values))},'Progress saved.')
  return <div className={'task '+(task.done?'task-done':'')}><label className="task-label"><input type="checkbox" checked={task.done} disabled={action.busy} onChange={()=>update({done:!task.done})}/><span><strong>{task.title}</strong><small>{task.minutes} min</small></span></label><p>{task.detail}</p>
    <div className="task-actions">{task.resource.url.startsWith('/')?<Link to={task.resource.url}>{task.resource.title}<ArrowRight size={14}/></Link>:<a href={task.resource.url} target="_blank" rel="noreferrer">{task.resource.title}<ArrowUpRight size={14}/></a>}
      <details className="task-notes"><summary>Notes <ChevronDown size={13}/></summary><label>Task notes<textarea value={notes} maxLength={2500} rows={3} onChange={event=>setNotes(event.target.value)}/></label><Button variant="outline" disabled={action.busy||notes===task.notes} onClick={()=>update({notes})}>Save notes</Button></details>
    </div><Feedback error={action.error} message={action.message}/></div>
}

export function RoadmapPage() {
  const query=new URLSearchParams(useLocation().search)
  const navigate=useNavigate()
  const plans=useData<Roadmap[]>('/roadmaps')
  const profile=useData<ProfileRecord>('/profile')
  const [created,setCreated]=useState<Roadmap|null>(null)
  const [chosen,setChosen]=useState(query.get('role')||'')
  const [weeks,setWeeks]=useState<number|null>(null)
  const [minutes,setMinutes]=useState<number|null>(null)
  const [style,setStyle]=useState('')
  const [edit,setEdit]=useState(Boolean(query.get('role')))
  const action=useAction()
  const planId=query.get('plan')
  const current=(created&&(!planId||created.id===planId)?created:null)??plans.data?.find(plan=>plan.id===planId)??plans.data?.[0]??null
  const role=chosen||current?.role||profile.data?.data.target||'software'
  const timeline=weeks??current?.weeks??4
  const availability=minutes??current?.minutes??30
  const method=style||current?.style||'hands-on'
  const done=current?.tasks.filter(task=>task.done).length||0
  const groups=current?.tasks.reduce<Record<number,Task[]>>((map,task)=>({...map,[task.week]:[...(map[task.week]||[]),task]}),{})
  function build(regenerate:boolean) {
    void action.run(async()=>{
      const plan=await send<Roadmap>('/roadmaps'+(regenerate&&current?'/'+current.id:''),regenerate?'PUT':'POST',{role,weeks:timeline,minutes:availability,style:method,...(query.get('job')?{opportunity_id:query.get('job')}:{})})
      setCreated(plan);setEdit(false);plans.reload();navigate('/workspace/roadmap?plan='+plan.id,{replace:true})
    },regenerate?'Roadmap updated.':'Roadmap created.')
  }
  return <div className="stack"><PageTitle title="My preparation plan" description="A practical plan built from your target role, evidence and available time." action={current&&!edit&&<Button variant="outline" onClick={()=>{setEdit(true);setChosen(current.role)}}><Plus size={15}/> Adjust schedule</Button>}/>
    <Feedback error={action.error} message={action.message}/>
    <Wait loading={plans.loading} error={plans.error} retry={plans.reload}>{plans.data&&<>
      {(!current||edit)&&<Surface><div className="title-icon"><span className="feature-icon purple"><Map size={20}/></span><div><h2>Plan your preparation</h2><p>Choose the role, time and practice style you can commit to.</p></div></div>
        <form className="stack" onSubmit={event=>{event.preventDefault();build(Boolean(current)&&!query.get('job'))}}><div className="form-grid"><RoleSelect value={role} onChange={setChosen}/><label>Number of weeks<Input type="number" min={1} max={12} value={timeline} onChange={event=>setWeeks(event.target.valueAsNumber||0)} required/></label>
          <label>Minutes per weekday<Input type="number" min={10} max={240} value={availability} onChange={event=>setMinutes(event.target.valueAsNumber||0)} required/></label><label>Learning style<select value={method} onChange={event=>setStyle(event.target.value)}><option value="hands-on">Hands-on</option><option value="reading">Read, then practice</option></select></label></div>
          <div className="actions"><Button type="submit" disabled={action.busy}><Busy busy={action.busy}>{current&&!query.get('job')?'Regenerate roadmap':'Generate roadmap'} <ArrowRight size={16}/></Busy></Button>{current&&<Button type="button" variant="outline" onClick={()=>setEdit(false)}>Cancel</Button>}</div></form>
      </Surface>}
      {current&&<><Surface className="roadmap-summary">
        {plans.data.length>1&&<label>Saved study plans<select aria-label="Saved study plans" value={current.id} onChange={event=>{
          setCreated(null);setChosen('');setWeeks(null);setMinutes(null);setStyle('');setEdit(false)
          navigate('/workspace/roadmap?plan='+event.target.value)
        }}>
          {plans.data.map(plan=><option key={plan.id} value={plan.id}>{roles.find(([id])=>id===plan.role)?.[1]||plan.role} · {plan.days??plan.weeks*7} days · {plan.tasks.filter(task=>task.done).length}/{plan.tasks.length} done</option>)}
        </select></label>}<div><h2>{roles.find(([key])=>key===current.role)?.[1]}</h2><p>{current.days?current.days+" days":current.weeks+" weeks"} · {current.minutes} min per weekday · {done} / {current.tasks.length} tasks complete</p></div><progress value={done} max={current.tasks.length} aria-label="Roadmap completion"/></Surface>
        {Object.entries(groups||{}).map(([week,tasks])=><div className="roadmap-week" key={week}><span className="week-mark">{week}</span><Surface><SectionTitle title={'Week '+week}/>{tasks.map(task=><TaskRow key={task.id} task={task} onChange={updated=>setCreated({...current,tasks:current.tasks.map(item=>item.id===updated.id?updated:item)})}/>)}</Surface></div>)}</>}
    </>}</Wait>
  </div>
}
