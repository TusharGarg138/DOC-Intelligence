import { useEffect, useState } from 'react'

const names = {
  faithfulness: 'Faithfulness',
  answer_relevancy: 'Answer Relevancy',
  context_precision: 'Context Precision',
}

export default function MetricsPanel() {
  const [scores, setScores] = useState(null)

  useEffect(() => {
    fetch('/evaluation/results_latest.json')
      .then((response) => (response.ok ? response.json() : null))
      .then((data) => setScores(data?.scores || null))
      .catch(() => setScores(null))
  }, [])

  return (
    <section className="border-t border-gray-200 p-4">
      <h2 className="mb-3 text-sm font-semibold text-gray-900">Quality</h2>
      {!scores && <p className="text-xs text-gray-600">Run evaluation/run_ragas.py to see quality metrics</p>}
      {scores && (
        <div className="space-y-3">
          {Object.entries(names).map(([key, label]) => {
            const value = Number(scores[key] || 0)
            return (
              <div key={key}>
                <div className="mb-1 flex justify-between text-xs text-gray-600">
                  <span>{label}</span>
                  <span>{value.toFixed(2)}</span>
                </div>
                <div className="h-2 rounded bg-gray-100">
                  <div className="h-2 rounded bg-blue-600" style={{ width: `${Math.min(value * 100, 100)}%` }} />
                </div>
              </div>
            )
          })}
          <p className="text-xs text-gray-600">Quality scores from last RAGAS evaluation</p>
        </div>
      )}
    </section>
  )
}

