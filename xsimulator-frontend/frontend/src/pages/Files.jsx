import { useState } from 'react'
import FileDrop from '../components/FileDrop.jsx'
import useAsync from '../hooks/useAsync.js'
import { api, localAssets } from '../services/api.js'

export default function Files() {
  const { data = [], error } = useAsync(localAssets)
  const [file, setFile] = useState(null)
  const [query, setQuery] = useState('')
  const [message, setMessage] = useState('')
  const [units, setUnits] = useState('mm')
  const [up, setUp] = useState('z')

  async function upload() {
    const body = new FormData()
    Object.entries({ file, project_id: import.meta.env.VITE_PROJECT_ID || '', units, up_axis: up }).forEach(([k, v]) => body.append(k, v))
    setMessage('Uploading…')
    try { await api('/files/upload', { method: 'POST', body }); setMessage('Uploaded') }
    catch (e) { setMessage(e.message) }
  }

  return (
    <>
      <h1>Files</h1>
      <div className="row">
        <FileDrop label="Drop a file to upload" accept=".pdf,.png,.jpg,.jpeg,.csv,.json,.glb,.gltf,.stl,.obj,.step,.stp" file={file} onFile={setFile} />
        <label>Model units <select value={units} onChange={(e) => setUnits(e.target.value)}><option>mm</option><option>cm</option><option>m</option></select></label>
        <label>Up axis <select value={up} onChange={(e) => setUp(e.target.value)}><option>z</option><option>y</option></select></label>
        <button disabled={!file} onClick={upload}>Upload</button>
        <span role="status">{message}</span>
      </div>
      <h2>Files in public/assets</h2>
      <input placeholder="Search by name or subsystem" value={query} onChange={(e) => setQuery(e.target.value)} />
      {error && <p role="alert">{error}</p>}
      {data.length === 0 ? <p>No files listed yet. Add them to public/assets and manifest.json.</p> : (
        <table><thead><tr><th>Name</th><th>Subsystem</th><th>Path</th></tr></thead><tbody>
          {data.filter((f) => `${f.name} ${f.subsystem}`.toLowerCase().includes(query.toLowerCase())).map((f) =>
            <tr key={f.path}><td><a href={f.url} download>{f.name}</a></td><td>{f.subsystem}</td><td>{f.path}</td></tr>)}
        </tbody></table>
      )}
    </>
  )
}
