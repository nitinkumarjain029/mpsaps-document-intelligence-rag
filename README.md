# Enterprise Document Intelligence – RAG-Based AI Q&A Platform

An AI-powered document intelligence platform that allows users to upload PDF documents and ask natural-language questions. The application uses Retrieval-Augmented Generation (RAG) to retrieve relevant document content and generate context-grounded answers using locally hosted Large Language Models.

Built with **React.js, Python, FastAPI, Ollama, ChromaDB, and SQLite**.

---

## 🚀 Project Overview

This project demonstrates an end-to-end Generative AI application that combines a modern React frontend with a Python-based AI backend.

Users can upload PDF documents, process their content into searchable vector embeddings, and ask questions through an interactive chatbot.

Instead of relying only on the LLM's pre-trained knowledge, the RAG pipeline retrieves relevant information from uploaded documents and uses that context to generate answers.

**Key objectives:**
- Build a practical end-to-end GenAI application.
- Implement a document ingestion and retrieval pipeline.
- Generate answers grounded in retrieved document content.
- Support persistent document and vector storage.
- Build a scalable foundation for multi-document question answering.
- Use locally hosted AI models without depending on paid LLM APIs.

---

## ✨ Key Features

### 1. PDF Document Processing
- Upload PDF documents through the backend.
- Validate PDF file type and file signature.
- Extract text using PyPDF.
- Preserve page markers during text extraction.
- Reject encrypted or text-empty PDFs where extraction is not possible.

### 2. Intelligent Document Chunking
- Split extracted document text into smaller chunks.
- Configurable chunk size and overlap.
- Preserve document-related metadata for retrieval.
- Prepare chunks for semantic embedding generation.

### 3. Embedding Generation
- Generate vector embeddings using Ollama.
- Use the `nomic-embed-text` embedding model.
- Convert document chunks into numerical vector representations.

### 4. Vector Database – ChromaDB
- Store embeddings in ChromaDB.
- Use persistent local vector storage.
- Perform semantic similarity search.
- Store document metadata with vector records.
- Support document-specific chunk identification and cleanup.

### 5. RAG-Based Question Answering
- Accept natural-language questions from users.
- Retrieve relevant document chunks.
- Pass retrieved context to the LLM.
- Generate answers based on available document evidence.
- Validate answer evidence and apply bounded repair when required.
- Avoid presenting unsupported information as verified document facts.

### 6. Duplicate Document Detection
- Generate SHA-256 content hashes for uploaded PDFs.
- Detect documents with identical content.
- Avoid unnecessary re-indexing of completed documents.
- Reuse failed document records for retry.
- Clean up partially created vector records when ingestion fails.

### 7. Interactive React Chatbot
- Modern React-based chatbot interface.
- Communicate with the FastAPI backend.
- Ask questions about uploaded documents.
- Display AI-generated responses.
- Support the backend's question-answering and streaming workflows.

### 8. Backend and Database
- FastAPI REST API architecture.
- SQLAlchemy ORM.
- SQLite database.
- Alembic database migrations.
- JWT-based authentication.
- Access and refresh token implementation.
- Password hashing and role-based user information.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[React Chatbot UI] --> B[FastAPI Backend]
    B --> C[PDF Upload and Validation]
    C --> D[PDF Text Extraction]
    D --> E[Text Chunking]
    E --> F[Ollama Embedding Model]
    F --> G[ChromaDB Vector Storage]

    H[User Question] --> A
    B --> I[Query Embedding]
    I --> J[Semantic Retrieval]
    G --> J
    J --> K[Relevant Document Context]
    K --> L[Ollama LLM]
    L --> M[Evidence Validation]
    M --> N[Grounded Answer]
    N --> A

    B --> O[SQLite Database]
```

### RAG Workflow

1. User uploads a PDF document.
2. FastAPI validates the uploaded file.
3. PyPDF extracts text from the document.
4. The chunking service divides text into manageable pieces.
5. Ollama generates embeddings for each chunk.
6. ChromaDB stores the vectors and metadata persistently.
7. User submits a question through the React chatbot.
8. The question is converted into an embedding.
9. ChromaDB retrieves semantically relevant document chunks.
10. Retrieved context is passed to the LLM.
11. The answer validation process checks supporting evidence.
12. The generated answer is returned to the frontend.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Frontend | React.js, JavaScript, CSS |
| Backend | Python, FastAPI |
| LLM | Ollama, Llama 3.2 |
| Embeddings | Nomic Embed Text |
| RAG | Retrieval-Augmented Generation |
| Vector Database | ChromaDB |
| PDF Processing | PyPDF |
| Database | SQLite |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Authentication | JWT, bcrypt |
| Testing | Pytest, FastAPI TestClient |
| Containerization | Docker, Docker Compose |
| Version Control | Git, GitHub |

---

## 📂 Project Structure

```text
fastapi-genai-project/
│
├── alembic/
│   └── versions/
│       ├── 41de35a58b10_add_documents_table.py
│       └── 8023ec31ba58_add_unique_document_content_hash.py
│
├── app/
│   ├── db/
│   │   ├── database.py
│   │   └── models.py
│   │
│   ├── routers/
│   │   └── ai.py
│   │
│   ├── schemas/
│   │   └── ai.py
│   │
│   ├── services/
│   │   ├── chunk_service.py
│   │   ├── embedding_service.py
│   │   ├── ingestion_service.py
│   │   ├── llm_services.py
│   │   └── pdf_service.py
│   │
│   ├── vectorstore/
│   │   └── chroma_service.py
│   │
│   └── main.py
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
├── tests/
│   ├── test_ai.py
│   ├── test_chroma_cleanup.py
│   └── test_ingestion.py
│
├── data/                  # Local persistent data (ignored by Git)
├── uploads/               # Uploaded PDF files (ignored by Git)
├── alembic.ini
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## ⚙️ Installation and Setup

