# 📄 Document Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi)
![Gemini](https://img.shields.io/badge/Gemini-2.5%20Flash-4285F4)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector%20Database-success)
![RAG](https://img.shields.io/badge/RAG-Powered-orange)
![License](https://img.shields.io/badge/License-MIT-green)

> 🚀 An AI-powered **Document Intelligence Platform** that enables users to interact with PDF documents through natural language. Upload any PDF, ask questions, generate AI-powered summaries, and extract structured insights using **Retrieval-Augmented Generation (RAG)** powered by **Gemini 2.5 Flash** and **ChromaDB**.

---

## ✨ Features

- 📂 Upload PDF documents (up to 50 MB)
- 💬 Chat with documents using natural language
- 📝 AI-powered document summarization
- 🔍 Semantic search using vector embeddings
- 📊 Automatic dashboard with structured insights
- ⚡ Retrieval-Augmented Generation (RAG)
- 💾 Local vector storage using ChromaDB
- 📈 RAG evaluation using RAGAS
- 🚀 Fast and lightweight FastAPI backend

---

# 📸 Demo

> Replace the placeholders below with screenshots of your application.

| Upload Document | Chat with PDF | Dashboard |
|-----------------|---------------|-----------|
| ![](screenshots/upload.png) | ![](screenshots/chat.png) | ![](screenshots/dashboard.png) |

---

# 🏗️ System Architecture

```text
                User
                  │
                  ▼
           Upload PDF
                  │
                  ▼
          FastAPI Backend
                  │
                  ▼
      PyMuPDF Text Extraction
                  │
                  ▼
          Text Chunking
                  │
                  ▼
     Gemini Embedding API
                  │
                  ▼
      Store in ChromaDB
                  │
                  ▼
      User asks Question
                  │
                  ▼
Generate Question Embedding
                  │
                  ▼
Semantic Similarity Search
                  │
                  ▼
Retrieve Relevant Chunks
                  │
                  ▼
Question + Context
                  │
                  ▼
      Gemini 2.5 Flash
                  │
                  ▼
      AI Generated Answer
```

---

# 🧠 RAG Pipeline

This project follows a **Retrieval-Augmented Generation (RAG)** workflow instead of sending the complete PDF directly to the LLM.

1. Upload PDF
2. Extract text using **PyMuPDF**
3. Split the document into smaller chunks
4. Generate embeddings using **Gemini Embedding API**
5. Store embeddings in **ChromaDB**
6. Convert the user's question into an embedding
7. Retrieve the most relevant chunks using semantic search
8. Augment the prompt with retrieved context
9. Generate accurate responses using **Gemini 2.5 Flash**

This approach significantly reduces hallucinations, improves response quality, lowers token usage, and scales efficiently for large documents.

---

# 📚 Works With Any PDF

- 📖 Research papers
- ⚖️ Legal contracts and judgments
- 🏥 Medical reports
- 🎓 Textbooks and study material
- 📊 Business reports
- 🏛 Government policies
- 📘 Technical documentation
- 📑 Product manuals
- 📄 Financial reports

---

# 🛠️ Tech Stack

| Layer | Technology |
|--------|------------|
| Frontend | Flask, HTML, CSS, JavaScript |
| Backend | FastAPI, Python 3.11 |
| LLM | Gemini 2.5 Flash |
| Embeddings | Gemini Embedding API (`gemini-embedding-001`) |
| Vector Database | ChromaDB |
| PDF Processing | PyMuPDF |
| Evaluation | RAGAS |

---

# 📁 Project Structure

```text
Document-Intelligence/
│
├── backend/
│   ├── routers/
│   ├── services/
│   ├── models/
│   ├── cache/
│   ├── metadata/
│   └── main.py
│
├── frontend/
│
├── evaluation/
│
├── chroma_db/
│
└── README.md
```

---

# 🚀 Getting Started

## 1️⃣ Clone Repository

```bash
git clone <repository-url>
cd Document-Intelligence
```

---

## 2️⃣ Configure Gemini API Key

Create a `.env` file inside the `backend` folder.

```env
GEMINI_API_KEY=your_api_key_here
```

For evaluation, expose the same key in the terminal running `run_ragas.py`.

---

## 3️⃣ Start Backend

```bash
cd backend

python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt

uvicorn main:app --reload --port 8000
```

---

## 4️⃣ Start Frontend

```bash
cd frontend

python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt

python app.py
```

---

# 🌐 Application URLs

| Service | URL |
|----------|-----|
| Frontend | http://localhost:5000 |
| Backend API | http://localhost:8000 |
| Swagger API Docs | http://localhost:8000/docs |
| Health Check | http://localhost:8000/health |

---

# 📡 API Endpoints

| Method | Endpoint | Description |
|---------|----------|-------------|
| `POST` | `/api/upload` | Upload and index a PDF (up to 50 MB) |
| `GET` | `/api/documents` | Retrieve uploaded documents |
| `POST` | `/api/ask` | Ask questions about a document |
| `GET` | `/api/summary/{doc_id}` | Generate or retrieve cached summary |
| `DELETE` | `/api/summary/{doc_id}/cache` | Clear cached summary |
| `GET` | `/api/dashboard/{doc_id}` | Generate structured dashboard insights |

---

# 📊 Evaluate RAG Quality

Install evaluation dependencies:

```bash
pip install -r evaluation/requirements.txt
```

Run evaluation:

```bash
python evaluation/run_ragas.py --doc_id <document_id>
```

Generated reports:

- `evaluation/results_latest.json`
- `evaluation/results_<doc_id>.json`

---

# 📈 RAGAS Benchmark

| Metric | Score |
|---------|------:|
| Faithfulness | - |
| Answer Relevancy | - |
| Context Precision | - |
| Context Recall | - |

Run the evaluation script after interacting with real documents and update the table with the generated metrics.

---

# 💰 Cost

This project is designed to run entirely on **local infrastructure** using **ChromaDB** and the **Gemini free tier**, making it ideal for learning, research, and portfolio projects with minimal operational cost.

---

# 🚀 Future Enhancements

- [ ] Docker support
- [ ] Cloud deployment (AWS / Azure / GCP)
- [ ] User authentication
- [ ] Multi-user document collections
- [ ] OCR support for scanned PDFs
- [ ] Support DOCX, PPTX and TXT
- [ ] Hybrid keyword + vector search
- [ ] Streaming AI responses
- [ ] Citation-aware answers
- [ ] Multi-language document support

---

# 🤝 Contributing

Contributions, feature requests, and suggestions are always welcome.

Feel free to fork this repository and submit a pull request.

---

# 📜 License

This project is intended for educational and research purposes.

---

<div align="center">

### ⭐ If you found this project useful, consider giving it a Star!

**Built with ❤️ using FastAPI, Gemini AI, ChromaDB & RAG**

</div>