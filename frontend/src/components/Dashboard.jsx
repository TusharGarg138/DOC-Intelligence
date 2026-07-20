import { useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { getDashboard } from '../services/api.js'

export default function Dashboard({ activeDocId }) {
  const [dashboard, setDashboard] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const load = async () => {
    if (!activeDocId) return
    setLoading(true)
    setError('')
    try {
      const response = await getDashboard(activeDocId)
      setDashboard(response.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not extract data')
    } finally {
      setLoading(false)
    }
  }

  if (!activeDocId) return <div className="p-5 text-gray-600">Select a document to extract structured data.</div>

  const hasData = dashboard && (
    dashboard.metrics.length || dashboard.key_facts.length || dashboard.tables.length
  )

  return (
    <div className="h-full overflow-y-auto p-5">
      <div className="mb-5 flex items-center justify-between gap-3">
        <h2 className="text-lg font-semibold text-gray-900">Dashboard</h2>
        <button className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white" onClick={load} disabled={loading}>
          Extract Data & Charts
        </button>
      </div>
      {loading && <div className="space-y-3">{[1, 2, 3].map((i) => <div key={i} className="h-20 animate-pulse rounded-md bg-gray-100" />)}</div>}
      {error && <p className="text-sm text-red-600">{error}</p>}
      {dashboard && !loading && !hasData && (
        <p className="text-sm text-gray-600">No structured data found in this document - try asking questions instead</p>
      )}
      {hasData && !loading && (
        <div className="space-y-8">
          {dashboard.key_facts.length > 0 && (
            <section>
              <h3 className="mb-3 text-sm font-semibold text-gray-900">Key Facts</h3>
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                {dashboard.key_facts.map((fact, index) => (
                  <div key={`${fact.label}-${index}`} className="rounded-md border border-gray-200 bg-white p-3">
                    <p className="text-xs text-gray-600">{fact.label}</p>
                    <p className="mt-1 text-sm font-semibold text-gray-900">{fact.value}</p>
                  </div>
                ))}
              </div>
            </section>
          )}
          {dashboard.metrics.length > 0 && (
            <section>
              <h3 className="mb-3 text-sm font-semibold text-gray-900">Metrics</h3>
              <div className="mb-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                {dashboard.metrics.map((metric, index) => (
                  <div key={`${metric.name}-${index}`} className="rounded-md border border-gray-200 bg-white p-3">
                    <p className="text-xs text-gray-600">{metric.name}</p>
                    <p className="mt-1 text-xl font-semibold text-gray-900">{metric.value} <span className="text-sm font-normal text-gray-600">{metric.unit}</span></p>
                    <p className="mt-2 text-xs text-gray-600">{metric.context}</p>
                  </div>
                ))}
              </div>
              <div className="h-72 rounded-md border border-gray-200 bg-white p-4">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={dashboard.metrics}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="value" fill="#2563eb" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>
          )}
          {dashboard.tables.length > 0 && (
            <section className="space-y-5">
              <h3 className="text-sm font-semibold text-gray-900">Tables</h3>
              {dashboard.tables.map((table, index) => (
                <div key={`${table.title}-${index}`} className="overflow-x-auto">
                  <h4 className="mb-2 text-sm font-medium text-gray-900">{table.title}</h4>
                  <table className="w-full border-collapse text-left text-sm">
                    <thead>
                      <tr>{table.headers.map((header) => <th key={header} className="border border-gray-200 bg-gray-50 px-3 py-2">{header}</th>)}</tr>
                    </thead>
                    <tbody>
                      {table.rows.map((row, rowIndex) => (
                        <tr key={rowIndex} className={rowIndex % 2 ? 'bg-gray-50' : 'bg-white'}>
                          {row.map((cell, cellIndex) => <td key={cellIndex} className="border border-gray-200 px-3 py-2">{cell}</td>)}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ))}
            </section>
          )}
        </div>
      )}
    </div>
  )
}

