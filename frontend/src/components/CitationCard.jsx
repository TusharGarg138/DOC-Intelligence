export default function CitationCard({ citation }) {
  const score = Number(citation.relevance_score || 0)
  const color =
    score > 0.8 ? 'bg-green-500' : score >= 0.5 ? 'bg-yellow-500' : 'bg-red-500'
  const snippet = citation.snippet?.length > 180
    ? `${citation.snippet.slice(0, 180)}...`
    : citation.snippet

  return (
    <article className="rounded-md border border-gray-200 bg-white p-3">
      <div className="flex items-center justify-between gap-3">
        <h3 className="text-sm font-semibold text-gray-900">Page {citation.page_number}</h3>
        <span className="text-xs text-gray-600">{Math.round(score * 100)}%</span>
      </div>
      <div className="mt-2 h-2 rounded bg-gray-100">
        <div className={`h-2 rounded ${color}`} style={{ width: `${Math.max(score * 100, 4)}%` }} />
      </div>
      <p className="mt-3 text-sm italic text-gray-600">{snippet}</p>
    </article>
  )
}

