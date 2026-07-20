import { useState } from 'react'
import { RefreshCw } from 'lucide-react'
import { deleteSummaryCache, getSummary } from '../services/api.js'

const Chip = ({ children, className }) => (
  <span className={`rounded-md px-3 py-1 text-sm ${className}`}>{children}</span>
)

export default function SummaryPanel({ activeDocId }) {
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const load = async (regenerate = false) => {
    if (!activeDocId) return
    setLoading(true)
    setError('')
    try {
      if (regenerate) await deleteSummaryCache(activeDocId)
      const response = await getSummary(activeDocId)
      setSummary(response.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not generate summary')
    } finally {
      setLoading(false)
    }
  }

  if (!activeDocId) return <div className="p-5 text-gray-600">Select a document to summarize it.</div>

  return (
    <div className="h-full overflow-y-auto p-5">
      <div className="mb-5 flex items-center justify-between gap-3">
        <h2 className="text-lg font-semibold text-gray-900">Summary</h2>
        {summary && (
          <button
            type="button"
            className="inline-flex items-center gap-2 rounded-md border border-gray-300 px-3 py-2 text-sm text-gray-700 hover:bg-gray-50"
            onClick={() => load(true)}
            disabled={loading}
          >
            <RefreshCw className="h-4 w-4" aria-hidden="true" />
            Regenerate
          </button>
        )}
      </div>
      {!summary && !loading && (
        <button className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white" onClick={() => load(false)}>
          Generate Summary
        </button>
      )}
      {loading && <div className="space-y-3">{[1, 2, 3, 4].map((i) => <div key={i} className="h-16 animate-pulse rounded-md bg-gray-100" />)}</div>}
      {error && <p className="text-sm text-red-600">{error}</p>}
      {summary && !loading && (
        <div className="space-y-6">
          <section>
            <h3 className="mb-2 text-sm font-semibold text-gray-900">Overview</h3>
            <p className="text-sm leading-6 text-gray-600">{summary.overview}</p>
          </section>
          <section>
            <h3 className="mb-2 text-sm font-semibold text-gray-900">Highlights</h3>
            <div className="flex flex-wrap gap-2">{summary.highlights.map((item) => <Chip key={item} className="bg-blue-100 text-blue-800">{item}</Chip>)}</div>
          </section>
          <section>
            <h3 className="mb-2 text-sm font-semibold text-gray-900">Key Details</h3>
            <div className="flex flex-wrap gap-2">{summary.key_details.map((item) => <Chip key={item} className="bg-gray-100 text-gray-800">{item}</Chip>)}</div>
          </section>
          <section>
            <h3 className="mb-2 text-sm font-semibold text-gray-900">Takeaways</h3>
            <div className="flex flex-wrap gap-2">{summary.takeaways.map((item) => <Chip key={item} className="bg-green-100 text-green-800">{item}</Chip>)}</div>
          </section>
        </div>
      )}
    </div>
  )
}

