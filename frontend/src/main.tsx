import { createRoot } from 'react-dom/client'
import { BrowserRouter, Link, Outlet, Route, Routes, useLocation } from 'react-router'
import { lazy, Suspense, useEffect } from 'react'
import { MotionConfig } from 'motion/react'
import '@fontsource-variable/geist'
import './styles.css'
import './chat.css'
import { AuthPage, DemoPage, Landing, ShowcasePage } from './components/public'
import { Workspace } from './components/workspace'
import { Overview } from './pages/overview'
import { ProfilePage, Settings } from './pages/profile'
import { JobDetail, Opportunities } from './pages/opportunities'
import { CareerPage, GapPage, RoadmapPage } from './pages/preparation'
import { CareerChat, GuestChat } from './components/chat'
import { useData, type Person } from './api'
import { Navigate } from 'react-router'
import { Wait } from './components/shared'

const ApplicationsPage = lazy(() => import('./pages/activity').then(module => ({ default: module.ApplicationsPage })))
const CoachPage = lazy(() => import('./pages/activity').then(module => ({ default: module.CoachPage })))
const InterviewPage = lazy(() => import('./pages/activity').then(module => ({ default: module.InterviewPage })))

function ActivityRoutes() {
  return <Suspense fallback={<Wait loading error="">{null}</Wait>}><Outlet/></Suspense>
}

function ScrollOnRoute() {
  const {pathname,hash}=useLocation()
  useEffect(()=>{
    if(!hash)window.scrollTo(0,0)
  },[pathname,hash])
  return null
}
function Home() {
  const session=useData<Person>('/auth/me')
  return session.data?<Navigate to="/workspace" replace/>:<GuestChat/>
}

function App() {
  return <MotionConfig reducedMotion="user"><BrowserRouter><ScrollOnRoute/><Routes>
    <Route index element={<Home/>}/><Route path="/about" element={<Landing/>}/><Route path="/showcase" element={<ShowcasePage/>}/><Route path="/demo" element={<DemoPage/>}/>
    <Route path="/signup" element={<AuthPage key="signup" register/>}/><Route path="/login" element={<AuthPage key="login" register={false}/>}/>
    <Route path="/workspace" element={<Workspace/>}>
      <Route index element={<CareerChat/>}/><Route path="overview" element={<Overview/>}/><Route path="profile" element={<ProfilePage/>}/><Route path="career" element={<CareerPage/>}/>
      <Route path="opportunities" element={<Opportunities/>}/><Route path="opportunities/:id" element={<JobDetail/>}/>
      <Route path="gaps" element={<GapPage/>}/><Route path="roadmap" element={<RoadmapPage/>}/>
      <Route element={<ActivityRoutes/>}>
        <Route path="applications" element={<ApplicationsPage/>}/><Route path="coach" element={<CoachPage/>}/><Route path="interview" element={<InterviewPage/>}/>
      </Route>
      <Route path="settings" element={<Settings/>}/>
    </Route>
    <Route path="*" element={<main className="sign-in-state"><h1>Page not found.</h1><Link to="/">Return to Nexora</Link></main>}/>
  </Routes></BrowserRouter></MotionConfig>
}

createRoot(document.getElementById('root')!).render(<App/>)
