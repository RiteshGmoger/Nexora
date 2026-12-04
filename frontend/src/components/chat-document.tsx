import { FileText, Check, X } from 'lucide-react'
import { useState } from 'react'
import { lines, send, tags, useAction, type Profile, type ProfileRecord, type Resume } from '@/api'
import { Button } from './ui/button'
import { Input } from './ui/input'
import { Busy, Feedback } from './shared'

const simple = [['name','Name'],['university','College'],['degree','Degree'],['branch','Branch']] as const
const sections = [['education','Education'],['projects','Projects'],['experience','Internships and work'],['certifications','Certificates'],['achievements','Achievements'],['links','Portfolio links']] as const

function initialDraft(profile:Profile, data:Partial<Profile>):Profile {
  const fresh = Object.fromEntries(Object.entries(data).filter(([,value])=>Array.isArray(value)?value.length:!!value))
  return {...profile,...fresh,skills:[...new Map([...profile.skills,...(data.skills??[])].map(skill=>[skill.name.toLowerCase(),skill])).values()]}
}

export function ChatDocument({document,profile,connected,onSaved,onClose}:{document:Resume;profile:Profile;connected:boolean;onSaved:(profile:ProfileRecord)=>void;onClose:()=>void}) {
  const [draft,setDraft]=useState(()=>initialDraft(profile,document.extracted))
  const [skillNames,setSkillNames]=useState(draft.skills.map(item=>item.name).join(', '))
  const [certificate,setCertificate]=useState('')
  const [ai,setAi]=useState(false)
  const action=useAction()
  const certificateFile=document.kind==='certificate'
  return <article className="document-review">
    <header><div className="document-mark"><FileText size={20}/></div><div><h2>{certificateFile?'Review your certificate':'Review your resume'}</h2><p>{document.filename}</p></div>
      <Button type="button" variant="ghost" size="icon" aria-label="Close file review" onClick={onClose}><X size={17}/></Button></header>
    <p className="muted">{certificateFile?'Check the text, then enter the certificate name you want to save.':'Check the details and correct anything before saving.'}</p>
    <form className="document-fields" onSubmit={event=>{
      event.preventDefault()
      void action.run(async()=>{
        const finalSkills=tags(skillNames).map(name=>draft.skills.find(skill=>skill.name.toLowerCase()===name.toLowerCase())??{name,evidence:''})
        const path='/resumes/'+document.id+(certificateFile?'/confirm-certificate':'/confirm')
        onSaved(await send<ProfileRecord>(path,'POST',certificateFile?{title:certificate}:{...draft,skills:finalSkills}))
      })
    }}>
      {certificateFile?<><details><summary>Read text from the file</summary><p className="job-description">{document.extracted.certificate_lines?.join('\n')}</p></details>
        <label>Certificate name<Input value={certificate} onChange={event=>setCertificate(event.target.value)} maxLength={200} minLength={2} required/></label></>:
        <><div className="document-grid">
          {simple.map(([field,label])=><label key={field}>{label}<Input maxLength={field==='name'?100:230} value={draft[field]??''} onChange={event=>setDraft(before=>({...before,[field]:event.target.value}))}/></label>)}
          <label>Current year of study<Input type="number" min={1} max={12} value={draft.academic_year??''} onChange={event=>setDraft(before=>({...before,academic_year:event.target.value?Number(event.target.value):null}))}/></label>
          <label>Graduation year<Input type="number" min={1950} max={2100} value={draft.graduation_year??''} onChange={event=>setDraft(before=>({...before,graduation_year:event.target.value?Number(event.target.value):null}))}/></label>
        </div>
        <label>Skills<Input value={skillNames} onChange={event=>setSkillNames(event.target.value)} placeholder="Python, SQL, C++"/></label>
        <details><summary>See projects, experience and other details</summary><div className="document-grid" key={String(ai)}>
          {sections.map(([field,label])=><label key={field}>{label}<textarea rows={2} defaultValue={draft[field]?.join('\n')??''}
            onChange={event=>setDraft(before=>({...before,[field]:lines(event.target.value)}))}/></label>)}
        </div></details></>}
      <Feedback error={action.error} message={action.message}/>
      <footer className="actions">
        <Button type="submit" disabled={action.busy}><Check size={15}/>{certificateFile?'Save certificate':'Confirm resume details'}</Button>
        {connected&&!certificateFile&&!ai&&<Button type="button" variant="outline" disabled={action.busy} onClick={()=>void action.run(async()=>{
          const {draft:details}=await send<{draft:Partial<Profile>}>('/resumes/'+document.id+'/ai-draft','POST')
          const next=initialDraft(draft,details);setDraft(next);setSkillNames(next.skills.map(item=>item.name).join(', '));setAi(true)
        },'AI draft ready. Check it before saving.')}><Busy busy={action.busy}>Read with AI</Busy></Button>}
        <Button type="button" variant="ghost" onClick={onClose}>Cancel</Button>
      </footer>
      {connected&&!certificateFile&&!ai&&<small className="muted">Read with AI sends the document text to your connected provider.</small>}
    </form>
  </article>
}
