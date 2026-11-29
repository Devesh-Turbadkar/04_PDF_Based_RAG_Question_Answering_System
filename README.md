PDF-Based RAG Question Answering System
An offline-capable PDF-based Question Answering System built using **Python, FastAPI, PostgreSQL, pgvector, Sentence Transformers, and Ollama**.
The application allows users to upload PDF documents, process their content using Retrieval-Augmented Generation (RAG), and ask questions based on the uploaded documents.

Features
- PDF document upload and text extraction.
- Automatic text chunking with overlapping content.
- Local embedding generation using Sentence Transformers.
- Vector storage and similarity search using PostgreSQL and pgvector.
- Local LLM integration using Ollama.
- Question answering based on retrieved PDF content.
- Offline processing after downloading the required models.
- PostgreSQL-based document and embedding storage.
- PDF replacement and document management support (depending on the implemented version).

Technology Stack
| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| PostgreSQL | Database |
| pgvector | Vector storage and similarity search |
| SQLAlchemy | Database operations |
| Sentence Transformers | Text embeddings |
| PyPDF | PDF text extraction |
| Ollama | Local LLM inference |
| HTML, CSS, JavaScript | Frontend interface |

RAG Architecture
       PDF Upload
            |
            v
     PDF Text Extraction
            |
            v
       Text Chunking
            |
            v
    Generate Embeddings
            |
            v
   PostgreSQL + pgvector
            |
            v
      User Question
            |
            v
    Question Embedding
            |
            v
  Vector Similarity Search
            |
            v
   Retrieve Relevant Chunks
            |
            v
       Ollama LLM
            |
            v
       Final Answer

How RAG Works
PDF Extraction: Extracts readable text from uploaded PDF documents.
Text Chunking: Divides extracted text into smaller sections with overlapping content.
Embedding Generation: Converts text chunks into numerical vector representations.
Vector Storage: Stores embeddings in PostgreSQL using pgvector.
Similarity Search: Finds relevant document chunks based on the user's question.
Answer Generation: Sends the retrieved context to the local Ollama model to generate an answer.
pgvector Setup
pgvector is a PostgreSQL extension used to store vector embeddings and perform similarity searches.
Enable the extension in your PostgreSQL database:
CREATE EXTENSION IF NOT EXISTS vector
