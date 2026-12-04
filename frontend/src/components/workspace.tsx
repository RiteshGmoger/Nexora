import { Activity, BriefcaseBusiness, ChevronDown, ChevronRight, Compass, FileText, LayoutGrid, LogOut, Map, Menu, Mic, Search, Settings2, Sparkles, Target, X } from 'lucide-react'
import { lazy, Suspense, useState, createContext, useContext, useEffect, useRef } from 'react'
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router'
import { type Person, send, useAction, useData } from '@/api'
import { ActionLink, Brand, Entrance, Feedback, Wait } from './shared'
import { ChatDock, StudentTools } from './chat'
import { Button } from './ui/button'

const ReminderInbox = lazy(() => import('./reminder-inbox').then(module => ({ default: module.ReminderInbox })))

const navigation = [
  {label:'Overview',path:'overview',icon:LayoutGrid},
  {label:'My profile & resume',path:'profile',icon:FileText},
  {label:'Explore careers',path:'career',icon:Compass},
  {label:'Find jobs',path:'opportunities',icon:Search},
  {label:'Check my skills',path:'gaps',icon:Target},
  {label:'My preparation plan',path:'roadmap',icon:Map},
  {label:'Applications',path:'applications',icon:BriefcaseBusiness},
  {label:'Improve my resume',path:'coach',icon:Sparkles},
  {label:'Interview practice',path:'interview',icon:Mic},
  {label:'Settings',path:'settings',icon:Settings2},
]
const Account = createContext<{user:Person;reload:()=>void}|null>(null)
export function useAccount() {
  const account = useContext(Account)
  if (!account) throw new Error('Workspace session missing')
  return account
}
export function Workspace() {
  const session = useData<Person>('/auth/me')
  const [menu,setMenu] = useState(false)
  const menuTrigger = useRef<HTMLButtonElement>(null)
  const menuClose = useRef<HTMLButtonElement>(null)
  const action = useAction()
  const navigate = useNavigate()
  const location = useLocation()
  const current = navigation.find(x=>x.path === (location.pathname.split('/')[2] || ''))?.label || 'Workspace'
  function closeMenu() {
    setMenu(false)
    menuTrigger.current?.focus()
  }
  useEffect(() => {
    if (!menu) return
    menuClose.current?.focus()
    function onKey(event: KeyboardEvent) {
      if (event.key === 'Escape') closeMenu()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [menu])
  if (!session.data) {
    return <div className="public dark-landing sign-in-state"><Brand light/>
      {session.loading?<Wait loading error="">{null}</Wait>:<><h1>Open your workspace.</h1><p>{session.error}</p><div className="actions"><ActionLink to="/login">Sign in</ActionLink><ActionLink to="/demo" quiet>Open demo</ActionLink></div></>}
    </div>
  }
  const user = session.data
  if (/^\/workspace\/?$/.test(location.pathname)) {
    return <Account.Provider value={{user,reload:session.reload}}><main className="chat-shell">
      <header className="chat-site-header"><Brand/><div className="chat-header-actions">
        {user.demo&&<Link to="/demo" className="demo-indicator"><span/> Demo</Link>}
        <Link className="chat-applications-link" to="/workspace/applications">My applications</Link>
        <Suspense fallback={null}><ReminderInbox key={user.id}/></Suspense>
        <StudentTools/>
        <Button size="icon" variant="ghost" title="Sign out" aria-label="Sign out" disabled={action.busy}
          onClick={()=>void action.run(async()=>{await send('/auth/logout','POST');navigate('/')})}><LogOut size={17}/></Button>
      </div></header>
      <Feedback error={action.error}/><Outlet key={user.id}/>
    </main></Account.Provider>
  }
  const initials = user.name.split(/\s+/).slice(0,2).map(n=>n[0]).join('')
  return <Account.Provider value={{user,reload:session.reload}}><div className="workspace">
    <a className="skip-link" href="#workspace-content">Skip to content</a>
    <aside className={'sidebar '+(menu?'is-open':'')} id="workspace-sidebar"><div className="sidebar-brand"><Brand/><Button ref={menuClose} size="icon" variant="ghost" className="mobile-only" aria-label="Close navigation" onClick={closeMenu}><X size={18}/></Button></div>
      <div className="workspace-switch"><div className="avatar compact"><Activity size={16}/></div><span><strong>Student workspace</strong><small>{user.demo?'Synthetic demo':'Personal workspace'}</small></span></div>
      <nav aria-label="Student workspace"><NavLink end to="/workspace"><Sparkles size={17}/> AI Chat</NavLink>{navigation.map(({label,path,icon:Icon},index)=><div key={label}>{[1,4,7,9].includes(index)&&<div className="nav-divider"/>}<NavLink end={!path} to={'/workspace'+(path?'/'+path:'')} onClick={()=>{if (menu) closeMenu()}}><Icon size={17}/>{label}</NavLink></div>)}</nav>
      <div className="sidebar-user"><div className="avatar">{initials}</div><span><strong>{user.name}</strong><small>{user.demo?'Demo student':user.email}</small></span><Button size="icon" variant="ghost" title="Sign out" aria-label="Sign out" disabled={action.busy} onClick={()=>void action.run(async()=>{await send('/auth/logout','POST');navigate('/')})}><LogOut size={16}/></Button></div>
    </aside>
    {menu&&<Button className="mobile-overlay" aria-label="Dismiss navigation" tabIndex={-1} onClick={closeMenu}/>}
    <div className="workspace-body"><header className="topbar">
      <div className="breadcrumb"><Button ref={menuTrigger} className="mobile-only" variant="ghost" size="icon" aria-label="Open navigation" onClick={()=>setMenu(true)} aria-expanded={menu} aria-controls="workspace-sidebar"><Menu size={19}/></Button><span>Workspace</span><ChevronRight size={14}/><strong>{current}</strong></div>
      <div className="top-actions">{user.demo&&<Link to="/demo" className="demo-indicator"><span/> Demo mode <ChevronDown size={13}/></Link>}
        <Suspense fallback={<span className="size-[37px]" aria-hidden="true"/>}><ReminderInbox key={location.pathname + location.search}/></Suspense>
      </div>
    </header><main id="workspace-content" className="workspace-content"><Feedback error={action.error}/><Entrance id={location.pathname}><Outlet/></Entrance></main></div>
    <ChatDock/></div></Account.Provider>
}
