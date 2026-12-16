 DocuMind AI 📄🤖

 AI-Powered Document Intelligence & Conversational RAG Platform

DocuMind AI is a full-stack Generative AI application that allows users to upload PDF documents and interact with them through natural language conversations.

It uses **Retrieval-Augmented Generation (RAG)** to extract information from uploaded documents, retrieve relevant content using vector similarity search, and generate context-aware answers with source citations and page references.

Instead of searching through lengthy PDFs manually, users can simply ask questions and receive answers grounded in their uploaded documents.

Live Demo:https://documind-ai-frontend.vercel.app/

---

 🚀 Key Features

- PDF Upload: Upload PDF documents directly to private AWS S3 storage using presigned URLs.
- Document Processing: Automatically extract text from PDFs while preserving page information.
- Intelligent Chunking: Split extracted text into smaller, overlapping chunks for better retrieval.
- Vector Embeddings: Generate document embeddings using Google's Gemini Embedding API.
- Semantic Search: Retrieve relevant document chunks using PostgreSQL and pgvector.
- AI-Powered Answers:Generate context-aware answers using Gemini 2.5 Flash.
- Source Citations:Display source references, page numbers, and relevant document excerpts.
- Relevance Filtering:Filter low-relevance retrieval results to reduce unsupported answers.
- Document Management: View, retrieve, and delete uploaded documents.
- Conversational AI: Create multiple conversations associated with individual documents.
- Persistent Chat History: Store and retrieve previous conversations and messages.
- Cloud Deployment: Frontend hosted on Vercel and backend deployed on Render.

---

 🏗️ System Architecture

DocuMind AI follows a modular client-server architecture with a Retrieval-Augmented Generation pipeline.

 Architecture Diagram


flowchart TB
    U["User / Recruiter"]

    subgraph FRONTEND["Frontend - Vercel"]
        UI["React + Vite"]
        DASH["Document Dashboard"]
        CHAT["Conversational Chat UI"]
    end

    subgraph BACKEND["Backend - Render"]
        API["FastAPI REST API"]
        UPLOAD["Presigned URL Service"]
        PDF["PDF Extraction - PyPDF"]
        CHUNK["Text Chunking - LangChain"]
        EMBED["Embedding Service"]
        SEARCH["Semantic Search Service"]
        FILTER["Relevance Filtering"]
        LLM["LLM Answer Generation"]
        DOC["Document Service"]
        CONV["Conversation Service"]
    end

    subgraph AWS["AWS Cloud"]
        S3["Private AWS S3 Bucket"]
    end

    subgraph DATABASE["Supabase"]
        PG[("PostgreSQL")]
        VEC[("pgvector Extension")]
        DT["Documents Table"]
        CT["Document Chunks Table"]
        CV["Conversations Table"]
        MSG["Messages Table"]
    end

    subgraph AI["Google Gemini"]
        GE["Gemini Embedding API"]
        GM["Gemini 2.5 Flash"]
    end

    U --> UI
    UI --> DASH
    UI --> CHAT
    DASH <--> API
    CHAT <--> API

    API --> UPLOAD
    UPLOAD --> S3
    UI -->|"Direct PDF PUT using presigned URL"| S3
    UI -->|"Submit object_key for processing"| API

    API --> PDF
    PDF -->|"Extracted pages"| CHUNK
    CHUNK --> EMBED
    EMBED <--> GE
    EMBED -->|"Store chunks and vectors"| VEC

    API -->|"User question"| SEARCH
    SEARCH --> GE
    SEARCH --> VEC
    VEC --> FILTER
    FILTER --> LLM
    LLM <--> GM
    LLM -->|"Answer + source references"| API
    API --> UI

    DOC --> DT
    DOC --> CT
    CONV --> CV
    CONV --> MSG

    PG --- DT
    PG --- CT
    PG --- CV
    PG --- MSG
    PG --- VEC


 Architecture Overview

1. Frontend Layer**

Built with React, Vite and Tailwind CSS. It provides the document dashboard, PDF upload interface, conversation sidebar and AI chat interface.

2. Backend Layer**

FastAPI handles REST API requests, document processing, semantic retrieval, conversation management and AI response generation.

3. Cloud Storage Layer**

AWS S3 stores the original PDF documents. Presigned URLs allow the frontend to upload files directly to S3 without exposing AWS credentials.

4. Database and Vector Storage**

Supabase PostgreSQL stores document metadata, document chunks, conversations and messages. The pgvector extension stores and searches document embeddings.

5. AI Layer**

Google Gemini provides embedding generation and LLM-based answer generation.

---

 🔄 How DocuMind AI Works

