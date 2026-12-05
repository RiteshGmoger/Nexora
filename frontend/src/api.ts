import { useCallback, useEffect, useState } from 'react'

export type Person = {id:string; name:string; email:string|null; demo:boolean}
export type Skill = {name:string; evidence:string; resume_supported?:boolean}
export type Profile = {
  name:string; university:string; degree:string; branch:string; academic_year:number|null; graduation_year:number|null;
  location:string; preferred_location:string; preferred_workplace?:string; assessed_skills?:string[]; interests:string[]; industries:string[]; employment:string; target:string;
  education:string[]; experience:string[]; experience_years:number|null; projects:string[]; certifications:string[];
  achievements:string[]; links:string[]; skills:Skill[];
}
export type ProfileRecord = {data:Profile; onboarding_done:boolean}
export type Job = {id:string; title:string; company:string; description:string; category:string|null; employment:string|null;
  location:string|null; workplace:string|null; url:string|null; apply_url?:string|null; country?:string|null; currency?:string|null; link_status?:string|null; link_checked_at?:string|null; first_seen?:string|null; demo:boolean; source:string; source_url:string|null; source_error:string|null;
  published:string|null; deadline:string|null; salary:string|null; verified_at:string|null; status:string;
  requirements:{required?:string[]; preferred?:string[]; years?:number[]; degrees?:string[]; experience_years?:number; qualifications?:string[]}}
export type Evidence = {skill:string; requirement:string; state:string; detail:string; resume_supported?:boolean}
export type PracticePriority = {skill:string; requirement:string; reason:string; task:string}
export type Match = {eligibility:string; compatibility:number|null; checks:{label:string;state:string;detail:string}[]; evidence:Evidence[]; reasons:string[]; practice?:PracticePriority[]}
export type Resume = {id:string; filename:string; version:number; status:string; error:string|null; kind?:'resume'|'certificate'; created_at:string; extracted:Partial<Profile>&{certificate_lines?:string[]}}
export type Career = {id:string; title:string; description:string; qualifications:string; skills:string[]; explore:string; reasons:string[]}
export type Task = {id:string; title:string; week:number; detail:string; minutes:number; notes:string; done:boolean; resource:{title?:string;url?:string;prompt?:string}}
export type Roadmap = {id:string; role:string; weeks:number; minutes:number; style:string; days?:number|null; opportunity_id?:string|null; job_title?:string|null; job_company?:string|null; tasks:Task[]}
export type Application = {id:string; opportunity_id:string; job:Job; status:string; notes:string; checklist:string[];
  reminder_on:string|null; assessment_on:string|null; interview_on:string|null; applied_on?:string|null; links?:string[]|null; needs_attention:boolean; history:{id:string; stage:string; created_at:string}[]}
export type Reminder = {id:string; opportunity_id:string; title:string; company:string; due_on:string; reasons:string[]; read:boolean; key:string}
export type Interview = {id:string; topic:string; thread_id?:string|null; questions:{prompt:string; concepts:string[]; ai?:boolean}[];
  answers:{answer:string; feedback:{covered:string[];missing:string[];explanation:string;follow_up:string;rubric:string}}[]}
export type Persona = {id:string; name:string; role:string; description:string}
export type Showcase = {resume:Resume; profile:Profile; job:Job; match:Match; plan:Roadmap; application:Application; interview:Interview; careers:Career[]}

export async function api<T>(path:string, options:RequestInit = {}):Promise<T> {
  const headers = new Headers(options.headers)
  if (options.body && !(options.body instanceof FormData)) headers.set('Content-Type','application/json')
  const response = await fetch('/api' + path, {...options, headers, credentials:'same-origin'})
  const body:unknown = await response.json().catch(() => null)
  if (!response.ok) {
    const detail = (body as {detail?:unknown}|null)?.detail
    const validation = Array.isArray(detail) ? detail.map(item => String(item.msg || '')).join(' ') : ''
    throw new Error(typeof detail === 'string' ? detail : validation || 'Nexora could not complete this request. Try again.')
  }
  return body as T
}
export const send = <T,>(path:string, method:string, body?:unknown) => api<T>(path,{method,body:body === undefined ? undefined : JSON.stringify(body)})
export const errorText = (error:unknown) => error instanceof Error ? error.message : 'Something went wrong.'
export function humanDate(value:string|null|undefined) {
  if (!value) return 'Not specified'
  const date = new Date(value.length===10 ? value+'T12:00:00' : /(?:Z|[+-]\d{2}:?\d{2})$/.test(value) ? value : value+'Z')
  return Number.isNaN(date.valueOf()) ? 'Not specified' : new Intl.DateTimeFormat('en-IN',{day:'numeric',month:'short',year:'numeric',timeZone:'Asia/Kolkata'}).format(date)
}
export const lines = (value:string) => value.split('\n').map(line => line.trim()).filter(Boolean)
export const tags = (value:string) => value.split(',').map(line => line.trim()).filter(Boolean)

