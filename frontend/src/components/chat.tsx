import { ArrowDown, ArrowRight, ArrowUp, ArrowUpRight, Bookmark, BriefcaseBusiness, Check, ChevronLeft, ChevronDown, FileUp, KeyRound, Paperclip, Plus, Target, Mic, MessageCircle, MoreHorizontal, Settings2, Square, SquarePen, Trash2, X, PanelRightOpen, List } from 'lucide-react'
import { Dialog } from '@base-ui/react/dialog'
import { useEffect, useRef, useState, type FormEvent, type ReactNode } from 'react'
import { Link, useLocation, useNavigate } from 'react-router'
import { api, chatQuery, ChatError, errorText, humanDate, send, streamChat, useAction, useData, type ChatConnection, type ChatJob, type ChatMessage, type ChatPending, type Job, type ChatResults, type ChatSession, type ChatThread, type Focus, type ProfileRecord, type Resume } from '@/api'
import { useAccount } from './workspace'
import { ChatDocument } from './chat-document'
import { StudentSetup } from './student-setup'
import { DropdownMenu, MenuAction, MenuLink } from './ui/dropdown-menu'
import { ActionLink, Brand, Busy, Feedback, MatchView } from './shared'
import { Button } from './ui/button'
import { Input } from './ui/input'

const prompts = [
  {title:'Find an internship', sample:'Find software engineering internships in Bengaluru.', icon:BriefcaseBusiness},
  {title:'Explore careers', sample:'I don’t know which career to choose. Help me explore.', icon:MessageCircle},
  {title:'Practise an interview', sample:'Start a mock interview for a software internship.', icon:Mic},
]
export function StudentTools({onSignOut,busy}:{onSignOut:()=>void;busy:boolean}) {
  return <DropdownMenu trigger={<Button variant="ghost" size="sm" aria-label="Account and tools"><MoreHorizontal size={20}/></Button>}>
    <MenuLink to="/workspace/profile">My profile and files</MenuLink>
    <MenuLink to="/workspace/overview">Overview</MenuLink>
    <MenuLink to="/workspace/career">Explore careers</MenuLink>
    <MenuLink to="/workspace/gaps">Check my skills</MenuLink>
    <MenuLink to="/workspace/settings">Settings</MenuLink>
    <MenuAction onClick={onSignOut} disabled={busy}>Sign out</MenuAction>
  </DropdownMenu>
}

export function GuestChat() {
  return <main className="guest-chat">
    <header className="chat-site-header"><Brand/><div className="actions"><Link className="guest-showcase" to="/showcase">Showcase</Link><ActionLink to="/login" quiet>Sign in</ActionLink><ActionLink to="/signup">Create account</ActionLink></div></header>
    <section className="guest-center">
      <Welcome/>
      <div className="guest-form"><span>Ask about jobs, careers or your resume</span><ActionLink to="/login">Sign in to chat <ArrowRight size={16}/></ActionLink></div>
      <div className="guest-links"><Link to="/signup">Create a student account</Link><Link to="/demo">Try a demo</Link></div>
    </section>
  </main>
}

function Welcome({name}:{name?:string}) {
  return <div className="chat-welcome"><span className="chat-welcome-icon" aria-hidden="true"><MessageCircle size={25}/></span><h1>{name?'Hi '+name+'. How can I help?':'Your next step starts here.'}</h1><p>Find jobs and internships, explore careers, or get help preparing for an interview.</p></div>
}

