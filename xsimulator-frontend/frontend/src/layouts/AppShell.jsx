import { NavLink, Outlet } from 'react-router-dom'
const nav = [['/', 'Dashboard'], ['/projects', 'Projects'], ['/subsystems', 'Subsystems'], ['/files', 'Files'], ['/workspace', '3D workspace'], ['/simulations', 'Simulations'], ['/analytics', 'Analytics'], ['/telemetry', 'Telemetry'], ['/generation', 'Model generation'], ['/integration', 'Integration'], ['/reports', 'Reports'], ['/settings', 'Settings']]
export default function AppShell() {
  return (
    <div className="shell">
      <nav><strong>XSIMULATOR</strong>{nav.map(([to, label]) => <NavLink key={to} to={to} end={to === '/'}>{label}</NavLink>)}</nav>
      <main><Outlet /></main>
    </div>
  )
}
