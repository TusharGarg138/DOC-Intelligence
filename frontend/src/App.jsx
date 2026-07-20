import { useEffect, useMemo, useState } from 'react'
import { FileText, LayoutDashboard, MessageSquare, PanelRightClose, ScrollText } from 'lucide-react'
import ChatWindow from './components/ChatWindow.jsx'
import CitationCard from './components/CitationCard.jsx'
import Dashboard from './components/Dashboard.jsx'
import MetricsPanel from './components/MetricsPanel.jsx'
import SummaryPanel from './components/SummaryPanel.jsx'
import UploadZone from './components/UploadZone.jsx'
import { getDocuments } from './services/api.js'

const tabs = [
  { id: 'chat', label: 'Chat', icon: MessageSquare },
  { id: 'summary', label: 'Summary', icon: ScrollText },
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
]

export default function App() {
  const [documents, setDocuments] = useState([])
  const [activeDocId, setActiveDocId] = useState(null)
  const [activeTab, setActiveTab] = useState('chat')
  const [messages, setMessages] = useState([])
  const [citations, setCitations] = useState([])
  const [showCitations, setShowCitations] = useState(false)
  const [error, setError] = useState('')

  const activeDoc = useMemo(
    () => documents.find((doc) => doc.doc_id === activeDocId),
    [documents, activeDocId]
  )

  const refreshDocuments = async () => {
    setError('')
    try {
      const response = await getDocuments()
      setDocuments(response.data)
      if (!activeDocId && response.data[0]) setActiveDocId(response.data[0].doc_id)
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not load documents')
    }
  }

  useEffect(() => {
    refreshDocuments()
  }, [])

  const selectDocument = (docId) => {
    setActiveDocId(docId)
    setMessages([])
    setCitations([])
    setShowCitations(false)
  }

  return (
    <main className={`grid h-screen overflow-hidden bg-white ${showCitations ? 'grid-cols-[240px_minmax(0,1fr)_300px]' : 'grid-cols-[240px_minmax(0,1fr)]'}`}>
      <aside className="flex min-h-0 flex-col border-r border-gray-200">
        <div className="border-b border-gray-200 p-4">
          <h1 className="text-base font-semibold text-gray-900">Doc Intelligence</h1>
          <p className="mt-1 text-xs text-gray-600">Ask, summarize, extract.</p>
        </div>
        <div className="p-4">
          <UploadZone
            onUploaded={(doc) => {
              refreshDocuments()
              setActiveDocId(doc.doc_id)
              setMessages([])
            }}
          />
        </div>
        {error && <p className="px-4 text-xs text-red-600">{error}</p>}
        <nav className="min-h-0 flex-1 overflow-y-auto px-3 pb-4">
          <h2 className="mb-2 px-1 text-xs font-semibold uppercase text-gray-600">Documents</h2>
          <div className="space-y-2">
            {documents.map((doc) => (
              <button
                key={doc.doc_id}
                type="button"
                className={`flex w-full items-start gap-2 rounded-md p-2 text-left hover:bg-gray-50 ${doc.doc_id === activeDocId ? 'bg-blue-50 text-blue-800' : 'text-gray-700'}`}
                onClick={() => selectDocument(doc.doc_id)}
              >
                <FileText className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
                <span className="min-w-0">
                  <span className="block truncate text-sm font-medium">{doc.filename}</span>
                  <span className="text-xs text-gray-600">{doc.page_count} pages, {doc.chunk_count} chunks</span>
                </span>
              </button>
            ))}
            {documents.length === 0 && <p className="px-1 text-sm text-gray-600">No documents uploaded yet.</p>}
          </div>
        </nav>
        <MetricsPanel />
      </aside>

      <section className="flex min-h-0 flex-col">
        <header className="flex items-center justify-between border-b border-gray-200 px-5 py-3">
          <div className="min-w-0">
            <p className="truncate text-sm font-medium text-gray-900">{activeDoc?.filename || 'No document selected'}</p>
            <p className="text-xs text-gray-600">{activeDoc ? activeDoc.doc_id : 'Upload a PDF to begin'}</p>
          </div>
          <div className="flex rounded-md border border-gray-200 bg-white p-1">
            {tabs.map((tab) => {
              const Icon = tab.icon
              return (
                <button
                  key={tab.id}
                  type="button"
                  className={`inline-flex items-center gap-2 rounded px-3 py-1.5 text-sm ${activeTab === tab.id ? 'bg-blue-600 text-white' : 'text-gray-600 hover:bg-gray-50'}`}
                  onClick={() => setActiveTab(tab.id)}
                >
                  <Icon className="h-4 w-4" aria-hidden="true" />
                  {tab.label}
                </button>
              )
            })}
          </div>
        </header>
        <div className="min-h-0 flex-1">
          {activeTab === 'chat' && (
            <ChatWindow
              activeDocId={activeDocId}
              messages={messages}
              setMessages={setMessages}
              setCitations={setCitations}
              setShowCitations={setShowCitations}
            />
          )}
          {activeTab === 'summary' && <SummaryPanel activeDocId={activeDocId} />}
          {activeTab === 'dashboard' && <Dashboard activeDocId={activeDocId} />}
        </div>
      </section>

      {showCitations && <aside className="min-h-0 border-l border-gray-200 bg-gray-50">
        <div className="flex items-center justify-between border-b border-gray-200 bg-white p-4">
          <h2 className="text-sm font-semibold text-gray-900">Citations</h2>
          <button
            type="button"
            className="rounded-md p-1 text-gray-600 hover:bg-gray-100"
            onClick={() => setShowCitations(false)}
            title="Hide citations"
          >
            <PanelRightClose className="h-4 w-4" aria-hidden="true" />
          </button>
        </div>
        <div className="space-y-3 overflow-y-auto p-4">
          {citations.length === 0 && <p className="text-sm text-gray-600">Sources will appear after an answer.</p>}
          {citations.map((citation, index) => (
            <CitationCard key={`${citation.page_number}-${index}`} citation={citation} />
          ))}
        </div>
      </aside>}
    </main>
  )
}
