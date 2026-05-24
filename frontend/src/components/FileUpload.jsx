import React, { useRef, useState } from 'react'

export default function FileUpload({ file, onFile }) {
  const inputRef = useRef()
  const [drag, setDrag] = useState(false)

  const handle = (f) => {
    if (f && (f.name.toUpperCase().endsWith('.DRF') || f.name.toUpperCase().endsWith('.TXT'))) {
      onFile(f)
    } else if (f) {
      alert('Please upload a .DRF file')
    }
  }

  return (
    <div
      onClick={() => inputRef.current?.click()}
      onDragOver={e => { e.preventDefault(); setDrag(true) }}
      onDragLeave={() => setDrag(false)}
      onDrop={e => { e.preventDefault(); setDrag(false); handle(e.dataTransfer.files[0]) }}
      className={`card cursor-pointer border-dashed transition-all flex flex-col items-center justify-center py-8 gap-3
        ${drag ? 'border-track-gold bg-track-gold/5' : 'border-track-border hover:border-track-gold/60'}
        ${file ? 'border-track-green' : ''}`}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".drf,.DRF,.txt"
        className="hidden"
        onChange={e => handle(e.target.files[0])}
      />
      <div className="text-4xl">{file ? '✅' : '📂'}</div>
      {file ? (
        <>
          <div className="text-track-green font-bold">{file.name}</div>
          <div className="text-track-muted text-sm">{(file.size / 1024).toFixed(1)} KB · Click to change</div>
        </>
      ) : (
        <>
          <div className="text-track-muted text-sm font-bold uppercase tracking-wider">
            Drop DRF file here or click to browse
          </div>
          <div className="text-track-muted text-xs">Supports .DRF files from EquiSource / BRIS / DRF download</div>
        </>
      )}
    </div>
  )
}
