export default function FileDrop({ label, accept, file, onFile }) {
  return (
    <label className="drop" onDragOver={(e) => e.preventDefault()}
      onDrop={(e) => { e.preventDefault(); const f = e.dataTransfer.files[0]; if (f && accept.split(',').some((x) => f.name.toLowerCase().endsWith(x))) onFile(f) }}>
      <span>{file ? file.name : label}</span>
      <input type="file" accept={accept} onChange={(e) => onFile(e.target.files[0] || null)} />
    </label>
  )
}
