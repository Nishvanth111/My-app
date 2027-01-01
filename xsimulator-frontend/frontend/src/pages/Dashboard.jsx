import useAsync from '../hooks/useAsync.js'
import { api, localAssets } from '../services/api.js'
export default function Dashboard() {
  const health = useAsync(() => api('/health'))
  const assets = useAsync(localAssets)
  return (
    <>
      <h1>Dashboard</h1>
      <table><tbody>
        <tr><th>Backend</th><td>{health.loading ? 'Checking…' : health.error ? 'Not connected' : health.data.status}</td></tr>
        <tr><th>Local files listed</th><td>{assets.data?.length ?? '–'}</td></tr>
      </tbody></table>
      <p>Project, subsystem and simulation counts appear once their pages are built.</p>
    </>
  )
}