export function DeepSeekSettings({connection,onChange,initialOpen=false}:{connection:ChatConnection|null;onChange:(value:ChatConnection)=>void;initialOpen?:boolean}) {
  const [editing,setEditing]=useState(initialOpen)
  const [provider,setProvider]=useState<"deepseek"|"agentrouter">(connection?.provider||"deepseek")
  const [model,setModel]=useState('')
  const [route,setRoute]=useState<"claude"|"messages"|"openai">(connection?.route??"claude")
  const action=useAction()
  const connected=!!connection?.connected
  if (connected&&!editing) return <div className="ai-connected"><span title={(connection?.provider==='agentrouter'?'AgentRouter':'DeepSeek')+' · '+connection?.model}><i/> AI Connected</span><Button variant="ghost" size="icon" aria-label="Change AI key" title="Change AI key" onClick={()=>{setProvider(connection?.provider||"deepseek");setRoute(connection?.route??"claude");setModel(connection?.provider==="agentrouter"?connection.model:"");setEditing(true)}}><Settings2 size={17}/></Button></div>
  return <section className="ai-setup" aria-label="DeepSeek connection">
    <div className="ai-copy"><span className="setup-icon"><KeyRound size={19}/></span><div><h2>{connected?'Change AI key':'Connect your AI'}</h2><p>{connected?'Enter a new key or disconnect this account.':'Enter your API key to connect.'}</p></div></div>
    <form onSubmit={(event:FormEvent<HTMLFormElement>)=>{
      event.preventDefault()
      const form=event.currentTarget
      const key=String(new FormData(form).get('key')??'').trim()
      void action.run(async()=>{const next=await send<ChatConnection>('/chat/connection','PUT',{key,provider,model:provider==="agentrouter"?model||(route==="claude"?"deepseek-v4.1-flash":undefined):undefined,route}); form.reset();onChange(next);setEditing(false)})
    }}>
      <label className="sr-only" htmlFor="ai-provider">AI provider</label>
      <select id="ai-provider" className="provider-choice" value={provider} onChange={event=>setProvider(event.target.value==="agentrouter"?"agentrouter":"deepseek")} disabled={action.busy}>
        <option value="deepseek">DeepSeek</option><option value="agentrouter">AgentRouter</option>
      </select>
      {provider==="agentrouter"&&<><label className="sr-only" htmlFor="router-model">AgentRouter model</label>
        <select id="router-model" className="provider-choice" value={model} onChange={event=>setModel(event.target.value)} disabled={action.busy}>
          <option value="">{route==="claude"?"Roamies model (V4.1 Flash)":"Default model"}</option><option value="deepseek-v4-flash">DeepSeek V4 Flash</option><option value="deepseek-v4.1-flash">DeepSeek V4.1 Flash</option>
        </select></>}
      {provider==="agentrouter"&&<><label className="sr-only" htmlFor="router-route">AgentRouter connection mode</label>
        <select id="router-route" className="provider-choice" value={route} onChange={event=>setRoute(event.target.value==="openai"?"openai":event.target.value==="messages"?"messages":"claude")} disabled={action.busy}>
          <option value="claude">Claude Code (Roamies)</option><option value="messages">Anthropic Messages</option><option value="openai">OpenAI compatible</option>
        </select></>}
      <label className="sr-only" htmlFor="deepseek-key">{provider==='agentrouter'?'AgentRouter API key':'DeepSeek API key'}</label>
      <Input id="deepseek-key" name="key" placeholder={provider==='agentrouter'?'Paste your AgentRouter API key':'Paste your DeepSeek API key'} type="password" autoComplete="off" autoCapitalize="off" minLength={10} maxLength={256} required/>
      <Button type="submit" disabled={action.busy}><Busy busy={action.busy}>Connect</Busy></Button>
      {editing&&<Button variant="outline" type="button" onClick={()=>setEditing(false)}>Cancel</Button>}
      {connected&&<Button variant="ghost" type="button" disabled={action.busy}
        onClick={()=>void action.run(async()=>{onChange(await send<ChatConnection>('/chat/connection','DELETE'));setEditing(false)})}>Remove key</Button>}
    </form>
    <div className="ai-meta"><a href={provider==='agentrouter'?'https://agentrouter.org/':'https://platform.deepseek.com/api_keys'} target="_blank" rel="noreferrer">Get an API key <ArrowUpRight size={13}/></a><span>Chat shares relevant details with {provider==='agentrouter'?'AgentRouter, which runs DeepSeek':'DeepSeek'}.</span></div>
    <Feedback error={action.error}/>
  </section>
}

