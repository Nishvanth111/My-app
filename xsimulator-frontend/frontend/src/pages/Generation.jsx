import { useEffect, useState } from 'react'
import FileDrop from '../components/FileDrop.jsx'
import { api } from '../services/api.js'

export default function Generation() {
  const [image, setImage] = useState(null)
  const [preview, setPreview] = useState(null)
  const [form, setForm] = useState({ subsystem_id: '', width: '', height: '', depth: '', unit: 'mm', material: '' })
  const [message, setMessage] = useState('')
  useEffect(() => {
    if (!image) return setPreview(null)
    const u = URL.createObjectURL(image)
    setPreview(u)
    return () => URL.revokeObjectURL(u)
  }, [image])
  const field = (name, label, type = 'text') => (
    <label>{label} <input type={type} min="0" value={form[name]} onChange={(e) => setForm({ ...form, [name]: e.target.value })} /></label>
  )
  async function submit() {
    const body = new FormData()
    body.append('reference_image', image)
    Object.entries(form).forEach(([k, v]) => body.append(k, v))
    try { const job = await api('/generation/jobs', { method: 'POST', body }); setMessage(`Job ${job.id}: ${job.state}`) }
    catch (e) { setMessage(e.message) }
  }
  return (
    <>
      <h1>Model generation</h1>
      <p>Results are preliminary AI meshes, not dimensionally validated CAD.</p>
      <FileDrop label="Drop a reference image (PNG or JPG)" accept=".png,.jpg,.jpeg" file={image} onFile={setImage} />
      {preview && <img className="preview" src={preview} alt="Reference" />}
      <div className="row">
        {field('subsystem_id', 'Subsystem ID')}{field('width', 'Width', 'number')}{field('height', 'Height', 'number')}{field('depth', 'Depth', 'number')}
        <label>Unit <select value={form.unit} onChange={(e) => setForm({ ...form, unit: e.target.value })}><option>mm</option><option>cm</option><option>m</option></select></label>
        {field('material', 'Material')}
      </div>
      <button disabled={!image || !form.subsystem_id} onClick={submit}>Request model</button>
      <p role="status">{message}</p>
    </>
  )
}
