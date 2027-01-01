import { useEffect, useState } from 'react'
import Viewer from '../three/Viewer.jsx'
import FileDrop from '../components/FileDrop.jsx'
import useAsync from '../hooks/useAsync.js'
import { localAssets } from '../services/api.js'

const extOf = (name) => name.split('.').pop().toLowerCase()
const isModel = (name) => ['glb', 'gltf', 'stl', 'obj'].includes(extOf(name))

export default function Workspace() {
  const { data = [], error } = useAsync(localAssets)
  const [picked, setPicked] = useState(null)
  const [file, setFile] = useState(null)
  const [units, setUnits] = useState('mm')
  const [up, setUp] = useState('z')
  const [url, setUrl] = useState(null)
  useEffect(() => {
    if (!file) return setUrl(null)
    const u = URL.createObjectURL(file)
    setUrl(u)
    return () => URL.revokeObjectURL(u)
  }, [file])

  const model = file && url && isModel(file.name) ? { url, ext: extOf(file.name), units, up_axis: up }
    : picked ? { ...picked, ext: extOf(picked.path) } : null

  return (
    <>
      <h1>3D workspace</h1>
      <div className="row">
        <FileDrop label="Drop a GLB, STL or OBJ file" accept=".glb,.gltf,.stl,.obj" file={file} onFile={setFile} />
        <label>STL/OBJ units <select value={units} onChange={(e) => setUnits(e.target.value)}><option>mm</option><option>cm</option><option>m</option></select></label>
        <label>Up axis <select value={up} onChange={(e) => setUp(e.target.value)}><option>z</option><option>y</option></select></label>
        {data.filter((f) => isModel(f.path)).map((f) => <button key={f.path} onClick={() => { setFile(null); setPicked(f) }}>{f.name}</button>)}
      </div>
      {error && <p role="alert">{error}</p>}
      <Viewer model={model} />
      <p>Grid squares are 0.1 m.</p>
    </>
  )
}
