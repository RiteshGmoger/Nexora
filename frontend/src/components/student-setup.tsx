import { ArrowRight, BookOpen, Check, FileUp } from 'lucide-react'
import { useRef, useState } from 'react'
import { api, lines, send, tags, useAction, type ChatConnection, type ProfileRecord, type Resume } from '@/api'
import { ChatDocument } from './chat-document'
import { DeepSeekSettings } from './chat'
import { Busy, Feedback } from './shared'
import { Button } from './ui/button'
import { Input } from './ui/input'

export function StudentSetup({connection,onConnection,profile,onSaved}:{connection:ChatConnection|null;onConnection:(value:ChatConnection)=>void;profile:ProfileRecord;onSaved:(value:ProfileRecord)=>void}) {
  const [skipAI,setSkipAI]=useState(false)
  const [mode,setMode]=useState<'resume'|'manual'|null>(null)
  const [document,setDocument]=useState<Resume|null>(null)
  const fileInput=useRef<HTMLInputElement>(null)
  const action=useAction()
  const aiDone=!!connection?.connected||skipAI
  const student=profile.data
  return <section className="student-setup" aria-label="Set up your account"><div className="setup-page">
    <ol className="setup-steps" aria-label="Setup steps"><li aria-current={!aiDone?'step':undefined}>{aiDone?<Check size={16}/>:'1'} {connection?.connected?'AI Connected':skipAI?'AI skipped':'Connect AI'}</li><li aria-current={aiDone?'step':undefined}>2 Your details</li></ol>
    <h1>{aiDone?'Tell us about yourself':'Set up your career assistant'}</h1>
    <p>{aiDone?'Your details help Nexora find suitable jobs and suggest what to learn.':'Use DeepSeek or AgentRouter to get help with jobs, your resume and interviews.'}</p>
    {!aiDone?<>
      <DeepSeekSettings connection={connection} onChange={onConnection}/>
      <Button variant="ghost" onClick={()=>setSkipAI(true)}>Continue without AI <ArrowRight size={16}/></Button>
    </>:<>
      <input ref={fileInput} type="file" accept=".pdf,.docx" aria-label="Resume file" hidden onChange={event=>{
        const file=event.currentTarget.files?.[0];event.currentTarget.value=''
        if(!file)return
        setMode('resume')
        void action.run(async()=>{
          const form=new FormData();form.append('file',file)
          const item=await api<Resume>('/resumes',{method:'POST',body:form})
          if(item.status==='failed')throw new Error(item.error||'This resume could not be read.')
          setDocument(item)
        })
      }}/>
      {!document&&mode!=='manual'&&<div className="setup-choices">
        <Button type="button" disabled={action.busy} onClick={()=>fileInput.current?.click()}><FileUp size={18}/><Busy busy={action.busy}>Upload resume</Busy></Button>
        <Button type="button" variant="outline" disabled={action.busy} onClick={()=>setMode('manual')}><BookOpen size={18}/> Enter details myself</Button>
        <small>{connection?.connected?'PDF or DOCX up to 5 MB. Your AI provider reads the text. You review before saving.':'PDF or DOCX up to 5 MB. Review the details before saving.'}</small>
        <Feedback error={action.error}/>
      </div>}
      {document&&<ChatDocument key={document.id} document={document} profile={student} connected={!!connection?.connected} autoRead onClose={()=>setDocument(null)} onSaved={onSaved}/>}
      {mode==='manual'&&<form className="setup-manual" onSubmit={event=>{
        event.preventDefault()
        const form=new FormData(event.currentTarget)
        const value=(key:string)=>String(form.get(key)??'').trim()
        const number=(key:string)=>Number(value(key))||null
        const skills=tags(value('skills')).map(name=>student.skills.find(skill=>skill.name.toLowerCase()===name.toLowerCase())??{name,evidence:''})
        void action.run(async()=>onSaved(await send<ProfileRecord>('/profile','PUT',{
          ...student,name:value('name'),university:value('university'),degree:value('degree'),branch:value('branch'),
          academic_year:number('academic_year'),graduation_year:number('graduation_year'),location:value('location'),
          preferred_workplace:value('preferred_workplace'),skills,interests:tags(value('interests')),
          projects:lines(value('projects')),experience:lines(value('experience')),
        })))
      }}>
        <div className="document-grid">
          <label>Your name<Input name="name" defaultValue={student.name} maxLength={100} required/></label>
          <label>College<Input name="university" defaultValue={student.university} placeholder="PES University" maxLength={230}/></label>
          <label>Degree<Input name="degree" defaultValue={student.degree} placeholder="BTech, BCA or MCA" maxLength={230}/></label>
          <label>Branch<Input name="branch" defaultValue={student.branch} placeholder="Computer Science" maxLength={230}/></label>
          <label>Year of study<Input type="number" name="academic_year" defaultValue={student.academic_year??''} min={1} max={12} placeholder="3"/></label>
          <label>Graduation year<Input type="number" name="graduation_year" defaultValue={student.graduation_year??''} min={1950} max={2100} placeholder="2028"/></label>
          <label>Skills<Input name="skills" defaultValue={student.skills.map(skill=>skill.name).join(', ')} placeholder="Python, SQL, C++"/></label>
          <label>Interests<Input name="interests" defaultValue={student.interests.join(', ')} placeholder="Maths, websites, finance"/></label>
          <label>City<Input name="location" defaultValue={student.location} placeholder="Bengaluru" maxLength={230}/></label>
          <label>Work preference<select name="preferred_workplace" defaultValue={student.preferred_workplace??''}><option value="">Any</option><option>Remote</option><option>Hybrid</option><option>On-site</option></select></label>
        </div>
        <details><summary>Add a project or internship</summary><div className="document-grid">
          <label>Projects<textarea name="projects" rows={2} defaultValue={student.projects.join('\n')} placeholder="Built a website for my college club"/></label>
          <label>Internships or work<textarea name="experience" rows={2} defaultValue={student.experience.join('\n')} placeholder="Helped maintain the club website"/></label>
        </div></details>
        <Feedback error={action.error}/>
        <div className="actions"><Button type="submit" disabled={action.busy}><Busy busy={action.busy}>Save and open chat <ArrowRight size={16}/></Busy></Button><Button type="button" variant="ghost" onClick={()=>setMode(null)}>Back</Button></div>
      </form>}
    </>}
  </div></section>
}