function Reply({message,onAttach}:{message:ChatMessage;onAttach?:(kind:"resume"|"certificate")=>void}) {
  const sources=(message.sources??[]).filter(source=>source.url.startsWith('https://')||/^\/workspace\//.test(source.url))
  return <article className={'chat-message '+message.role}><div className="chat-speaker">{message.role==='assistant'?<><MessageCircle size={16}/> Nexora</>:<>You</>}</div>
    {message.search&&<div className="chat-search-flow" aria-label={`${message.search.checked} listings checked and ${message.search.matched} matches`}>
      <span><strong>{message.search.checked.toLocaleString('en-IN')}</strong> checked</span><ArrowRight size={15} aria-hidden="true"/>
      <span><strong>{message.search.matched.toLocaleString('en-IN')}</strong> matched</span>
    </div>}
    <p>{message.content}</p>
    {message.attachment&&onAttach&&<Button variant="outline" type="button" className="reply-attachment" onClick={()=>onAttach(message.attachment!)}><Paperclip size={15}/>Attach {message.attachment}</Button>}
    {sources.filter(source=>source.kind!=='Employer feed').map(source=><div className="chat-source reply-source" key={source.url}>
      {source.url.startsWith('/')?<Link to={source.url}>{source.title} <ArrowRight size={14}/></Link>:
        <a href={source.url} target="_blank" rel="noreferrer">{source.title} <ArrowUpRight size={14}/></a>}
      {source.kind!=='Nexora'&&<small>{source.kind}{source.date?' · '+humanDate(source.date):''}</small>}
    </div>)}
    {!!(message.checks?.length||message.assumptions?.length||sources.some(source=>source.kind==='Employer feed'))&&<details className="chat-checks">
      <summary>What I checked</summary>
      {(message.checks??[]).map(item=><div key={item}>{item}</div>)}
      {(message.assumptions??[]).map(item=><div key={item}>Assumed {item}</div>)}
      {sources.filter(source=>source.kind==='Employer feed').map(source=><div className="chat-source" key={source.url}><a href={source.url} target="_blank" rel="noreferrer">{source.title} <ArrowUpRight size={13}/></a></div>)}
    </details>}
  </article>
}

function JobActions({card,onSave}:{card:ChatJob;onSave:()=>void}) {
  const {job}=card
  const apply=job.apply_url||job.url
  return <div className="job-chat-actions">
    <Button size="sm" variant="outline" onClick={onSave} disabled={card.saved}>{card.saved?<Check size={15}/>:<Bookmark size={15}/>} {card.saved?'Saved':'Save job'}</Button>
    {apply&&job.status==='active'&&<Button size="sm" render={<a href={apply} target="_blank" rel="noreferrer">Apply on company website <ArrowUpRight size={15}/></a>}/>}
  </div>
}

function JobSummary({card,full=false}:{card:ChatJob;full?:boolean}) {
  const {job,match}=card
  const facts=[['Graduation year',job.requirements.years?.join(', ')],['Salary or stipend',job.salary],
    ['Apply by',job.deadline?humanDate(job.deadline):null],['Required skills',job.requirements.required?.join(', ')]]
    .filter(([,value])=>full||value)
  return <>{facts.length>0&&<dl className="chat-job-facts">{facts.map(([label,value])=><div key={label}><dt>{label}</dt><dd>{value||'Not listed'}</dd></div>)}</dl>}
  <p className="chat-job-match"><strong>{match.eligibility==='Requirements unmet'?'Some listed requirements are unmet':match.eligibility==='Needs verification'?'Eligibility needs a closer look':match.eligibility}</strong>
    {full&&match.reasons[0]&&<> · {match.reasons[0]}</>}</p>
  <p className="chat-job-source">{job.demo?'Demo listing':job.source} · {job.verified_at?'Feed checked '+humanDate(job.verified_at):'Check date unavailable'}</p></>
}

function JobDetails({card,onClose,onSave,onAsk,onChecked}:{card:ChatJob;onClose:()=>void;onSave:()=>void;onAsk:(text?:string,focus?:Focus)=>void;onChecked:(job:Job)=>void}) {
  const check=useAction()
  const {job,match}=card
  return <div className="chat-job-details">
    <Button variant="ghost" onClick={onClose}><ChevronLeft size={16}/> Back to jobs</Button>
    <header><h2>{job.title}</h2><p>{job.company} · {job.location||'Location not listed'}</p></header>
    <JobSummary card={card} full/>
    {!job.demo&&(job.apply_url||job.url)&&<div className="actions">
      <Button variant="outline" disabled={check.busy} onClick={()=>void check.run(async()=>onChecked(await send<Job>('/jobs/'+job.id+'/check-link','POST')))}>
        <Busy busy={check.busy}>Check application link</Busy>
      </Button>
      <small>{job.link_status==='confirmed'?'Application page confirmed':job.link_status==='not_found'?'Page returned not found':job.link_checked_at?'Page could not be verified':'Application page not checked'}{job.link_checked_at?' · '+humanDate(job.link_checked_at):''}</small>
      <Feedback error={check.error}/>
    </div>}
    <JobActions card={card} onSave={onSave}/>
    <section><h3>Can I apply?</h3><MatchView value={match} sectioned/></section>
    <section><h3>Get ready for this job</h3>
      {match.evidence.some(item=>item.state!=='Demonstrated'&&item.requirement==='required')?<p>Start with the required skills missing from your profile or needing a stronger example. Add a project that shows how you used each skill.</p>:<p>Read the full listing and prepare a clear example of relevant work.</p>}
      <DropdownMenu align="start" trigger={<Button variant="outline"><MessageCircle size={15}/> Ask Nexora <ChevronDown size={15}/></Button>}>
        <MenuAction onClick={()=>onAsk('Am I eligible for this job?', 'job')}>Can I apply?</MenuAction>
        <MenuAction onClick={()=>onAsk('Which skills should I learn for this job?', 'skills')}>Skills to learn</MenuAction>
        <MenuAction onClick={()=>onAsk('Make a study plan for this job.', 'plan')}>Make a study plan</MenuAction>
        <MenuAction onClick={()=>onAsk('Improve my resume for this job.', 'resume')}>Improve my resume</MenuAction>
        <MenuAction onClick={()=>onAsk('Start a mock interview for this job.', 'interview')}>Start mock interview</MenuAction>
        <MenuAction onClick={()=>onAsk('Find public interview experiences for this job and help me practise.', 'interview_sources')}>Find interview experiences</MenuAction>
        <MenuAction onClick={()=>onAsk('Find stretch jobs I could work towards.', 'stretch')}>Find jobs to work toward</MenuAction>
      </DropdownMenu>
    </section>
    <section><h3>About the role</h3><p className="job-description">{job.description||'No description was provided.'}</p></section>
    <div className="actions">{card.careers_url&&<Button variant="outline" render={<a href={card.careers_url} target="_blank" rel="noreferrer">Company careers page <ArrowUpRight size={15}/></a>}/>}
      {job.url&&job.apply_url&&job.url!==job.apply_url&&<Button variant="outline" render={<a href={job.url} target="_blank" rel="noreferrer">Original job listing <ArrowUpRight size={15}/></a>}/>}
      {job.source_url&&<Button variant="outline" render={<a href={job.source_url} target="_blank" rel="noreferrer">Employer job feed <ArrowUpRight size={15}/></a>}/>}</div>
  </div>
}

export function CareerChat() {
  const {user}=useAccount()
  const navigate=useNavigate()
  const location=useLocation()
  const thread=new URLSearchParams(location.search).get('thread')
  const account=useData<ChatConnection>('/chat/connection')
  const profile=useData<ProfileRecord>('/profile')
  const threads=useData<ChatThread[]>('/chat/threads')
  const [savedProfile,setSavedProfile]=useState<ProfileRecord|null>(null)
  const [connection,setConnection]=useState<ChatConnection|null>(null)
  const [reset,setReset]=useState(0)
  const [loadedThread,setLoadedThread]=useState<string|null>(null)
  const [deleteTarget,setDeleteTarget]=useState<ChatThread|null>(null)
  const action=useAction()
  const currentProfile=savedProfile??profile.data
  const activeConnection=connection??account.data
  const selectedThread=thread??loadedThread
  const showSetup=!!currentProfile&&!currentProfile.onboarding_done&&!user.demo
  function openThread(id:string|null,replace=false) {
    navigate('/workspace'+chatQuery(id),{replace})
  }
  function newThread() {
    void action.run(async()=>{
      const row=await send<ChatThread>('/chat/threads','POST')
      openThread(row.id);threads.reload()
    })
  }
  function removeThread(target:ChatThread) {
    void action.run(async()=>{
      await send('/chat/threads/'+target.id,'DELETE')
      if(target.id===selectedThread){
        setLoadedThread(null)
        openThread(threads.data?.find(row=>row.id!==target.id)?.id??null,true)
        setReset(value=>value+1)
      }
      setDeleteTarget(null);threads.reload()
    })
  }
  const failure=account.error||profile.error
  if(failure)return <main className="setup-page"><Feedback error={failure}/><Button variant="outline" onClick={()=>{account.reload();profile.reload()}}>Try again</Button></main>
  if(!currentProfile||(!activeConnection&&account.loading))return <div className="setup-page" role="status">Loading your account…</div>
  if(showSetup)return <StudentSetup connection={activeConnection} onConnection={setConnection} profile={currentProfile} onSaved={setSavedProfile}/>
  return <>
    <ChatConversation key={(thread??'recent')+':'+reset} thread={thread} connection={activeConnection} onConnection={setConnection} onSaved={value=>{setSavedProfile(value);profile.reload()}} profile={currentProfile}
      onThreadLoaded={setLoadedThread} onReply={()=>threads.reload()} controls={<div className="thread-controls">
        <Button variant="ghost" size="sm" onClick={newThread} disabled={action.busy}><SquarePen size={17}/> New chat</Button>
        <DropdownMenu align="start" trigger={<Button variant="ghost" size="sm" aria-label="Chat history"><List size={17}/> History <ChevronDown size={14}/></Button>}>
          {threads.error?<MenuAction onClick={threads.reload}>Reload chat history</MenuAction>:
            threads.data?.length?threads.data.map(row=><MenuAction key={row.id} onClick={()=>openThread(row.id)}>{row.id===selectedThread&&<Check size={15}/>}<span className="thread-name">{row.title}</span></MenuAction>):
              <MenuAction disabled onClick={()=>{}}>{threads.loading?'Loading chats…':'No chats yet'}</MenuAction>}
          {selectedThread&&<MenuAction danger onClick={()=>setDeleteTarget(threads.data?.find(row=>row.id===selectedThread)??{id:selectedThread,title:'This chat',updated_at:''})}><Trash2 size={15}/> Delete chat</MenuAction>}
        </DropdownMenu>
      </div>} threadError={action.error} onLatest={()=>openThread(null,true)}/>
    <Dialog.Root open={!!deleteTarget} onOpenChange={open=>{if(!open&&!action.busy)setDeleteTarget(null)}}>
      <Dialog.Portal><Dialog.Backdrop className="chat-dialog-backdrop"/><Dialog.Popup className="chat-dialog">
        <Dialog.Title>Delete chat?</Dialog.Title>
        <Dialog.Description>This will permanently delete “{deleteTarget?.title}”.</Dialog.Description>
        <Feedback error={action.error}/>
        <div className="actions"><Dialog.Close render={<Button variant="outline" disabled={action.busy}>Cancel</Button>}/><Button variant="destructive" disabled={action.busy} onClick={()=>{if(deleteTarget)removeThread(deleteTarget)}}>Delete chat</Button></div>
      </Dialog.Popup></Dialog.Portal>
    </Dialog.Root>
  </>
}

function ChatConversation({thread,connection,onConnection,onSaved,profile,onThreadLoaded,onReply,controls,threadError,onLatest}:{thread:string|null;connection:ChatConnection|null;onConnection:(value:ChatConnection)=>void;onSaved:(value:ProfileRecord)=>void;profile:ProfileRecord;onThreadLoaded:(id:string|null)=>void;onReply:()=>void;controls:ReactNode;threadError:string;onLatest:()=>void}) {
  const {user}=useAccount()
  const navigate=useNavigate()
  const location=useLocation()
  const initial=useData<ChatSession>('/chat'+chatQuery(thread))
  const threadId=useRef(thread)
  const [messages,setMessages]=useState<ChatMessage[]>([])
  const [results,setResults]=useState<ChatResults|null>(null)
  const [showJobs,setShowJobs]=useState(false)
  const [selected,setSelected]=useState<string|null>(null)
  const [detail,setDetail]=useState<ChatJob|null>(null)
  const [pending,setPending]=useState<ChatPending|null>(null)
  const [document,setDocument]=useState<Resume|null>(null)
  const [documentKind,setDocumentKind]=useState<'resume'|'certificate'>('resume')
  const [uploadMenu,setUploadMenu]=useState(false)
  const [localNote,setLocalNote]=useState('')
  const [focus,setFocus]=useState<Focus|undefined>()
  const fileKind=useRef<'resume'|'certificate'>('resume')
  const [mobile,setMobile]=useState<'chat'|'jobs'>('chat')
  const [text,setText]=useState('')
  const [live,setLive]=useState('')
  const [label,setLabel]=useState('')
  const [problem,setProblem]=useState('')
  const [busy,setBusy]=useState(false)
  const [keyFailed,setKeyFailed]=useState(false)
  const controller=useRef<AbortController|null>(null)
  const upload=useAction()
  const actions=useAction()
  const fileInput=useRef<HTMLInputElement>(null)
  const composer=useRef<HTMLTextAreaElement>(null)
  const conversation=useRef<HTMLDivElement>(null)
  const followReply=useRef(true)
  const resultsPanel=useRef<HTMLDivElement>(null)
  const moreJobs=useRef<HTMLDivElement>(null)
  const loadingPage=useRef(false)
  const error=problem||upload.error||actions.error||initial.error||threadError

  useEffect(()=>{
    if (!initial.data) return
    threadId.current=initial.data.id
    onThreadLoaded(initial.data.id)
    setShowJobs(initial.data.searched)
    setMessages(initial.data.messages);setResults(initial.data.searched?initial.data.results:null);setSelected(initial.data.selected);setPending(initial.data.pending??null)
  },[initial.data,onThreadLoaded])
  useEffect(()=>{
    const state=location.state as {draft?:string;jobId?:string;focus?:Focus;reviewId?:string}|null
    if(!initial.data||!state)return
    if(state.draft){setText(state.draft);setSelected(state.jobId??null);setFocus(state.focus);setShowJobs(false);composer.current?.focus()}
    if(state.reviewId)void api<Resume[]>('/resumes').then(rows=>{
      const row=rows.find(item=>item.id===state.reviewId&&item.status!=='failed')
      if(row) {setDocument(row);setShowJobs(false)}
      else setProblem('This document is unavailable.')
    }).catch(failure=>setProblem(errorText(failure)))
    navigate('/workspace'+location.search,{replace:true,state:null})
  },[initial.data,location.state,location.search,navigate])
  useEffect(()=>{
    const pane=conversation.current
    if(pane&&followReply.current) pane.scrollTop=pane.scrollHeight
  },[messages,live,label,mobile,document,localNote])
  useEffect(()=>()=>controller.current?.abort(),[])

  function chooseFile(kind:'resume'|'certificate') {
    fileKind.current=kind
    setDocumentKind(kind);setUploadMenu(false);fileInput.current?.click()
  }
  function uploadDocument(file:File) {
    const kind=fileKind.current
    void upload.run(async()=>{
      setProblem('');setMobile('chat');setShowJobs(false);setLocalNote('')
      const form=new FormData();form.append('file',file)
      const row=await api<Resume>('/resumes?kind='+kind,{method:'POST',body:form})
      if(row.status==='failed') throw new Error(row.error||'The document could not be read.')
      setDocument(row)
      requestAnimationFrame(()=>conversation.current?.scrollTo({top:conversation.current.scrollHeight}))
    })
  }
  function ask(card:ChatJob,prompt='',nextFocus?:Focus) {
    setSelected(card.job.id);setText(prompt);setFocus(nextFocus);setMobile('chat');setShowJobs(false);requestAnimationFrame(()=>composer.current?.focus())
  }
  function save(card:ChatJob) {
    void actions.run(async()=>{
      await send('/applications/'+card.job.id,'PUT',{})
      setResults(previous=>previous&&{...previous,items:previous.items.map(row=>row.job.id===card.job.id?{...row,saved:true}:row)})
      setDetail(previous=>previous?.job.id===card.job.id?{...previous,saved:true}:previous)
    })
  }
  function loadMore() {
    const offset=results?.next
    if(offset==null||loadingPage.current||actions.busy||busy)return
    loadingPage.current=true
    void actions.run(async()=>{
      const page=await api<ChatResults>('/chat/jobs'+chatQuery(threadId.current)+(threadId.current?'&':'?')+'offset='+offset)
      setResults(before=>before?.next===offset?{...page,items:[...before.items,...page.items]}:before)
    }).finally(()=>{loadingPage.current=false})
  }
  async function submit(event?:FormEvent, confirm?:"approve"|"cancel") {
    event?.preventDefault()
    const changeLabel=pending?.kind==='profile'?'profile details':'application change'
    const message=confirm==="approve"?'Confirm '+changeLabel:confirm==="cancel"?'Cancel '+changeLabel:text.trim()
    if(!message||(!confirm&&(document||upload.busy))||controller.current||!initial.data)return
    const request=new AbortController()
    controller.current=request
    setBusy(true);if(!confirm)setText('');setLocalNote('');setProblem('');setLive('');setLabel('Sending your message');setMobile('chat')
    followReply.current=true
    setMessages(previous=>[...previous,{role:'user',content:message}])
    requestAnimationFrame(()=>conversation.current?.scrollTo({top:conversation.current.scrollHeight}))
    try {
      await streamChat(message,selected,item=>{
        if(item.type==='progress') setLabel(item.label)
        if(item.type==='delta') {setLabel('');setLive(previous=>previous+item.text)}
        if(item.type==='done') {
          setMessages(item.messages);setLive('');setSelected(item.selected);setPending(item.pending??null);setFocus(undefined);threadId.current=item.id;onThreadLoaded(item.id);onReply();if(confirm)void api<ProfileRecord>('/profile').then(onSaved).catch(()=>undefined)
          if(item.results){setResults(item.results);setShowJobs(true);setDetail(null);resultsPanel.current?.scrollTo({top:0})}
          if(!item.results&&results) {
            void api<ChatResults>('/chat/jobs'+chatQuery(threadId.current)).then(page=>setResults(previous=>previous&&{
              ...previous,items:previous.items.map(card=>page.items.find(updated=>updated.job.id===card.job.id)??card)
            })).catch(()=>undefined)
            if(item.selected)void api<ChatJob>('/chat/jobs/'+item.selected).then(card=>setDetail(previous=>previous?.job.id===card.job.id?card:previous)).catch(()=>undefined)
          }
        }
      },request.signal,confirm,confirm?pending?.id:undefined,focus,threadId.current)
    } catch(failure) {
      if(!request.signal.aborted){
        setProblem(errorText(failure))
        if(!confirm&&failure instanceof ChatError&&[402,422].includes(failure.status))setKeyFailed(true)
      }
      setMessages(previous=>previous.slice(0,-1));if(!confirm)setText(message);setLive('')
      if(failure instanceof ChatError&&failure.status===409)initial.reload()
    } finally {
      controller.current=null;setBusy(false);setLabel('')
    }
  }

  useEffect(()=>{
    if (!moreJobs.current||!resultsPanel.current||busy||actions.busy||actions.error) return
    const observer=new IntersectionObserver(([entry])=>{if(entry.isIntersecting)loadMore()}, {root:resultsPanel.current})
    observer.observe(moreJobs.current)
    return ()=>observer.disconnect()
  },[results?.next,detail,mobile,showJobs,busy,actions.busy,actions.error])

  const connected=!!connection?.connected&&!keyFailed
  const started=messages.length>0||busy||results!==null||!!document||upload.busy||!!localNote||!!pending
  const profileName=profile.data.name?.split(' ')[0]||user.name.split(' ')[0]
  const canSend=!!text.trim()&&!!initial.data&&!busy&&!document&&!upload.busy
  const input=<form className="chat-composer" onSubmit={submit}>
    {selected&&<div className="chat-context"><span>Asking about {detail?.job.id===selected?detail.job.title:results?.items.find(item=>item.job.id===selected)?.job.title??'the selected job'}</span><Button variant="ghost" size="xs" onClick={()=>setSelected(null)}>Clear</Button></div>}
    <div className="chat-input-row"><label className="sr-only" htmlFor="career-message">Message Nexora</label>
      <input ref={fileInput} aria-label={documentKind==='certificate'?'Certificate file':'Resume file'} type="file" accept=".pdf,.docx" hidden
        onChange={event=>{const file=event.target.files?.[0];if(file)uploadDocument(file);event.target.value=''}}/>
      <div className="attachment-control">
        <Button type="button" variant="ghost" size="icon" aria-label="Attach a file" title="Attach a file" disabled={upload.busy||busy||!!document} aria-expanded={uploadMenu} onClick={()=>setUploadMenu(value=>!value)}><Plus size={22}/></Button>
        {uploadMenu&&<div className="attachment-menu">
          <Button type="button" variant="ghost" onClick={()=>chooseFile('resume')}><FileUp size={16}/> Upload resume</Button>
          <Button type="button" variant="ghost" onClick={()=>chooseFile('certificate')}><Paperclip size={16}/> Upload certificate</Button>
        </div>}
      </div>
      <textarea id="career-message" ref={composer} readOnly={!!document} rows={2} maxLength={4000} value={text}
        placeholder={document?'Finish reviewing your document above':connected?'Ask about jobs, skills or interviews…':'Try “Find jobs” or “Make a study plan”'}
        onChange={event=>{setText(event.target.value);setFocus(undefined)}} onKeyDown={event=>{
          if(event.key==='Enter'&&!event.shiftKey&&!event.nativeEvent.isComposing&&canSend){event.preventDefault();void submit()}
        }}/>
      {busy?<Button type="button" aria-label="Stop reply" size="icon-lg" variant="outline" onClick={()=>controller.current?.abort()}><Square size={15}/></Button>:
        <Button type="submit" aria-label="Send message" size="icon-lg" disabled={!canSend}><ArrowUp size={21}/></Button>}
    </div>
  </form>
  return <div className={'career-chat '+(started?'chat-started ':'')+(results&&showJobs?'has-results ':'')+'view-'+mobile}>
    <header className="chat-setup">
      <div className="chat-toolbar">{controls}<div className="chat-toolbar-right">
        {results&&!showJobs&&<Button variant="outline" size="sm" onClick={()=>{setShowJobs(true);setMobile('jobs')}}><PanelRightOpen size={16}/> Show jobs ({results.total})</Button>}
        {connection?.connected&&!keyFailed&&<DeepSeekSettings connection={connection} onChange={onConnection}/>}
      </div></div>
      {(!connection?.connected||keyFailed)&&<DeepSeekSettings connection={connection} initialOpen={keyFailed} key={String(keyFailed)} onChange={value=>{onConnection(value);setKeyFailed(false);setProblem('')}}/>}
      <Feedback error={error}/>
      {initial.error&&<div className="actions"><Button variant="outline" onClick={initial.reload}>Reload chat</Button>{thread&&<Button variant="ghost" onClick={onLatest}>Back to recent chat</Button>}</div>}
    </header>
    {results&&showJobs&&<div className="chat-mobile-tabs" aria-label="Chat and job views">
      <Button variant={mobile==='chat'?'default':'outline'} onClick={()=>setMobile('chat')} aria-pressed={mobile==='chat'}>Chat</Button>
      <Button variant={mobile==='jobs'?'default':'outline'} onClick={()=>setMobile('jobs')} aria-pressed={mobile==='jobs'}>Jobs ({results.total})</Button>
      {mobile==='chat'&&<Button variant="ghost" size="sm" aria-label="Close jobs" onClick={()=>setShowJobs(false)}><X size={17}/></Button>}
    </div>}
    <section className="chat-conversation" ref={conversation} aria-label="Conversation" tabIndex={0} onScroll={event=>{
      const pane=event.currentTarget
      followReply.current=pane.scrollHeight-pane.scrollTop-pane.clientHeight<140
    }}>
      {!started&&<div className="chat-center"><Welcome name={profileName}/>{input}
        <div className="chat-suggestions">{prompts.map(item=>{const {title,sample,icon:Icon}=item;return <Button variant="outline" key={title} onClick={()=>{setText(sample);setFocus(undefined);composer.current?.focus()}}><Icon size={15}/>{title}</Button>})}</div>
      </div>}
      {started&&<div className="chat-transcript">
        {messages.map((item,index)=><Reply key={index} message={item} onAttach={chooseFile}/>)}
        {upload.busy&&<div className="chat-working" role="status"><i/><i/><i/><span>Reading your document…</span></div>}
        {document&&<ChatDocument key={document.id} document={document} profile={profile.data} thread={threadId.current}
          connected={connected} onClose={()=>setDocument(null)} onSaved={next=>{
            const details=next.data
            const prompt=document.kind==='certificate'?'I saved the certificate. Ask me what to practise next.':
              !details.graduation_year?'I saved those details. What year will you graduate?':
              !details.skills?.length?'I saved those details. What is one skill you have used in class or in a project?':
              'I saved those details. Ask me to find jobs, check your skills, or make a study plan.'
            setDocument(null);onSaved(next);setLocalNote(prompt);onReply()
          }}/>}
        {localNote&&<Reply message={{role:'assistant',content:localNote}}/>}
        {pending?.kind==='profile'&&<div className="chat-checks pending-change">
          <strong>Save to your profile</strong>
          <dl className="chat-job-facts">{Object.entries(pending.fields).map(([key,value])=><div key={key}><dt>{key.replaceAll('_',' ')}</dt><dd>{Array.isArray(value)?value.map(item=>typeof item==='string'?item:item.name).join(', '):String(value)}</dd></div>)}</dl>
          <div className="actions"><Button disabled={busy} onClick={()=>void submit(undefined,"approve")}>Save details</Button><Button disabled={busy} variant="outline" onClick={()=>void submit(undefined,"cancel")}>Cancel</Button></div>
        </div>}
        {pending&&pending.kind!=='profile'&&<div className="chat-checks pending-change">
          <strong>{pending.title} · {pending.fields.status}</strong>
          {(pending.fields.applied_on||pending.fields.assessment_on||pending.fields.interview_on)&&<span> · {humanDate(pending.fields.applied_on??pending.fields.assessment_on??pending.fields.interview_on)}</span>}
          <div className="actions"><Button disabled={busy} onClick={()=>void submit(undefined,"approve")}>Confirm update</Button><Button disabled={busy} variant="outline" onClick={()=>void submit(undefined,"cancel")}>Cancel</Button></div>
        </div>}
        {label&&<div className="chat-working" role="status"><i/><i/><i/><span>{label}…</span></div>}
        {live&&<Reply message={{role:'assistant',content:live}}/>}
      </div>}
    </section>
    {results&&showJobs&&<aside className="chat-results" aria-label="Job results" ref={resultsPanel} tabIndex={0}>
      <header className="results-heading"><div><h2>Job results</h2><p>{results.items.length.toLocaleString('en-IN')} of {results.total.toLocaleString('en-IN')} shown{results.checked!==undefined&&<> · {results.checked.toLocaleString('en-IN')} checked</>}</p>
        {!!results.active_filters?.length&&<p className="chat-active-filters">{results.active_filters.join('  /  ')}</p>}</div><Button variant="ghost" size="icon" aria-label="Close jobs" title="Close jobs" onClick={()=>{setShowJobs(false);setMobile('chat')}}><X size={19}/></Button></header>
      {detail?<JobDetails card={detail} onClose={()=>setDetail(null)} onSave={()=>save(detail)} onAsk={(text,nextFocus)=>ask(detail,text,nextFocus)} onChecked={job=>{
        setDetail(current=>current?.job.id===job.id?{...current,job}:current)
        setResults(current=>current&&{...current,items:current.items.map(item=>item.job.id===job.id?{...item,job}:item)})
      }}/>:<>
        {!results.total&&<p className="chat-no-results">No listings matched. Try a nearby city or ask which filters ruled out results.</p>}
        <div className="chat-job-list">{results.items.map((card,index)=><article className="chat-job" key={card.job.id}>
          <div className="chat-job-heading"><span className="job-pick" aria-label={'Result '+(index+1)}>{index+1}</span><div><h3><button className="job-title-link" onClick={()=>{setDetail(card);setSelected(card.job.id);resultsPanel.current?.scrollTo({top:0})}}>{card.job.title}</button></h3><p>{[card.job.company,card.job.location||'Location not listed',card.job.employment||'Job type not listed',card.job.workplace].filter((value,index,array)=>value&&array.indexOf(value)===index).join(' · ')}</p></div>
          <Button size="sm" variant="ghost" onClick={()=>{setDetail(card);setSelected(card.job.id);resultsPanel.current?.scrollTo({top:0})}}>View details <ArrowRight size={15}/></Button></div>
          <JobSummary card={card}/>
        </article>)}</div>
        {results.next!==null&&<div className="results-more" ref={moreJobs}><Button variant="outline" disabled={actions.busy||busy} onClick={loadMore}>Show more jobs <ArrowDown size={15}/></Button></div>}
      </>}
    </aside>}
    {started&&<footer className="chat-composer-dock">{input}</footer>}
  </div>
}