The application follows a Retrieval-Augmented Generation (RAG) workflow.

Phase 1: Document Upload

1. The user selects a PDF from the React interface.
2. The frontend sends the filename and content type to FastAPI.
3. FastAPI generates a presigned S3 upload URL.
4. The frontend receives the URL and uploads the PDF directly to AWS S3.
5. After a successful upload, the frontend sends the S3 object key to the backend for processing.

 Phase 2: Document Processing

1. FastAPI downloads the PDF from S3 into temporary storage.
2. PyPDF extracts text from each page.
3. Page numbers are preserved as metadata.
4. LangChain's Recursive Character Text Splitter divides the text into manageable chunks.
5. Each chunk is converted into a vector embedding using `gemini-embedding-001`.
6. Embeddings and chunk metadata are stored in Supabase PostgreSQL using pgvector.

Chunking configuration:**
- Chunk size: 1000 characters
- Chunk overlap: 200 characters
- Separators: Paragraphs, newlines, spaces and individual characters.

 Phase 3: Semantic Search

When a user asks a question:

1. The question is converted into a vector embedding using the same Gemini embedding model.
2. The question embedding is compared against stored document embeddings.
3. pgvector performs cosine similarity search using the HNSW index.
4. The most relevant chunks are retrieved.
5. A relevance threshold filters out low-scoring results.
6. If no relevant chunks are found, the application returns a fallback response instead of generating an unsupported answer.

Vector configuration:**
- Embedding model: `gemini-embedding-001`
- Output dimensions: 768
- Similarity metric: Cosine similarity
- Index: HNSW
- PostgreSQL extension: pgvector

Phase 4: Answer Generation

1. Retrieved chunks are passed to Gemini 2.5 Flash as contextual sources.
2. The model is instructed to answer using only the supplied document context.
3. The generated response includes source labels such as `[Source 1]`.
4. The backend returns the answer along with retrieved source metadata, including page numbers and relevant excerpts.
5. The frontend displays the answer and its corresponding source references.

 Phase 5: Conversation Management

- Users can create multiple conversations for each document.
- User questions and AI-generated answers are persisted in PostgreSQL.
- Retrieved source metadata is stored alongside assistant messages.
- Previous conversations can be reopened and continued.
- Conversations are automatically deleted when their associated document is deleted.

---

🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Frontend | React.js, Vite, JavaScript |
| Styling | Tailwind CSS |
| Routing | React Router DOM |
| HTTP Client | Axios |
| Icons | Lucide React |
| Backend | Python, FastAPI |
| PDF Processing | PyPDF |
| Text Chunking | LangChain Text Splitters |
| Embeddings | Gemini Embedding API |
| LLM | Gemini 2.5 Flash |
| Database | Supabase PostgreSQL |
| Vector Database | pgvector |
| Vector Index | HNSW |
| Cloud Storage | AWS S3 |
| AWS Integration | Boto3 |
| Database Driver | Psycopg |
| Frontend Deployment | Vercel |
| Backend Deployment | Render |

---

 🗄️ Database Design

DocuMind AI uses four primary relational tables.

 1. documents

Stores uploaded document metadata.

| Column | Description |
|---|---|
| id | Unique document UUID |
| filename | Original PDF filename |
| object_key | S3 object key |
| status | Document processing status |
| created_at | Upload timestamp |

 2. document_chunks

Stores extracted document chunks and their vector embeddings.

| Column | Description |
|---|---|
| id | Unique chunk ID |
| document_id | Associated document UUID |
| chunk_index | Position of the chunk |
| content | Extracted text |
| embedding | 768-dimensional vector |
| page_number | Original PDF page number |
| created_at | Creation timestamp |

 3. conversations

Stores individual chat sessions.

| Column | Description |
|---|---|
| id | Conversation UUID |
| document_id | Associated document UUID |
| title | Conversation title |
| created_at | Creation timestamp |
| updated_at | Last updated timestamp |

 4. messages

Stores user and assistant messages.

| Column | Description |
|---|---|
| id | Unique message ID |
| conversation_id | Associated conversation UUID |
| role | user or assistant |
| content | Message content |
| sources | Retrieved source metadata in JSONB |
| created_at | Message timestamp |