### Prerequisites

Install the following before running the application:

- Python 3.12+
- Node.js and npm
- Ollama
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/nitinkumarjain029/fastapi-genai-project.git

cd fastapi-genai-project
```

The latest RAG implementation is currently available on the `feature/basic-apis` branch.

```bash
git checkout feature/basic-apis
```

### 2. Backend Setup

Create and activate a Python virtual environment.

**Windows PowerShell:**

```powershell
python -m venv venv

.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Ollama

Install Ollama and download the required models:

```bash
ollama pull llama3.2:1b

ollama pull nomic-embed-text
```

Make sure Ollama is running before starting the application.

### 4. Environment Configuration

Create a `.env` file using `.env.example` as a reference.

Configure the database and other environment-specific settings according to the application configuration.

**Important:** Never commit `.env`, API secrets, passwords, or other credentials to GitHub.

### 5. Database Migration

Apply database migrations:

```bash
python -m alembic upgrade head
```

### 6. Start FastAPI Backend

```bash
uvicorn app.main:app --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

### 7. Frontend Setup

Open another terminal:

```bash
cd frontend

npm install

npm run dev
```

Open the Vite URL displayed in the terminal, usually:

```text
http://localhost:5173
```

---

## 🔌 API Overview

| Endpoint | Purpose |
|---|---|
| `/health` | Backend health check |
| `/uploads` | PDF upload workflow |
| `/ai/ask` | RAG question-answering API |
| `/ai/ask/stream` | Streaming question-answering workflow |
| `/docs` | Interactive Swagger documentation |

Refer to Swagger UI for the current HTTP methods, request schemas, response formats, and authentication requirements.

---

## 🧪 Testing

Automated tests are implemented using Pytest.

Run the test suite:

```bash
pytest -v
```

Current development checkpoint: **35 tests passed**.

Test coverage includes:

- AI question-answering behavior.
- PDF ingestion validation.
- Duplicate document detection.
- Document content hash handling.
- Failed ingestion handling.
- ChromaDB cleanup after partial ingestion failures.
- AI response validation.

---

## 💾 Data Persistence

The application separates relational database records and vector storage.

**SQLite**
- User information.
- Authentication-related records.
- Document metadata.
- Document ingestion status and content hashes.

**ChromaDB**
- Document embeddings.
- Text chunks.
- Document identifiers and retrieval metadata.

Persistent application data is stored locally and excluded from Git using `.gitignore`.

---

## 🔒 Engineering Considerations

The implementation focuses on:

- Modular service-based backend architecture.
- Separation of PDF processing, chunking, embedding, retrieval, and LLM responsibilities.
- Persistent vector storage.
- Duplicate ingestion prevention.
- Database migrations instead of unmanaged schema changes.
- Cleanup of partial ingestion failures.
- Evidence-based answer validation.
- Automated tests for important ingestion and AI workflows.

---

## 🗺️ Future Improvements

The following are planned enhancements, not claims of completed functionality:

- PDF source citations with filename and page-number mapping.
- Advanced retrieval strategies.
- Metadata-based document filtering.
- Reranking for improved retrieval relevance.
- Improved multi-document retrieval accuracy.
- OCR support for scanned PDFs.
- Evaluation datasets and RAG quality metrics.
- Production deployment and monitoring.
- Scalability improvements for hundreds of PDF documents.

---

## 👨‍💻 Author

**Nitin Jain**

Software Developer | React.js | Python | FastAPI | Generative AI

8 years of software development experience, with a focus on frontend engineering and growing expertise in LLM-powered applications, RAG systems, and AI engineering.

- GitHub: https://github.com/nitinkumarjain029
- Project Repository: https://github.com/nitinkumarjain029/fastapi-genai-project

---

⭐ If you find this project useful, feel free to explore the repository and share your feedback.
