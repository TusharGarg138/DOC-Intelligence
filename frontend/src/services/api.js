import axios from 'axios'

const api = axios.create({ baseURL: 'http://localhost:8000' })

export const uploadPDF = (file, onUploadProgress) => {
  const form = new FormData()
  form.append('file', file)
  return api.post('/api/upload', form, { onUploadProgress })
}

export const askQuestion = (docId, question) =>
  api.post('/api/ask', { doc_id: docId, question })

export const getSummary = (docId) => api.get(`/api/summary/${docId}`)

export const getDashboard = (docId) => api.get(`/api/dashboard/${docId}`)

export const getDocuments = () => api.get('/api/documents')

export const deleteSummaryCache = (docId) =>
  api.delete(`/api/summary/${docId}/cache`)

