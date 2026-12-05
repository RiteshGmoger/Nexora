import { ArrowRight, ArrowUpRight, AudioLines, BriefcaseBusiness, CalendarDays, ClipboardList, FileText, Sparkles } from 'lucide-react'
import { useState } from 'react'
import { Link, useLocation } from 'react-router'
import { humanDate, lines, send, useAction, useData, type Application, type ChatConnection, type Interview, type ProfileRecord } from '@/api'
import { ActionLink, Busy, Empty, Feedback, ListingMark, PageTitle, SectionTitle, Surface, Wait } from '@/components/shared'
import { useAccount } from '@/components/workspace'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

const stages=['Saved','Preparing','Applied','Assessment','Interview','Shortlisted','Offer','Rejected','Withdrawn']
function ApplicationEditor({item,onUpdate}:{item:Application;onUpdate:(item:Application)=>void}) {
  const [status,setStatus]=useState(item.status)
  const [notes,setNotes]=useState(item.notes)
  const [checks,setChecks]=useState(item.checklist.join('\n'))
  const [reminder,setReminder]=useState(item.reminder_on||'')
  const [applied,setApplied]=useState(item.applied_on||'')
  const [links,setLinks]=useState((item.links||[]).join('\n'))
  const [assessment,setAssessment]=useState(item.assessment_on||'')
  const [interview,setInterview]=useState(item.interview_on||'')
  const [followUp,setFollowUp]=useState(false)
  const action=useAction()
  return <Surface className="application-editor">
    <div className="title-icon"><ListingMark company={item.job.company}/><div><h2>{item.job.title}</h2><p>{item.job.company}{item.job.demo?' · Synthetic demo listing':''}</p></div></div>
    {item.needs_attention&&<div className="feedback"><CalendarDays size={16}/> An application deadline, follow-up, assessment or interview is due.</div>}
    <form className="stack" onSubmit={event=>{event.preventDefault();void action.run(async()=>{onUpdate(await send<Application>('/applications/'+item.opportunity_id,'PUT',{status,notes,checklist:lines(checks),reminder_on:reminder||null,assessment_on:assessment||null,interview_on:interview||null,applied_on:applied||null,links:lines(links)}))},'Application updated.')}}>
      <div className="form-grid"><label>Application stage<select value={status} onChange={event=>setStatus(event.target.value)}>{stages.map(stage=><option key={stage}>{stage}</option>)}</select></label>
        <label>Date applied<Input type="date" value={applied} onChange={event=>setApplied(event.target.value)}/></label>
        <label>Reminder date<Input type="date" value={reminder} onChange={event=>setReminder(event.target.value)}/></label><label>Assessment date<Input type="date" value={assessment} onChange={event=>setAssessment(event.target.value)}/></label><label>Interview date<Input type="date" value={interview} onChange={event=>setInterview(event.target.value)}/></label></div>
      <div className="form-grid"><label>Notes<textarea rows={3} value={notes} maxLength={5000} onChange={event=>setNotes(event.target.value)}/></label><label>Important links<textarea rows={3} value={links} onChange={event=>setLinks(event.target.value)} placeholder="One HTTPS link per line"/></label><label>Document checklist<textarea rows={3} value={checks} onChange={event=>setChecks(event.target.value)} placeholder="One item per line"/></label></div>
      <div className="actions"><Button type="submit" disabled={action.busy}><Busy busy={action.busy}>Save application</Busy></Button>
        {(item.job.apply_url||item.job.url)&&item.job.status==='active'&&<Button variant="outline" render={<a href={item.job.apply_url||item.job.url||undefined} target="_blank" rel="noreferrer">Original application <ArrowUpRight size={15}/></a>}/>}
        <ActionLink quiet to="/workspace/interview">Interview practice</ActionLink><Button variant="ghost" type="button" onClick={()=>setFollowUp(!followUp)} aria-expanded={followUp}>Draft follow-up</Button>
      </div>
    </form>
    <Feedback error={action.error} message={action.message}/>
    {followUp&&<label>Follow-up draft<textarea rows={6} defaultValue={'Hello '+item.job.company+' hiring team,\n\nI’m following up on the '+item.job.title+' position. I’m interested in learning more about the role and would be happy to provide any further information.\n\nThank you for your time,\n[Your name]'}/></label>}
    <div className="application-history"><SectionTitle title="Stage history"/>{item.history.map(entry=><div className="history-row" key={entry.id}><span/>{entry.stage}<small>{humanDate(entry.created_at)}</small></div>)}</div>
  </Surface>
}
export function ApplicationsPage() {
  const location=useLocation()
  const selected=new URLSearchParams(location.search).get('job')
  const apps=useData<Application[]>('/applications')
  const [filter,setFilter]=useState('')
  const [updated,setUpdated]=useState<Record<string,Application>>({})
  const rows=(apps.data||[]).map(item=>updated[item.id]||item)
  return <div className="stack"><PageTitle title="Applications" description="Keep saved jobs, application dates and interview reminders in one place." action={<ActionLink to="/workspace/opportunities">Find jobs <ArrowRight size={15}/></ActionLink>}/>
    <Wait loading={apps.loading} error={apps.error} retry={apps.reload}>{apps.data&&(rows.length?
      <div className="application-layout"><Surface className="application-list">
        <label>Filter by stage<select value={filter} onChange={event=>setFilter(event.target.value)}><option value="">All stages</option>{stages.map(stage=><option key={stage}>{stage}</option>)}</select></label>
        {rows.filter(x=>!filter||x.status===filter).map(item=><Link to={'/workspace/applications?job='+item.opportunity_id} className={'application-link '+(selected===item.opportunity_id?'is-active':'')} key={item.id}><ListingMark company={item.job.company}/><span><strong>{item.job.title}</strong><small>{item.job.company} · {item.status}</small></span></Link>)}
        {filter&&!rows.some(x=>x.status===filter)&&<p className="muted">No applications at this stage.</p>}
      </Surface><div>{rows.find(item=>item.opportunity_id===selected)||(!selected&&rows[0])?<ApplicationEditor key={selected||rows[0].id} item={rows.find(item=>item.opportunity_id===selected)||rows[0]} onUpdate={item=>setUpdated({...updated,[item.id]:item})}/>:<Empty title="Application not found">Choose a saved application from the list.</Empty>}</div></div>:
      <Empty title="No tracked applications yet" action={<ActionLink to="/workspace/opportunities">Browse opportunities</ActionLink>}>Save a listing to start tracking your preparation and application.</Empty>)}</Wait>
  </div>
}

