import { Download, FileText, Pencil, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router'
import { DeepSeekSettings } from '@/components/chat'
import { api, humanDate, send, useAction, useData, type ChatConnection, type ProfileRecord, type Resume } from '@/api'
import { ActionLink, Feedback, PageTitle, SectionTitle, Surface, Wait } from '@/components/shared'
import { useAccount } from '@/components/workspace'
import { Button } from '@/components/ui/button'

export function ProfilePage() {
  const {chatPath}=useAccount()
  const profile=useData<ProfileRecord>('/profile')
  const documents=useData<Resume[]>('/resumes')
  const action=useAction()
  const [remove,setRemove]=useState<string|null>(null)
  const saved=profile.data?.data
  return <div className="stack"><PageTitle title="My profile & resume" description="Review the details and documents you have saved."/>
    <Feedback error={action.error} message={action.message}/>
    <Wait loading={profile.loading} error={profile.error} retry={profile.reload}>{saved&&<Surface>
      <SectionTitle title="Your student profile" action={<Button variant="outline" render={<Link to={chatPath} state={{draft:'Help me update my profile. Ask one question at a time.',focus:'profile'}}>Update in chat</Link>}/>}/>
      <dl className="metadata">{[
        ['Name',saved.name],['College',saved.university],['Degree',saved.degree],['Branch',saved.branch],
        ['Year of study',saved.academic_year],['Graduation year',saved.graduation_year],['Location',saved.location],
        ['Work preference',saved.preferred_workplace],['Skills',saved.skills?.map(row=>row.name).join(', ')],
        ['Certificates',saved.certifications?.join(', ')],['Short skill checks passed',saved.assessed_skills?.join(', ')],
      ].map(([label,value])=><div key={label}><dt>{label}</dt><dd>{value||'Not added'}</dd></div>)}</dl>
    </Surface>}</Wait>
    <Surface><SectionTitle title="Saved documents"/>
      <Wait loading={documents.loading} error={documents.error} retry={documents.reload}>{documents.data&&
        (documents.data.length?<div className="resume-list">{documents.data.map(row=><div className="resume-row" key={row.id}><FileText size={18}/>
          <div><strong>{row.filename}</strong><small>{row.kind==='certificate'?'Certificate':'Resume'} · {humanDate(row.created_at)} · {row.status}</small>{row.error&&<Feedback error={row.error}/>}</div>
          {row.status!=='failed'&&<Button variant="ghost" size="icon" aria-label={'Review '+row.filename} render={<Link to={chatPath} state={{reviewId:row.id}}><Pencil size={16}/></Link>}/>}
          <Button variant="ghost" size="icon" aria-label={'Download '+row.filename} render={<a href={'/api/resumes/'+row.id+'/download'}><Download size={16}/></a>}/>
          {remove===row.id?<div className="actions"><Button variant="destructive" size="sm" disabled={action.busy} onClick={()=>void action.run(async()=>{
            await send('/resumes/'+row.id,'DELETE');setRemove(null);documents.reload()
          },'Document removed.')}>Confirm delete</Button><Button size="sm" variant="outline" onClick={()=>setRemove(null)}>Cancel</Button></div>:
            <Button variant="ghost" size="icon" aria-label={'Delete '+row.filename} onClick={()=>setRemove(row.id)}><Trash2 size={16}/></Button>}
        </div>)}</div>:<p className="muted">Attach a resume or certificate with the plus button in chat.</p>)}</Wait>
      <ActionLink to={chatPath} quiet>Open chat</ActionLink>
    </Surface>
  </div>
}
export function Settings() {
  const {user}=useAccount()
  const ai=useData<ChatConnection>('/chat/connection')
  const [connection,setConnection]=useState<ChatConnection|null>(null)
  const [confirm,setConfirm]=useState(false)
  const action=useAction()
  return <div className="stack"><PageTitle title="Settings" description="Manage your student data and workspace."/><Feedback error={action.error} message={action.message}/>
    <Surface><SectionTitle title="Your account"/><p>{user.name}{user.email?' · '+user.email:' · Demo account'}</p><div className="actions"><ActionLink quiet to="/workspace/profile">View saved details and documents</ActionLink><Button variant="outline" onClick={()=>void action.run(async()=>{const data=await api('/export');const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));const anchor=document.createElement('a');anchor.href=url;anchor.download='nexora-export.json';anchor.click();setTimeout(()=>URL.revokeObjectURL(url),1000)},'Export downloaded.')}>Download data export</Button></div></Surface>
    <Surface><DeepSeekSettings connection={connection??ai.data} onChange={setConnection}/></Surface>
    <Surface><SectionTitle title="Delete workspace"/><p>Delete your student profile, resume files, applications, and practice activity.</p>{confirm?<div className="actions"><Button variant="destructive" disabled={action.busy} onClick={()=>void action.run(async()=>{await send('/account','DELETE');location.assign('/')})}>Permanently delete workspace</Button><Button variant="outline" onClick={()=>setConfirm(false)}>Cancel</Button></div>:<Button variant="outline" onClick={()=>setConfirm(true)}>Delete my account</Button>}</Surface>
  </div>
}