export function useData<T>(path:string|null) {
  const [result,setResult] = useState<{data:T|null;error:string;loading:boolean}>({data:null,error:'',loading:!!path})
  const [version, refresh] = useState(0)
  const reload = useCallback(() => refresh(v=>v+1),[])
  useEffect(()=>{
    if (!path) return
    const controller = new AbortController()
    setResult(previous=>({...previous,loading:true,error:''}))
    api<T>(path,{signal:controller.signal}).then(data=>setResult({data,error:'',loading:false})).catch(error=>{
      if (!controller.signal.aborted) setResult({data:null,error:errorText(error),loading:false})
    })
    return ()=>controller.abort()
  },[path,version])
  return {...result,reload}
}

export function useAction() {
  const [busy,setBusy] = useState(false)
  const [message,setMessage] = useState('')
  const [error,setError] = useState('')
  const run = async (callback:()=>Promise<void>, success='') => {
    setBusy(true); setError(''); setMessage('')
    try { await callback(); setMessage(success) } catch (error) { setError(errorText(error)) } finally { setBusy(false) }
  }
  return {busy,message,error,run}
}

export type ChatConnection = {connected:boolean; model:string; provider?:'deepseek'|'agentrouter'|null;route?:'openai'|'messages'|'claude'|null}
export type ChatSource = {title:string; url:string; kind:string; date?:string}
export type SearchSummary = {checked:number;active_filters:string[]}
export type ChatMessage = {search?:(SearchSummary&{matched:number});role:'user'|'assistant'; content:string; attachment?:'resume'|'certificate'|null; checks?:string[]; assumptions?:string[]; sources?:ChatSource[]}
export type ChatJob = {job:Job; match:Match; saved:boolean; careers_url:string|null}
export type JobPage<T> = {items:T[];total:number;next:number|null}
export type ChatResults = JobPage<ChatJob> & Partial<SearchSummary>
export type Focus = 'profile'|'stretch'|'skills'|'interview'|'interview_sources'|'plan'|'resume'|'job'
export type ChatPending = {id:string;kind:'profile';fields:Partial<Profile>} |
  {id:string;kind?:'application';job_id:string;title:string;fields:{status:string;applied_on?:string;assessment_on?:string;interview_on?:string}}
export type ChatThread = {id:string;title:string;updated_at:string}
export const chatQuery = (thread:string|null) => thread ? `?thread=${encodeURIComponent(thread)}` : ''
export type ChatSession = {id:string|null;messages:ChatMessage[];searched:boolean;results:ChatResults;selected:string|null;filters:Record<string,unknown>;pending?:ChatPending|null}
type ChatEvent = {type:'progress'; label:string} | {type:'delta';text:string} |
  ({type:'done'} & Omit<ChatSession,'results'> & {results:ChatResults|null}) | {type:'error';detail:string;status:number}

export class ChatError extends Error {
  constructor(message:string, readonly status:number) { super(message) }
}
export async function streamChat(message:string, jobId:string|null, receive:(event:ChatEvent)=>void, signal:AbortSignal, confirm?:"approve"|"cancel", confirmationId?:string, focus?:Focus, thread:string|null=null) {
  const response = await fetch('/api/chat'+chatQuery(thread),{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({message,job_id:jobId,confirm,confirmation_id:confirmationId,focus}),signal})
  if (!response.ok) {
    const data = await response.json().catch(()=>null)
    throw new ChatError(typeof data?.detail==='string'?data.detail:'Chat could not start. Try again.',response.status)
  }
  if (!response.body) throw new Error('Chat could not start. Try again.')
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader()
  let pending = '', finished = false
  try {
    for (;;) {
      const {done,value} = await reader.read()
      if (done) break
      pending += value
      const lines = pending.split('\n')
      pending = lines.pop() ?? ''
      for (const line of lines) {
        if (!line) continue
        const item = JSON.parse(line) as ChatEvent
        if (item.type==='error') throw new ChatError(item.detail,item.status)
        if (item.type==='done') finished=true
        receive(item)
      }
    }
    if (!finished) throw new Error('The reply ended early. Send your message again to retry.')
  } finally {
    await reader.cancel().catch(()=>undefined)
    reader.releaseLock()
  }
}