const topics=['Technical','DSA','Probability','Computer science','Behavioral','Projects']
export function InterviewPage() {
  const {chatPath}=useAccount()
  const history=useData<Interview[]>('/interviews')
  const [topic,setTopic]=useState('Technical')
  const [session,setSession]=useState<Interview|null>(null)
  const [answer,setAnswer]=useState('')
  const action=useAction()
  const active=session?.questions[session.answers.length]
  return <div className="stack"><PageTitle title="Interview practice" description="Practise one question at a time and review your feedback."/>
    <div className="actions">
      <Button render={<Link to={chatPath} state={{draft:'Start a mock interview for a role that suits my profile.'}}>Start AI mock interview</Link>}/>
      <Button variant="outline" render={<Link to={chatPath} state={{draft:'Help me find public interview experiences.'}}>Find interview experiences</Link>}/>
    </div>
    <Surface><div className="title-icon"><span className="feature-icon purple"><AudioLines size={20}/></span><div><h2>Quick practice</h2><p>Choose a topic and use the answer checklist.</p></div></div><form className="actions align-end" onSubmit={event=>{event.preventDefault();void action.run(async()=>{setSession(await send<Interview>('/interviews','POST',{topic}));setAnswer('');history.reload()})}}>
      <label>Practice topic<select value={topic} onChange={event=>setTopic(event.target.value)}>{topics.map(name=><option key={name}>{name}</option>)}</select></label>
      <Button disabled={action.busy} type="submit"><Busy busy={action.busy}>Start practice <ArrowRight size={16}/></Busy></Button>
    </form></Surface><Feedback error={action.error}/>
    {session&&<Surface className="practice-panel"><SectionTitle title={session.topic+' practice'} action={<Badge variant="outline">{active?'In progress':'Practice complete'}</Badge>}/>
      {session.answers.map((item,i)=><details className="details" open key={i}><summary>Feedback for question {i+1}</summary><div className="stack">
        <strong>{session.questions[i].prompt}</strong><p>{item.answer}</p><p>{item.feedback.explanation}</p><div className="tag-row">{item.feedback.covered.map(word=><Badge key={word} variant="outline" className="positive">{word}</Badge>)}</div>
        <p>{item.feedback.follow_up}</p><small className="muted">{item.feedback.rubric}</small>
      </div></details>)}
      {active&&session.questions[0]?.ai&&session.thread_id&&<ActionLink to={`/workspace?thread=${session.thread_id}`}>Continue AI practice in chat</ActionLink>}
      {active&&session.questions[0]?.ai&&!session.thread_id&&<p className="muted">This mock interview is available to review. Start a new one in chat to keep practising.</p>}
      {active&&!session.questions[0]?.ai&&<form className="stack" onSubmit={event=>{event.preventDefault();void action.run(async()=>{setSession(await send<Interview>('/interviews/'+session.id+'/answer','POST',{answer,index:session.answers.length}));setAnswer('');history.reload()})}}>
        <label><strong>{active.prompt}</strong><textarea value={answer} onChange={event=>setAnswer(event.target.value)} rows={5} minLength={8} maxLength={4500} required placeholder="Explain your approach in a few sentences."/></label>
        <div><Button type="submit" disabled={action.busy||answer.trim().length<8}><Busy busy={action.busy}>Review answer <ArrowRight size={15}/></Busy></Button></div>
      </form>}
    </Surface>}
    <Wait loading={history.loading} error={history.error} retry={history.reload}>{history.data&&<Surface><SectionTitle title="Past sessions"/>{history.data.length?history.data.map(item=><div className="evidence-row" key={item.id}><div><strong>{item.topic}</strong><small>{item.answers.length} answers recorded</small></div><Button variant="outline" onClick={()=>{setSession(item);setAnswer('')}}>{item.questions[0]?.ai?'Review AI practice':item.answers.length<item.questions.length?'Resume':'Review'}</Button></div>):<p className="muted">Your practice history will appear here after you start a session.</p>}</Surface>}</Wait>
  </div>
}