---

 📡 API Endpoints

 Document APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/documents/generate-upload-url` | Generate a presigned S3 URL |
| POST | `/documents/extract-text` | Process an uploaded PDF |
| GET | `/documents` | Retrieve all documents |
| GET | `/documents/{document_id}` | Retrieve a document |
| DELETE | `/documents/{document_id}` | Delete a document |

 Search and RAG APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/documents/search` | Perform semantic search and generate an answer |

 Conversation APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/conversations` | Create a conversation |
| GET | `/documents/{document_id}/conversations` | Retrieve conversations for a document |
| POST | `/conversations/{conversation_id}/chat` | Ask a question and receive an AI answer |
| GET | `/conversations/{conversation_id}/messages` | Retrieve conversation history |

---
 📁 Project Structure


DocuMind-AI/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── requirements.txt
│   ├── .env
│   │
│   └── services/
│       ├── s3_service.py
│       ├── pdf_service.py
│       ├── chunking_service.py
│       ├── embedding_service.py
│       ├── search_service.py
│       ├── llm_service.py
│       ├── document_service.py
│       └── chat_service.py
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Sidebar.jsx
│   │   │   ├── Header.jsx
│   │   │   ├── DocumentCard.jsx
│   │   │   ├── UploadModal.jsx
│   │   │   └── ChatWindow.jsx
│   │   │
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   └── Chat.jsx
│   │   │
│   │   ├── services/
│   │   │   └── api.js
│   │   │
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   │
│   ├── package.json
│   └── vite.config.js
│
└── README.md


---

 ⚙️ Local Setup and Installation

 Prerequisites

- Python 3.10+
- Node.js and npm
- AWS account with an S3 bucket
- Supabase project with PostgreSQL and pgvector enabled
- Google Gemini API key

 1. Clone the repository


git clone https://github.com/Shraddhamunda/DocuMind-AI.git

cd DocuMind-AI


 2. Set up the backend


cd backend

python3 -m venv venv

source venv/bin/activate

pip install -r requirements.txt


Create a `.env` file inside the backend directory:


AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_REGION=ap-south-1
S3_BUCKET_NAME=your_s3_bucket_name

GOOGLE_API=your_gemini_api_key

DATABASE_URL=your_supabase_session_pooler_connection_string


Run the FastAPI server:


uvicorn main:app --reload


Backend will be available at:


http://127.0.0.1:8000


Swagger API documentation:


http://127.0.0.1:8000/docs


 3. Set up the frontend

Open another terminal:


cd frontend

npm install


Create a `.env` file inside the frontend directory:


VITE_API_URL=http://127.0.0.1:8000


Start the frontend:


npm run dev


Frontend will be available at:


http://localhost:5173


---

 ☁️ Deployment Architecture

DocuMind AI is deployed using managed cloud services.

| Component | Hosting Platform |
|---|---|
| React Frontend | Vercel |
| FastAPI Backend | Render |
| PDF Storage | AWS S3 |
| Database and Vector Storage | Supabase |
| AI Services | Google Gemini API |

### Deployment Configuration

Frontend (Vercel)
- Root directory: `frontend`
- Build command: `npm run build`
- Output directory: `dist`
- Environment variable: `VITE_API_URL`

Backend (Render)
- Root directory: `backend`
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

AWS, Supabase and Gemini credentials are configured as backend environment variables.

---

 🔐 Security and Design Considerations

- Original PDF files are stored in a private S3 bucket.
- Presigned URLs provide temporary access for direct uploads.
- AWS credentials and Gemini API keys are kept on the backend.
- Database connection strings are stored in environment variables.
- Supabase vector search is performed through the backend.
- CORS is configured for the deployed frontend origin.
- Document content is treated as untrusted context during answer generation.

Demo limitation:This version is designed as a shared, single-user portfolio demonstration. It does not implement individual user accounts or authentication. Multiple visitors share the same document and conversation workspace. It should not be used for sensitive documents or production multi-tenant workloads without additional access controls, ownership checks, rate limiting and upload validation.

---

 🧠 Key Engineering Concepts Demonstrated

This project demonstrates practical implementation of:

- Retrieval-Augmented Generation (RAG)
- Large Language Model (LLM) integration
- Text embeddings and vector representations
- Semantic similarity search
- PostgreSQL vector indexing with HNSW
- Context-aware prompt engineering
- Source-grounded AI responses
- REST API development
- Cloud object storage
- Presigned URL-based uploads
- Persistent relational data modeling
- Full-stack application deployment

---

 🚀 Future Improvements

Potential enhancements include:

- Streaming AI responses.
- Automatic conversation title generation.
- Support for DOCX, TXT and additional document formats.
- Improved retrieval using hybrid search and reranking.
- Background document processing for large PDFs.
- Authentication and multi-user document isolation.
- More advanced citation verification.
- Document summarization and comparison.

---

 👩‍💻 Author

Shraddha Munda

B.Tech Computer Science Engineering

Interested in Full-Stack Development, Generative AI, RAG Systems and building practical AI-powered applications.

---

 ⭐ If you find this project interesting, consider giving the repository a star!

