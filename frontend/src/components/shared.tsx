import { ArrowRight, CircleAlert, Compass, LoaderCircle, Sparkles } from 'lucide-react'
import { motion, useReducedMotion } from 'motion/react'
import { Link } from 'react-router'
import type { ReactNode } from 'react'
import { Button } from './ui/button'
import { Card } from './ui/card'
import { Badge } from './ui/badge'
import type { Evidence, Job, Match } from '@/api'

export function Brand({light=false,to="/"}:{light?:boolean;to?:string}) {
  return <Link to={to} className={'brand '+(light?'brand-light':'')} aria-label="Nexora home"><span className="brand-mark"><i/><i/><i/></span><span>nexora<small>CAREERBRIDGE</small></span></Link>
}
export function ActionLink({to,children,quiet=false, className=''}:{to:string;children:ReactNode;quiet?:boolean;className?:string}) {
  return <Button className={className} variant={quiet?'outline':'default'} render={<Link to={to}>{children}</Link>}/>
}
export function PageTitle({title,description,action}:{title:string;description:string;action?:ReactNode}) {
  return <div className="page-title"><div><h1>{title}</h1><p>{description}</p></div>{action}</div>
}
export function SectionTitle({title,action}:{title:string;action?:ReactNode}) {
  return <div className="section-title"><h2>{title}</h2>{action}</div>
}
export function Surface({children,className=''}:{children:ReactNode;className?:string}) {
  return <Card className={'surface '+className}>{children}</Card>
}
export function Empty({title,children,action}:{title:string;children:ReactNode;action?:ReactNode}) {
  return <Surface className="empty"><Compass size={21}/><h2>{title}</h2><p>{children}</p>{action}</Surface>
}
export function Feedback({error,message}:{error?:string;message?:string}) {
  return error ? <div className="feedback error" role="alert"><CircleAlert size={16}/> {error}</div> : message ? <div role="status" className="feedback">{message}</div> : null
}
export function Wait({loading,error,retry,children}:{loading:boolean;error:string;retry?:()=>void;children:ReactNode}) {
  if (loading && !children) return <div className="skeleton" role="status"><LoaderCircle size={16} className="spin"/> Loading…</div>
  if (error) return <div><Feedback error={error}/>{retry&&<Button variant="outline" onClick={retry}>Try again</Button>}</div>
  return <>{children}</>
}
export function Entrance({children,id,className=''}:{children:ReactNode;id?:string;className?:string}) {
  const reduce = useReducedMotion()
  return <motion.div key={id} initial={reduce?false:{opacity:.68,y:7}} animate={{opacity:1,y:0}} transition={{duration:.28,ease:[.18,.68,.3,1]}} className={className}>{children}</motion.div>
}
export function ListingMark({company}:{company:string}) {
  return <span className={'listing-mark shade-'+(company.charCodeAt(0)%4)} aria-hidden="true">{company.slice(0,1)}</span>
}
export function JobRow({job}:{job:Job}) {
  return <Link className="job-row" to={'/workspace/opportunities/'+job.id}><ListingMark company={job.company}/><span className="job-main"><strong>{job.title}</strong><small>{job.company} · {job.location || 'Location not specified'}</small></span><span className="job-labels">{job.demo&&<Badge variant="outline">Demo listing</Badge>}{job.employment&&<Badge variant="secondary">{job.employment}</Badge>}</span><ArrowRight size={16} className="arrow"/></Link>
}
export function EvidenceRows({items}:{items:Evidence[]}) {
  if (!items.length) return <p className="muted">This listing has no skills Nexora could compare.</p>
  return <div className="evidence-list">{items.map(item=><div className="evidence-row" key={item.skill}><div><strong>{item.skill}</strong>
    <small>{item.requirement}{item.resume_supported&&' · Found in reviewed resume'} · {item.detail}</small></div>
    <Badge variant="outline" className={item.state==='Demonstrated'||item.state==='Assessment passed'?'positive':''}>{item.state==='Demonstrated'?'Student provided an example':item.state==='Declared'?'Student reported':item.state}</Badge></div>)}</div>
}
export function MatchView({value,sectioned=false}:{value:Match;sectioned?:boolean}) {
  const required = value.evidence.filter(item=>item.requirement==='required')
  const preferred = value.evidence.filter(item=>item.requirement==='preferred')
  return <div className="stack"><div className="match-summary"><div><span>Eligibility</span><strong>{value.eligibility}</strong></div><div><span>Skill compatibility</span><strong>{value.compatibility === null ? 'Not specified' : value.compatibility+'%'}</strong></div></div>
    {value.compatibility!==null&&<p className="muted">Based on {required.length} required and {preferred.length} preferred skills found in the listing. Required skills count twice. A skill reported without an example receives half credit.</p>}
    {value.checks.map(c=><div className="evidence-row" key={c.label+c.detail}><div><strong>{c.label}</strong><small>{c.detail}</small></div><Badge variant="outline">{c.state}</Badge></div>)}
    {sectioned?<><h4>Required skills</h4><EvidenceRows items={required}/>
      <h4>Preferred skills</h4><EvidenceRows items={preferred}/></>:<EvidenceRows items={value.evidence}/>}
    {value.reasons.map(reason=><p className="match-reason" key={reason}><Sparkles size={14}/>{reason}</p>)}</div>
}
export function PracticePreview({match}:{match:Match}) {
  const priorities = match.practice ?? []
  if (priorities.length) return <ul className="practice-preview">{priorities.slice(0,3).map(item=><li key={item.skill}>
    <strong>{item.skill}</strong> <span>{item.requirement==='required'?'Required':'Preferred'}</span>
    <p>{item.task}</p>
  </li>)}</ul>
  return <p className="muted">{match.evidence.length
    ? 'Practise explaining how you used the listed skills. A short example from a project is a good start.'
    : 'Nexora found no skills to compare in this listing. A study plan can still suggest general practice for the role.'}</p>
}
export function Busy({busy,children}:{busy:boolean;children:ReactNode}) {
  return <>{busy&&<LoaderCircle size={16} className="spin"/>}{children}</>
}
