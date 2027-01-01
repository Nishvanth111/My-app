const BASE = import.meta.env.VITE_API_BASE_URL || ''

export async function api(path, options = {}) {
  const res = await fetch(`${BASE}/api/v1${path}`, options)
  const body = await res.json().catch(() => null)
  if (!res.ok) throw new Error(body?.error?.message || `Request failed (${res.status})`)
  if (body === null) throw new Error('The server did not return JSON')
  return body
}

export async function localAssets() {
  const res = await fetch('/assets/manifest.json')
  if (!res.ok) throw new Error('manifest.json not found')
  const { files } = await res.json()
  return files.map((f) => ({ ...f, url: `/assets/${f.path}` }))
}
