import { Download, FileText, Pencil, Plus, Trash2, Upload, UserRound } from 'lucide-react'
import { useEffect, useRef, useState, type FormEvent } from 'react'
import { useLocation } from 'react-router'
import { DeepSeekSettings } from '@/components/chat'
import { api, humanDate, lines, send, tags, useAction, useData, type ChatConnection, type Profile, type ProfileRecord, type Resume } from '@/api'
import { ActionLink, Busy, Empty, Feedback, PageTitle, SectionTitle, Surface, Wait } from '@/components/shared'
import { useAccount } from '@/components/workspace'
import { Input } from '@/components/ui/input'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'

type TextFields = 'name'|'university'|'degree'|'branch'|'location'|'preferred_location'|'employment'
type ListFields = 'education'|'projects'|'experience'|'certifications'|'achievements'|'links'|'interests'|'industries'
const basic: [TextFields,string][] = [['name','Full name'],['university','College or university'],['degree','Degree'],['branch','Branch or major'],['location','Current location'],['preferred_location','Preferred location'],['employment','Preferred employment type']]
const extra: [ListFields,string][] = [['education','Additional education'],['projects','Projects'],['experience','Work or internship experience'],['certifications','Certifications'],['achievements','Achievements'],['links','GitHub and portfolio links'],['interests','Career interests'],['industries','Preferred industries']]

