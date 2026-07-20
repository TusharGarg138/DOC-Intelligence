import { useState } from 'react'
import { Send } from 'lucide-react'
import { askQuestion } from '../services/api.js'

export default function ChatWindow({ activeDocId, messages, setMessages, setCitations, setShowCitations }) {
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const submit = async (event) => {
    event?.preventDefault()
    const trimmed = question.trim()
    if (!trimmed || !activeDocId || loading) return
    setQuestion('')
    setLoading(true)
    setError('')
    setMessages((items) => [...items, { role: 'user', text: trimmed }])
    try {
      const response = await askQuestion(activeDocId, trimmed)
      setMessages((items) => [
        ...items,
        {
          role: 'assistant',
          text: response.data.answer,
          citations: response.data.citations,
        },
      ])
      setCitations(response.data.citations)
      setShowCitations(true)
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not answer the question')
    } finally {
      setLoading(false)
    }
  }

  if (!activeDocId) {
    return <div className="flex h-full items-center justify-center text-gray-600">Upload any PDF and start asking questions</div>
  }

  return (
    <div className="flex h-full flex-col">
      <div className="flex-1 space-y-4 overflow-y-auto p-5">
        {messages.length === 0 && (
          <div className="rounded-md border border-gray-200 p-4 text-sm text-gray-600">
            Ask a question about the selected document.
          </div>
        )}
        {messages.map((message, index) => (
          <div key={`${message.role}-${index}`} className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={message.role === 'user' ? 'max-w-2xl rounded-md bg-blue-600 px-4 py-3 text-white' : 'max-w-2xl rounded-md border border-gray-200 bg-white px-4 py-3 text-gray-900'}>
              <p className="whitespace-pre-wrap text-sm leading-6">{message.text}</p>
              {message.role === 'assistant' && (
                <button
                  type="button"
                  className="mt-3 rounded-md border border-gray-200 px-3 py-1 text-xs font-medium text-blue-600 hover:bg-blue-50"
                  onClick={() => {
                    setCitations(message.citations || [])
                    setShowCitations(true)
                  }}
                >
                  Sources ({message.citations?.length || 0})
                </button>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="rounded-md border border-gray-200 bg-white px-4 py-3 text-gray-600">
              <span className="inline-flex gap-1">
                <span className="animate-bounce">.</span>
                <span className="animate-bounce delay-100">.</span>
                <span className="animate-bounce delay-200">.</span>
              </span>
            </div>
          </div>
        )}
      </div>
      {error && <p className="px-5 pb-2 text-sm text-red-600">{error}</p>}
      <form className="flex gap-2 border-t border-gray-200 p-4" onSubmit={submit}>
        <input
          className="min-w-0 flex-1 rounded-md border border-gray-300 px-3 py-2 text-sm outline-none focus:border-blue-600"
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Ask about this document"
          disabled={!activeDocId || loading}
        />
        <button
          type="submit"
          className="inline-flex items-center gap-2 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white disabled:bg-gray-300"
          disabled={!activeDocId || loading}
        >
          <Send className="h-4 w-4" aria-hidden="true" />
          Ask
        </button>
      </form>
    </div>
  )
}

