import { useRef, useState } from 'react'
import { Upload } from 'lucide-react'
import { uploadPDF } from '../services/api.js'

export default function UploadZone({ onUploaded }) {
  const inputRef = useRef(null)
  const [fileName, setFileName] = useState('')
  const [status, setStatus] = useState('idle')
  const [progress, setProgress] = useState(0)
  const [error, setError] = useState('')

  const sendFile = async (file) => {
    if (!file) return
    setFileName(file.name)
    setStatus('uploading')
    setProgress(0)
    setError('')
    try {
      const response = await uploadPDF(file, (event) => {
        if (!event.total) return
        setProgress(Math.round((event.loaded * 100) / event.total))
      })
      setStatus('success')
      setProgress(100)
      onUploaded(response.data)
    } catch (err) {
      setStatus('error')
      setError(err.response?.data?.detail || 'Upload failed')
    }
  }

  return (
    <div>
      <button
        type="button"
        className="flex min-h-36 w-full flex-col items-center justify-center rounded-md border border-dashed border-gray-300 bg-white p-4 text-center hover:border-blue-600"
        onClick={() => inputRef.current?.click()}
        onDrop={(event) => {
          event.preventDefault()
          sendFile(event.dataTransfer.files?.[0])
        }}
        onDragOver={(event) => event.preventDefault()}
      >
        <Upload className="mb-2 h-6 w-6 text-blue-600" aria-hidden="true" />
        <span className="text-sm font-medium text-gray-900">
          {fileName || 'Drop a PDF or browse'}
        </span>
        <span className="mt-1 text-xs text-gray-600">
          Supports any PDF - research papers, legal docs, textbooks, reports
        </span>
      </button>
      <input
        ref={inputRef}
        className="hidden"
        type="file"
        accept="application/pdf"
        onChange={(event) => sendFile(event.target.files?.[0])}
      />
      {status === 'uploading' && (
        <div className="mt-3 h-2 rounded bg-gray-100">
          <div className="h-2 rounded bg-blue-600" style={{ width: `${progress}%` }} />
        </div>
      )}
      {status === 'success' && <p className="mt-2 text-xs text-green-700">Upload complete</p>}
      {status === 'error' && <p className="mt-2 text-xs text-red-600">{error}</p>}
    </div>
  )
}