function ProfileForm({value,onSubmit,working,review}:{value:Profile;onSubmit:(p:Profile)=>void;working:boolean;review:boolean}) {
  const [draft,setDraft]=useState(value)
  const update = <K extends keyof Profile>(key:K,data:Profile[K])=>setDraft(previous=>({...previous,[key]:data}))
  return <form className="stack" onSubmit={event=>{event.preventDefault();onSubmit({...draft,skills:draft.skills.filter(item=>item.name.trim())})}}>
    <div className="form-grid">{basic.map(([key,label])=><label key={key}>{label}<Input value={draft[key]} onChange={event=>update(key,event.target.value)} maxLength={key==='name'?100:230} required={key==='name'}/></label>)}
      <label>Preferred work arrangement<select value={draft.preferred_workplace??""} onChange={event=>update("preferred_workplace",event.target.value)}><option value="">Any arrangement</option><option>Remote</option><option>Hybrid</option><option>On-site</option></select></label>
      <label>Current year of study<Input type="number" min={1} max={12} value={draft.academic_year??''} onChange={event=>update('academic_year',event.target.value?Number(event.target.value):null)}/></label>
      <label>Expected graduation year<Input type="number" min={1950} max={2100} value={draft.graduation_year??''} onChange={event=>update('graduation_year',event.target.value?Number(event.target.value):null)}/></label>
      <label>Years of experience<Input type="number" min={0} max={80} step="0.5" value={draft.experience_years??''} onChange={event=>update('experience_years',event.target.value?Number(event.target.value):null)}/></label>
    </div>
    <div className="form-section"><SectionTitle title="Skills and examples" action={<Button variant="outline" type="button" onClick={()=>update('skills',[...draft.skills,{name:'',evidence:''}])} disabled={draft.skills.length>=70}><Plus size={16}/> Add skill</Button>}/><p className="muted">Add a project or experience that shows how you used each skill.</p>
      {draft.skills.map((skill,index)=><div className="skill-form" key={index}>
        <label>Skill<Input value={skill.name} maxLength={80} onChange={event=>update('skills',draft.skills.map((item,i)=>i===index?{...item,name:event.target.value}:item))}/></label>
        <label>Project or experience<Input value={skill.evidence} maxLength={450} onChange={event=>update('skills',draft.skills.map((item,i)=>i===index?{...item,evidence:event.target.value}:item))}/></label>
        <Button variant="ghost" type="button" size="icon" aria-label={'Remove skill '+(skill.name||index+1)} onClick={()=>update('skills',draft.skills.filter((_,i)=>i!==index))}><Trash2 size={16}/></Button>
        {skill.name&&<small className="muted">{review?'Check this skill before saving':skill.resume_supported?'Extracted from resume · Confirmed by student':'Confirmed by student · Not independently verified'}</small>}
      </div>)}
    </div>
    {!!draft.assessed_skills?.length&&<p className="muted">Passed a short skill check in Nexora: {draft.assessed_skills.join(", ")}.</p>}
    <details className="details" open={review||undefined}><summary>Projects, experience and preferences</summary><div className="form-grid">
      {extra.map(([key,label])=><label key={key}>{label}<textarea rows={2} defaultValue={draft[key].join(['interests','industries'].includes(key)?', ':'\n')} onChange={event=>update(key,['interests','industries'].includes(key)?tags(event.target.value):lines(event.target.value))}/></label>)}
    </div></details>
    <div className="actions"><Button type="submit" disabled={working}><Busy busy={working}>{review?'Confirm profile from resume':'Save profile'}</Busy></Button>{!review&&<ActionLink to="/workspace/career" quiet>Explore careers</ActionLink>}</div>
  </form>
}
export function ProfilePage() {
  const {reload:reloadUser}=useAccount()
  const profile=useData<ProfileRecord>('/profile')
  const resumes=useData<Resume[]>('/resumes')
  const action=useAction()
  const location=useLocation()
  const [review,setReview]=useState<Resume|null>((location.state as {review?:Resume}|null)?.review??null)
  const [aiDraft,setAiDraft]=useState<Partial<Profile>|null>(null)
  const [draftRevision,setDraftRevision]=useState(0)
  const ai=useData<ChatConnection>('/chat/connection')
  useEffect(()=>{
    if(location.hash||review)document.getElementById('student-details')?.scrollIntoView({block:'start'})
  },[location.hash,review?.id,profile.loading])
  function chooseReview(row:Resume|null) {setAiDraft(null);setReview(row)}
  const [chosen,setChosen]=useState<File|null>(null)
  const uploadForm=useRef<HTMLFormElement>(null)
  const [remove,setRemove]=useState<string|null>(null)
  function upload(event:FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if(!chosen)return
    const form=new FormData();form.append('file',chosen)
    void action.run(async()=>{const row=await api<Resume>('/resumes',{method:'POST',body:form});resumes.reload();setChosen(null);uploadForm.current?.reset();if(row.status!=='failed')chooseReview(row)},'Resume added to history.')
  }
  const record = profile.data
  const extracted = Object.fromEntries(Object.entries(aiDraft||review?.extracted||{}).filter(([,value])=>Array.isArray(value)?value.length>0:Boolean(value)))
  const editable = record ? {...record.data,...extracted} : null
  return <div className="stack"><PageTitle title="My profile & resume" description="Build a profile manually, or review details extracted from a resume."/>
    <Feedback error={action.error} message={action.message}/>
    <Surface className="upload-panel"><div className="section-title"><div className="title-icon"><span className="feature-icon purple"><Upload size={20}/></span><div><h2>Upload a resume</h2><p>PDF or DOCX, up to 5 MB. Your documents stay private.</p></div></div></div>
      <form className="upload-form" onSubmit={upload} ref={uploadForm}><label htmlFor="resume-file">Choose a resume</label><Input id="resume-file" type="file" accept=".pdf,.docx" onChange={event=>setChosen(event.target.files?.[0]||null)} /><span className="muted">{chosen?.name}</span><Button type="submit" disabled={!chosen||action.busy}><Busy busy={action.busy}>Upload and read</Busy></Button></form>
      <Wait loading={resumes.loading} error={resumes.error} retry={resumes.reload}>{resumes.data&&
        (resumes.data.length ? <div className="resume-list">{resumes.data.map(row=><div className="resume-row" key={row.id}><FileText size={18}/><div><strong>{row.filename}</strong><small>Version {row.version} · {humanDate(row.created_at)} · {row.status}</small>{row.error&&<Feedback error={row.error}/>}</div>
          {row.status!=='failed'&&<Button variant="ghost" size="icon" aria-label={'Review '+row.filename} onClick={()=>chooseReview(row)}><Pencil size={16}/></Button>}
          <Button variant="ghost" size="icon" aria-label={'Download '+row.filename} render={<a href={'/api/resumes/'+row.id+'/download'}><Download size={16}/></a>}/>
          {remove===row.id?<Button variant="destructive" size="sm" disabled={action.busy} onClick={()=>void action.run(async()=>{await send('/resumes/'+row.id,'DELETE');setRemove(null);if(review?.id===row.id)chooseReview(null);resumes.reload()},'Resume removed.')}>Confirm delete</Button>:<Button variant="ghost" size="icon" aria-label={'Delete '+row.filename} onClick={()=>setRemove(row.id)}><Trash2 size={16}/></Button>}
        </div>)}</div>:<p className="muted">No documents yet. You can continue with the profile form.</p>)}</Wait>
    </Surface>
    <Wait loading={profile.loading} error={profile.error} retry={profile.reload}>{editable&&<div id="student-details"><Surface className="profile-panel">
      <div className="section-title"><div className="title-icon"><span className="feature-icon mint"><UserRound size={20}/></span><div><h2>{review?'Review extracted details':'Your student profile'}</h2><p>{review?'Confirm only details that accurately describe your experience.':'Education and skills help Nexora explain career recommendations.'}</p></div></div>
        {review?<div className="actions"><Button variant="outline" onClick={()=>chooseReview(null)}>Cancel review</Button>
          {ai.data?.connected&&<Button variant="outline" disabled={action.busy} onClick={()=>void action.run(async()=>{
            const result=await send<{draft:Partial<Profile>}>('/resumes/'+review.id+'/ai-draft','POST')
            setAiDraft(result.draft);setDraftRevision(v=>v+1)
          },'DeepSeek draft ready. Check each detail before saving.')}>Read with DeepSeek</Button>}</div>:<Badge variant="outline">{record?.onboarding_done?'Onboarding complete':'Onboarding started'}</Badge>}</div>
      {review&&<p className="muted">{aiDraft?'Draft from DeepSeek. ':'Extracted from resume. '}Review before saving. {ai.data?.connected&&!aiDraft?'Read with DeepSeek shares the resume text with DeepSeek and replaces the unsaved draft.':''}</p>}
      <ProfileForm key={draftRevision+(review?.id||'manual')+editable.name+record?.onboarding_done} value={editable} review={!!review} working={action.busy}
        onSubmit={draft=>void action.run(async()=>{await send(review?'/resumes/'+review.id+'/confirm':'/profile',review?'POST':'PUT',draft);chooseReview(null);profile.reload();resumes.reload();reloadUser()},'Profile saved.')}/>
    </Surface></div>}</Wait>
  </div>
}
export function Settings() {
  const {user}=useAccount()
  const ai=useData<ChatConnection>('/chat/connection')
  const [connection,setConnection]=useState<ChatConnection|null>(null)
  const [confirm,setConfirm]=useState(false)
  const action=useAction()
  return <div className="stack"><PageTitle title="Settings" description="Manage your student data and workspace."/><Feedback error={action.error} message={action.message}/>
    <Surface><SectionTitle title="Your account"/><p>{user.name}{user.email?' · '+user.email:' · Demo account'}</p><div className="actions"><ActionLink quiet to="/workspace/profile">Correct profile details</ActionLink><Button variant="outline" onClick={()=>void action.run(async()=>{const data=await api('/export');const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));const anchor=document.createElement('a');anchor.href=url;anchor.download='nexora-export.json';anchor.click();setTimeout(()=>URL.revokeObjectURL(url),1000)},'Export downloaded.')}>Download data export</Button></div></Surface>
    <Surface><DeepSeekSettings connection={connection??ai.data} onChange={setConnection}/></Surface>
    <Surface><SectionTitle title="Delete workspace"/><p>Delete your student profile, resume files, applications, and practice activity.</p>{confirm?<div className="actions"><Button variant="destructive" disabled={action.busy} onClick={()=>void action.run(async()=>{await send('/account','DELETE');location.assign('/')})}>Permanently delete workspace</Button><Button variant="outline" onClick={()=>setConfirm(false)}>Cancel</Button></div>:<Button variant="outline" onClick={()=>setConfirm(true)}>Delete my account</Button>}</Surface>
  </div>
}
