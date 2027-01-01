import { Routes, Route } from 'react-router-dom'
import AppShell from '../layouts/AppShell.jsx'
import Dashboard from '../pages/Dashboard.jsx'
import Files from '../pages/Files.jsx'
import Workspace from '../pages/Workspace.jsx'
import Generation from '../pages/Generation.jsx'
import Telemetry from '../pages/Telemetry.jsx'

const pending = ['projects', 'subsystems', 'simulations', 'analytics', 'integration', 'reports', 'settings']

export default function App() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route index element={<Dashboard />} />
        <Route path="files" element={<Files />} />
        <Route path="workspace" element={<Workspace />} />
        <Route path="generation" element={<Generation />} />
        <Route path="telemetry" element={<Telemetry />} />
        {pending.map((p) => <Route key={p} path={p} element={<><h1 className="cap">{p}</h1><p>Not built yet.</p></>} />)}
        <Route path="*" element={<p>Page not found.</p>} />
      </Route>
    </Routes>
  )
}