export function CoachPage() {
  const {user}=useAccount()
  const connection=useData<ChatConnection>('/chat/connection')
  const profile=useData<ProfileRecord>('/profile')
  const [mode,setMode]=useState('resume')
  const [target,setTarget]=useState('')
  const [text,setText]=useState('')
  const [consent,setConsent]=useState(false)
  const [result,setResult]=useState<{text:string;provider:string;tokens:number|null;cost:number|null}|null>(null)
  const action=useAction()
  return <div className="stack"><PageTitle title="Improve my resume" description="Use your real projects and experience to write a stronger resume."/>
    <Surface><div className="title-icon"><span className="feature-icon purple"><Sparkles size={20}/></span><div><h2>Work on a draft</h2><p>Paste one project, work experience or resume section to get specific suggestions.</p></div></div>
      <form className="stack" onSubmit={event=>{event.preventDefault();void action.run(async()=>setResult(await send('/coach','POST',{mode,target,text,external_consent:consent})))}}>
        <div className="form-grid"><label>What are you working on?<select value={mode} onChange={event=>setMode(event.target.value)}><option value="resume">Resume and portfolio feedback</option><option value="cover-letter">Cover letter draft</option></select></label><label>Target role<Input value={target} maxLength={230} onChange={event=>setTarget(event.target.value)} placeholder="Software engineering intern"/></label></div>
        <label>Evidence or draft<textarea rows={6} value={text} onChange={event=>setText(event.target.value)} maxLength={4500} required/></label>
        {!user.demo&&<label className="check-label"><input type="checkbox" checked={consent} onChange={event=>setConsent(event.target.checked)}/> {connection.data?.connected?'Use my connected AI and saved profile for this draft':'Allow the configured AI to read this excerpt'}</label>}
        <div className="actions"><Button type="submit" disabled={action.busy||!text.trim()}><Busy busy={action.busy}>Get suggestions <Sparkles size={16}/></Busy></Button>{profile.data?.data.projects.length ? <Button variant="outline" type="button" onClick={()=>setText(profile.data?.data.projects.join('\n').slice(0,4500)||'')}><FileText size={16}/> Use my project evidence</Button>:null}</div>
      </form>
    </Surface><Feedback error={action.error}/>
    {result&&<Surface><SectionTitle title="Draft feedback" action={<Badge variant="outline">{result.provider}</Badge>}/><p className="job-description">{result.text}</p>{result.tokens!=null&&<small className="muted">{result.tokens} provider tokens</small>}<ActionLink quiet to="/workspace/profile">View my profile <ArrowRight size={15}/></ActionLink></Surface>}
  </div>
}
