import { ArrowLeft, ArrowRight, ArrowUpRight, Bookmark, BriefcaseBusiness, Check, RefreshCw, Search, Target } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router'
import { type Application, type Job, type JobPage, type Match, humanDate, send, useAction, useData } from '@/api'
import { ActionLink, Busy, Empty, Feedback, JobRow, ListingMark, MatchView, PageTitle, PracticePreview, SectionTitle, Surface, Wait } from '@/components/shared'
import { useAccount } from '@/components/workspace'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { DropdownMenu, MenuLink } from '@/components/ui/dropdown-menu'

type Source = {id:string;label:string;url:string;last_success:string|null;error:string|null}
export function Opportunities() {
  const {user}=useAccount()
  const [query,setQuery]=useState('')
  const [search,setSearch]=useState('')
  const [employment,setEmployment]=useState('')
  const [workplace,setWorkplace]=useState('')
  const [category,setCategory]=useState('')
  const [order,setOrder]=useState('recent')
  const [scope,setScope]=useState(user.demo?'demo':'all')
  const [closed,setClosed]=useState(false)
  const action=useAction()
  const source=useData<Source[]>('/sources')
  const [pagination,setPagination]=useState({key:'',offset:0})
  const filters=new URLSearchParams({q:search,employment,workplace,category,order,scope,show_closed:String(closed),page_size:'30'}).toString()
  const offset=pagination.key===filters?pagination.offset:0
  const jobs=useData<JobPage<Job>>('/jobs?'+filters+'&offset='+offset)
  useEffect(()=>{const timer=setTimeout(()=>setSearch(query),240);return ()=>clearTimeout(timer)},[query])
  const move=(next:number)=>setPagination({key:filters,offset:next})
  function refresh() {
    void action.run(async()=>{
      const result=await send<{source:string;count:number;error:string|null}[]>('/sources/refresh','POST')
      move(0); source.reload(); jobs.reload()
      if (!result.length) throw new Error('No public boards are configured.')
      if(result.every(item=>item.error)) throw new Error('The configured feeds could not be reached. Previously imported listings are still available.')
    },'Public feeds checked.')
  }
  return <div className="stack"><PageTitle title="Find jobs" description="Explore jobs by role, employer and work arrangement. Open live listings at their original source." action={!user.demo&&<Button variant="outline" onClick={refresh} disabled={action.busy}><Busy busy={action.busy}>{!action.busy&&<RefreshCw size={16}/>} Refresh public feeds</Busy></Button>}/>
    <Feedback error={action.error} message={action.message}/>
    <Surface className="search-panel"><form role="search" onSubmit={event=>{event.preventDefault();setSearch(query)}}>
      <label className="search-field"><Search size={17}/><span className="sr-only">Search opportunities</span><Input value={query} onChange={event=>setQuery(event.target.value)} placeholder="Search titles, companies or locations…"/></label>
      <div className="filter-grid"><label><span id="employment-filter-label">Employment</span><select aria-labelledby="employment-filter-label" value={employment} onChange={event=>setEmployment(event.target.value)}><option value="">Any type</option>{['Internship','Full-time','Part-time','Contract','Temporary','Per diem','Volunteer','Other'].map(type=><option key={type}>{type}</option>)}</select></label>
        <label>Work arrangement<select value={workplace} onChange={event=>setWorkplace(event.target.value)}><option value="">Any arrangement</option><option>Remote</option><option>Hybrid</option><option>On-site</option></select></label>
        <label>Category<Input value={category} onChange={event=>setCategory(event.target.value)} placeholder="Any category"/></label>
        <label>Sort by<select value={order} onChange={event=>setOrder(event.target.value)}><option value="recent">Recently seen in feed</option><option value="match">Best profile match</option><option value="title">Job title</option></select></label>
      </div><div className="filter-footer"><label>Listing view<select value={scope} onChange={event=>setScope(event.target.value)}><option value="all">All opportunities</option><option value="saved">Saved opportunities</option>{user.demo&&<><option value="demo">Synthetic demo listings</option><option value="live">Published employer listings</option></>}</select></label><label className="check-label"><input type="checkbox" checked={closed} onChange={event=>setClosed(event.target.checked)}/> Include closed listings</label></div>
    </form></Surface>
    {source.data?.length? <details className="details source-details"><summary>Public job sources</summary>{source.data.map(item=><p key={item.id}><a href={item.url} target="_blank" rel="noreferrer">{item.label} <ArrowUpRight size={13}/></a> · {item.error||('Last checked '+humanDate(item.last_success))}</p>)}</details>:null}
    <Wait loading={jobs.loading} error={jobs.error} retry={jobs.reload}>{jobs.data&&<section className="stack"><SectionTitle title={jobs.data.total.toLocaleString('en-IN')+(jobs.data.total===1?' listing':' listings')}/>
      {jobs.data.items.length?<><Surface className="rows">{jobs.data.items.map(job=><JobRow key={job.id} job={job}/>)}</Surface>
        {(offset>0||jobs.data.next!==null)&&<nav className="job-pagination" aria-label="Job pages">
          <Button variant="outline" disabled={!offset||jobs.loading} onClick={()=>move(Math.max(0,offset-30))}>Previous page</Button>
          <span>{offset+1}–{offset+jobs.data.items.length} of {jobs.data.total.toLocaleString('en-IN')}</span>
          <Button variant="outline" disabled={jobs.data.next===null||jobs.loading} onClick={()=>{if(jobs.data?.next!=null)move(jobs.data.next)}}>Next page</Button>
        </nav>}</>:<Empty title={search||employment||workplace||category?'No opportunities match these filters':'No listings in this view'} action={search||employment||workplace||category?<Button variant="outline" onClick={()=>{setSearch('');setQuery('');setEmployment('');setWorkplace('');setCategory('')}}>Clear filters</Button>:undefined}>{scope==='saved'?'Save a listing from its detail page.':user.demo?'Explore the synthetic catalogue or try another listing view.':'Refresh the configured feeds to import public listings.'}</Empty>}</section>}</Wait>
  </div>
}
export function JobDetail() {
  const {id}=useParams()
  return <JobDetailContent key={id} id={id??''}/>
}
function JobDetailContent({id}:{id:string}) {
  const {chatPath}=useAccount()
  const job=useData<Job>('/jobs/'+id)
  const apps=useData<Application[]>('/applications')
  const [match,setMatch]=useState<Match|null>(null)
  const action=useAction()
  const check=useAction()
  const listing=job.data
  const tracked=apps.data?.find(item=>item.opportunity_id===id)
  return <div className="stack"><Link to="/workspace/opportunities" className="back-link"><ArrowLeft size={15}/> Find jobs</Link>
    <Wait loading={job.loading} error={job.error} retry={job.reload}>{listing&&<>
      <Surface className="job-detail-hero"><ListingMark company={listing.company}/><PageTitle title={listing.title} description={listing.company+' · '+(listing.location||'Location not specified')}/>
        <div className="tag-row">{listing.demo&&<Badge variant="outline">Synthetic demo listing</Badge>}<Badge variant="secondary">{listing.employment||'Employment not specified'}</Badge><Badge variant="outline">{listing.status}</Badge></div>
        <div className="actions">
          {(listing.apply_url||listing.url)&&listing.status==='active'&&<Button render={<a href={listing.apply_url||listing.url||undefined} target="_blank" rel="noreferrer">Open original application <ArrowUpRight size={16}/></a>}/>}
          {tracked?<ActionLink quiet to={'/workspace/applications?job='+listing.id}><Check size={16}/> {tracked.status} · View tracker</ActionLink>:<Button variant="outline" disabled={action.busy||apps.loading} onClick={()=>void action.run(async()=>{await send('/applications/'+id,'PUT',{});apps.reload()},'Opportunity saved.')}><Bookmark size={16}/> Save opportunity</Button>}
        </div><Feedback error={action.error} message={action.message}/>
      </Surface>
      <Surface><SectionTitle title="Can I apply?" action={<Button variant="outline" disabled={check.busy}
        onClick={()=>void check.run(async()=>setMatch(await send<Match>('/jobs/'+id+'/match','POST')))}>
        <Busy busy={check.busy}>{!check.busy&&<Target size={16}/>} {match?'Recheck match':'Check my match'}</Busy>
      </Button>}/>
        <Feedback error={check.error}/>
        {match?<MatchView value={match} sectioned/>:<p className="muted">Compare the employer’s listed requirements with your profile.</p>}
      </Surface>
      <Surface><SectionTitle title="Get ready for this job"/>
        {match&&<PracticePreview match={match}/>}
        <div className="actions">
          <ActionLink to={'/workspace/roadmap?job='+listing.id}>Make a study plan <ArrowRight size={15}/></ActionLink>
          <DropdownMenu align="start" trigger={<Button variant="outline">Ask Nexora</Button>}>
            <MenuLink to={chatPath} state={{draft:'Can I apply for this job?',jobId:listing.id,focus:'job'}}>Can I apply?</MenuLink>
            <MenuLink to={chatPath} state={{draft:'Start a mock interview for this job.',jobId:listing.id,focus:'interview'}}>Mock interview</MenuLink>
            <MenuLink to={chatPath} state={{draft:'Find public interview experiences for this job.',jobId:listing.id,focus:'interview_sources'}}>Find interview experiences</MenuLink>
            <MenuLink to={chatPath} state={{draft:'Improve my resume for this job.',jobId:listing.id,focus:'resume'}}>Improve my resume</MenuLink>
          </DropdownMenu>
          {match&&<Link className="text-link" to={'/workspace/gaps?job='+listing.id}>See all skill gaps <ArrowRight size={15}/></Link>}
        </div>
      </Surface>
      <div className="content-split"><Surface><SectionTitle title="About the role"/><p className="job-description">{listing.description||'Not specified'}</p>
        <SectionTitle title="Listed skills"/><div className="tag-row">{[...(listing.requirements.required||[]),...(listing.requirements.preferred||[])].map(item=><Badge key={item} variant="outline">{item}</Badge>)}</div>{!(listing.requirements.required?.length||listing.requirements.preferred?.length)&&<p className="muted">Not specified</p>}
      </Surface><Surface><SectionTitle title="Listing details"/><dl className="metadata">{[
        ['Employer',listing.company],['Source',listing.source],['Last seen in feed',humanDate(listing.verified_at)],['Published',humanDate(listing.published)],['Deadline',humanDate(listing.deadline)],['Salary or stipend',listing.salary||'Not specified'],['Work arrangement',listing.workplace||'Not specified'],['Eligible degrees',listing.requirements.degrees?.join(', ')||'Not specified'],['Graduation years',listing.requirements.years?.join(', ')||'Not specified'],['Experience expected',listing.requirements.experience_years==null?'Not specified':listing.requirements.experience_years+' years'],
      ].map(([label,value])=><div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl>{listing.source_error&&<Feedback error={listing.source_error}/>}
        {listing.source_url&&<a className="text-link" href={listing.source_url} target="_blank" rel="noreferrer">Open publishing source <ArrowUpRight size={14}/></a>}
      </Surface></div>
    </>}</Wait>
  </div>
}
