import useTelemetry from '../hooks/useTelemetry.js'
const cols = ['timestamp', 'sensor_id', 'subsystem_id', 'variable', 'value', 'unit', 'data_origin']
export default function Telemetry() {
  const { status, rows } = useTelemetry()
  return (
    <>
      <h1>Telemetry</h1>
      <p role="status">Connection: {status}</p>
      {rows.length === 0 ? <p>No data received yet.</p> : (
        <table><thead><tr>{cols.map((c) => <th key={c}>{c.replace('_', ' ')}</th>)}</tr></thead>
          <tbody>{rows.map((r) => <tr key={r.seq}>{cols.map((c) => <td key={c}>{r[c] ?? 'missing'}</td>)}</tr>)}</tbody></table>
      )}
    </>
  )
}
