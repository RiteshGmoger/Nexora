import { ChevronDown } from 'lucide-react'
import { lazy, Suspense, createContext, useContext, useState } from 'react'
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router'
import { type Person, send, useAction, useData } from '@/api'
import { ActionLink, Brand, Entrance, Feedback, Wait } from './shared'
import { StudentTools } from './chat'
import { Button } from './ui/button'
import { DropdownMenu, MenuLink } from './ui/dropdown-menu'

const ReminderInbox = lazy(() => import('./reminder-inbox').then(module => ({ default: module.ReminderInbox })))
const Account = createContext<{user:Person;reload:()=>void;chatPath:string}|null>(null)
export function useAccount() {
  const account = useContext(Account)
  if (!account) throw new Error('Workspace session missing')
  return account
}

export function Workspace() {
  const session = useData<Person>('/auth/me')
  const action = useAction()
  const navigate = useNavigate()
  const location = useLocation()
  const [chatSearch,setChatSearch]=useState('')
  const isChat = /^\/workspace\/?$/.test(location.pathname)
  if(isChat&&chatSearch!==location.search)setChatSearch(location.search)
  if (!session.data) {
    return <div className="public dark-landing sign-in-state"><Brand light/>
      {session.loading?<Wait loading error="">{null}</Wait>:<><h1>Open your workspace.</h1><p>{session.error}</p><div className="actions"><ActionLink to="/login">Sign in</ActionLink><ActionLink to="/demo" quiet>Open demo</ActionLink></div></>}
    </div>
  }
  const user = session.data
  const chatPath='/workspace'+chatSearch
  const preparing=/^\/workspace\/(roadmap|interview|coach)/.test(location.pathname)
  return <Account.Provider value={{user,reload:session.reload,chatPath}}><div className={isChat?'chat-shell':'workspace student-workspace'}>
    <a className="skip-link" href="#workspace-content">Skip to content</a>
    <header className="chat-site-header"><Brand to={chatPath}/>
      <nav className="student-nav" aria-label="Student workspace">
        <NavLink end to={chatPath}>Chat</NavLink>
        <NavLink to="/workspace/opportunities">Find jobs</NavLink>
        <NavLink to="/workspace/applications">Saved</NavLink>
        <DropdownMenu align="start" trigger={<Button size="sm" variant="ghost" className={preparing?'active':''}>Prepare <ChevronDown size={14}/></Button>}>
          <MenuLink to="/workspace/roadmap">My study plan</MenuLink>
          <MenuLink to="/workspace/interview">Interview practice</MenuLink>
          <MenuLink to="/workspace/coach">Improve my resume</MenuLink>
        </DropdownMenu>
      </nav>
      <div className="chat-header-actions">
        {user.demo&&<Link to="/demo" className="demo-indicator"><span/> Demo</Link>}
        <Suspense fallback={null}><ReminderInbox key={user.id+location.pathname}/></Suspense>
        <StudentTools busy={action.busy} onSignOut={()=>void action.run(async()=>{await send('/auth/logout','POST');navigate('/')})}/>
      </div>
    </header>
    {isChat?<main id="workspace-content" className="chat-main"><Feedback error={action.error}/><Outlet key={user.id}/></main>:
      <main id="workspace-content" className="workspace-content"><Feedback error={action.error}/><Entrance id={location.pathname}><Outlet/></Entrance></main>}
  </div></Account.Provider>
}
