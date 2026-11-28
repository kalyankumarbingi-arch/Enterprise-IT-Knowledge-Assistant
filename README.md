#  Enterprise IT Knowledge Assistant

### RAG-Based Generative AI Application

An AI-powered knowledge assistant that helps employees retrieve information from company documents and personal PDF files using Retrieval-Augmented Generation (RAG).

##  Project Overview

The Enterprise IT Knowledge Assistant is a web-based application developed using Python, Streamlit, LangChain, FAISS, and Groq LLM.

It allows employees to ask questions about company policies, IT security documents, and their personal PDF files. The application retrieves relevant document content and generates contextual answers with source references.

##  Key Features

### 1. User Authentication
- Separate Admin and Employee portals.
- Employee registration with admin approval.
- Email OTP-based authentication.
- Forgot password functionality.
- Employee account approval, rejection, blocking, and unblocking.
- Employee removal and archived account management.

### 2. Document Management
- Admin can upload and manage company PDF documents.
- Employees can upload and manage personal PDF documents.
- Individual employee document access.
- Duplicate document handling.
- PDF document deletion.

### 3. AI-Powered Chat
- Ask questions using natural language.
- Retrieve relevant information from PDF documents.
- Generate contextual answers using Groq LLM.
- Display relevant document sources.
- Support conversational follow-up questions.
- Maintain chat history.

### 4. Data Security
- Role-based access control.
- Separate personal document storage for employees.
- Employee-specific vector stores.
- Admin-controlled employee management.
- Archived employee data retention and permanent deletion options.

##  Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| LLM Integration | Groq |
| Framework | LangChain |
| Embeddings | Sentence Transformers |
| Vector Database | FAISS |
| Database | SQLite |
| PDF Processing | PyPDF |
| Data Processing | Pandas, NumPy |

##  Project Architecture

The application follows a Retrieval-Augmented Generation workflow:

1. User uploads PDF documents.
2. PDF documents are loaded and processed.
3. Text is divided into smaller chunks.
4. Sentence Transformers generate embeddings.
5. Embeddings are stored in FAISS.
6. User submits a question.
7. Retriever finds relevant document chunks.
8. Retrieved context is passed to the Groq LLM.
9. The LLM generates an answer.
10. The application displays the answer and sources.

### Architecture Diagram

![Project Architecture](screenshots/architecture-diagram.png)

## 📸 Project Screenshots

Application screenshots are available in the `screenshots/` folder.

##  Project Structure

```text
Enterprise-IT-Knowledge-Assistant/
│
├── CONFIG/
│   └── config.py
│
├── EVALUATION/
│   ├── evaluate.py
│   └── test_questions.json
│
├── SRC/
│   ├── auth.py
│   ├── chat_history.py
│   ├── document_loader.py
│   ├── document_upload.py
│   ├── email_otp.py
│   ├── embeddings.py
│   ├── llm.py
│   ├── rag_pipeline.py
│   ├── retriever.py
│   ├── text_splitter.py
│   ├── utils.py
│   └── vector_store.py
│
├── screenshots/
│
├── app.py
├── ingestion.py
├── requirements.txt
├── .env.example
└── .gitignore
```

##  Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/kalyankumarbingi-arch/Enterprise-IT-Knowledge-Assistant.git
```

### Step 2: Navigate to Project Folder

```bash
cd Enterprise-IT-Knowledge-Assistant
```

### Step 3: Create Virtual Environment

```bash
python -m venv rag_env
```

Activate on Windows CMD:

```cmd
rag_env\Scripts\activate.bat
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure API Key

Create a `.env` file in the project root.

```env
GROQ_API_KEY=your_groq_api_key_here
```

Replace the placeholder with your own Groq API key.

**Important:** Never upload your actual `.env` file or API key to GitHub.

### Step 6: Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## Docker Setup

Build:

docker build -t enterprise-it-rag-cpu:latest .

Run:

docker run -d --restart unless-stopped --name enterprise-rag --env-file .env -p 8502:8501 enterprise-it-rag-cpu:latest

Open:

http://localhost:8502

## 🎯 Project Objective
a81eab6 (Add Docker CPU deployment and update application)

The main objective of this project is to demonstrate how Generative AI and Retrieval-Augmented Generation can be used to build an enterprise document knowledge assistant with document retrieval, conversational question answering, and role-based access management.

##  Future Enhancements

- Improve RAG response evaluation.
- Add additional document formats.
- Implement advanced analytics dashboards.
- Improve retrieval accuracy.
- Deploy the application to a cloud platform.

##  Author

**Kalyan Kumar Bingi**

- GitHub: [kalyankumarbingi-arch](https://github.com/kalyankumarbingi-arch)


