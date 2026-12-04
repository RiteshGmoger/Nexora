import { ArrowRight, ArrowUpRight, Bookmark, Check, Compass, FileText, Map, Sparkles } from 'lucide-react'
import { Link } from 'react-router'
import { type Application, type Job, type ProfileRecord, type Roadmap, useData } from '@/api'
import { ActionLink, Empty, JobRow, SectionTitle, Surface, Wait } from '@/components/shared'
import { Badge } from '@/components/ui/badge'
import { useAccount } from '@/components/workspace'

export function Overview() {
  const {user} = useAccount()
  const profile = useData<ProfileRecord>('/profile')
  const jobs = useData<Job[]>('/jobs'+(user.demo?'?scope=demo':''))
  const plans = useData<Roadmap[]>('/roadmaps')
  const applications = useData<Application[]>('/applications')
  const data = profile.data?.data
  const tasks = plans.data?.[0]?.tasks || []
  const done = tasks.filter(task=>task.done).length
  const next = !profile.data?.onboarding_done?['Complete your profile','profile','Add your education and interests to personalize your recommendations.']:
    !data?.target?['Explore career paths','career','Tell Nexora what you enjoy, then compare roles and their requirements.']:
    !tasks.length?['Build a roadmap','roadmap','Turn your target role into weekly practice.']:
    ['Continue your roadmap','roadmap','Pick up your next practice task and record what you learn.']
  const shortcuts = [
    {icon:FileText,label:'Profile & resume',info:data?.skills.length?data.skills.length+' skills in your profile':'Add education or skills',route:'profile',tone:'purple'},
    {icon:Compass,label:'Career discovery',info:data?.target?'Revisit your target role':'Compare career paths',route:'career',tone:'mint'},
    {icon:Bookmark,label:'Applications',info:applications.data?applications.data.length+' tracked opportunities':'Track your next step',route:'applications',tone:'peach'},
  ]
  return <div className="stack dashboard">
    <div className="dashboard-intro"><span className="section-kicker"><span/> STUDENT WORKSPACE</span><h1>Welcome, {user.name.split(' ')[0]}.</h1><p>Find opportunities, see where you stand, and keep your preparation moving.</p></div>
    <Wait loading={profile.loading} error={profile.error} retry={profile.reload}>{profile.data&&<div className="overview-top">
      <Surface className="next-panel"><div className="next-content"><Badge variant="outline"><Sparkles size={13}/> NEXT STEP</Badge><h2>{next[0]}</h2><p>{next[2]}</p><ActionLink to={'/workspace/'+next[1]}>{next[0]} <ArrowRight size={15}/></ActionLink></div><div className="next-art" aria-hidden="true"><i/><i/><i/><Sparkles size={36}/></div></Surface>
      <Surface className="progress-panel"><div className="progress-head"><span className="feature-icon purple"><Map size={18}/></span><Badge variant="outline">Preparation</Badge></div><h2>Roadmap progress</h2>
        {tasks.length?<><div className="progress-value">{done}<small> / {tasks.length} tasks</small></div><progress value={done} max={tasks.length} aria-label="Roadmap completion"/><Link to="/workspace/roadmap">View roadmap <ArrowRight size={14}/></Link></>:<><p className="muted">Your first roadmap starts with a target role.</p><Link to="/workspace/roadmap">Create a roadmap <ArrowRight size={14}/></Link></>}
      </Surface></div>}</Wait>
    <div className="shortcut-grid">{shortcuts.map(({icon:Icon,label,info,route,tone})=><Link key={route} to={'/workspace/'+route} className="shortcut"><span className={'feature-icon '+tone}><Icon size={18}/></span><span><strong>{label}</strong><small>{info}</small></span><ArrowUpRight size={15}/></Link>)}</div>
    <section className="stack"><SectionTitle title={user.demo?'Explore demo opportunities':'Recent opportunities'} action={<Link className="text-link" to="/workspace/opportunities">Browse all <ArrowRight size={15}/></Link>}/>
      <Wait loading={jobs.loading} error={jobs.error} retry={jobs.reload}>{jobs.data&&(jobs.data.length?<Surface className="rows">{jobs.data.slice(0,4).map(job=><JobRow key={job.id} job={job}/>)}</Surface>:<Empty title="No opportunities in your catalogue yet" action={<ActionLink to="/workspace/opportunities">Open job search</ActionLink>}>Refresh supported public sources from the opportunities page.</Empty>)}</Wait>
    </section>
    {applications.data?.some(x=>x.needs_attention)&&<Surface className="reminder"><Check size={17}/><span>You have application reminders due today.</span><Link to="/workspace/applications">Review</Link></Surface>}
  </div>
}
