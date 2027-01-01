import { useEffect, useState } from 'react'
const BASE = import.meta.env.VITE_WS_BASE_URL || `${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}`

export default function useTelemetry() {
  const [status, setStatus] = useState('connecting')
  const [rows, setRows] = useState([])
  useEffect(() => {
    let ws, retry, stale, delay = 1000, closed = false
    const watch = () => { clearTimeout(stale); stale = setTimeout(() => setStatus('stale'), 15000) }
    const connect = () => {
      ws = new WebSocket(`${BASE}/api/v1/ws/telemetry`)
      ws.onopen = () => {
        delay = 1000; setStatus('live'); watch()
        ws.send(JSON.stringify({ type: 'subscribe', project_id: import.meta.env.VITE_PROJECT_ID, subsystem_ids: [] }))
      }
      ws.onmessage = (e) => {
        let m
        try { m = JSON.parse(e.data) } catch { return }
        setStatus('live'); watch()
        if (m.type === 'telemetry') setRows((r) => [m, ...r].slice(0, 100))
      }
      ws.onclose = () => {
        clearTimeout(stale)
        if (closed) return
        setStatus('reconnecting')
        retry = setTimeout(connect, delay)
        delay = Math.min(delay * 2, 30000)
      }
    }
    connect()
    return () => { closed = true; clearTimeout(retry); clearTimeout(stale); ws.close() }
  }, [])
  return { status, rows }
}
