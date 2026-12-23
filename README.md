# LearnSphere AI 📚

An AI-powered study assistant that helps students understand their study material using Retrieval-Augmented Generation (RAG).

Upload a PDF, ask questions about its content, and receive context-based answers with relevant page references and matching educational images.

## Features

- **PDF Upload:** Upload study material in PDF format.
- **Text Extraction:** Extract text from uploaded PDF documents.
- **Text Chunking:** Divide extracted text into smaller overlapping chunks.
- **Semantic Search:** Retrieve relevant content using vector embeddings.
- **AI-Powered Answers:** Generate student-friendly answers using a locally running LLM.
- **Source References:** Display the PDF pages used to generate answers.
- **Image Retrieval:** Find relevant educational images using semantic similarity.
- **Input Validation:** Handle invalid PDFs, oversized files, empty questions, and invalid topic IDs.
- **Persistent Storage:** Preserve uploaded study indexes across server restarts.
- **Out-of-Context Handling:** Avoid answering questions that cannot be supported by the uploaded material.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, FastAPI |
| PDF Processing | PyMuPDF |
| Embeddings | Ollama, nomic-embed-text |
| Language Model | Ollama, llama3.2:3b |
| Vector Operations | NumPy |
| API Testing | Swagger UI |

## Architecture

LearnSphere AI follows a Retrieval-Augmented Generation (RAG) architecture.

1. The student uploads a PDF.
2. The backend extracts text from the document.
3. Extracted text is divided into smaller chunks.
4. Each chunk is converted into a numerical embedding.
5. Embeddings and their corresponding text chunks are stored locally.
6. When a student asks a question, the question is converted into an embedding.
7. The system compares the question embedding with stored embeddings.
8. The most relevant chunks are passed to the language model.
9. The model generates an answer using the retrieved study material.
10. Relevant source pages and matching educational images are returned.

## Project Structure

```text
LearnSphereAI/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── extract.py
│   ├── chunker.py
│   ├── llm.py
│   ├── store.py
│   ├── rag.py
│   └── images.py
├── static/
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
├── data/
│   ├── uploads/
│   ├── indexes/
│   └── images/
├── tests/
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd LearnSphereAI
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

Activate it:

**macOS / Linux**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and start Ollama

Download Ollama from https://ollama.com/.

Pull the required models:

```bash
ollama pull nomic-embed-text
ollama pull llama3.2:3b
```

Ensure Ollama is running locally.

### 5. Start the backend

```bash
uvicorn app.main:app --reload
```

Open the application:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Serves the frontend |
| POST | `/upload` | Uploads and indexes a PDF |
| POST | `/chat` | Answers questions using uploaded material |
| GET | `/images/{topic_id}` | Retrieves an image catalog |

## Image Retrieval

LearnSphere AI also supports semantic image retrieval.

Each topic has an `images.json` catalog containing image titles, filenames, descriptions, and keywords.

The system generates embeddings for the question and image descriptions, compares their semantic similarity, and returns the best matching image when it meets the configured similarity threshold.

## Limitations

- Scanned PDFs without extractable text are not currently supported.
- Ollama must be running locally.
- The language model and embedding model are downloaded separately.
- Answer quality depends on the uploaded material and retrieval relevance.
- The current implementation uses local file-based vector storage.

## Future Improvements

- Support scanned PDFs using OCR.
- Add user authentication and individual study workspaces.
- Support multiple document formats.
- Improve retrieval accuracy and evaluation.
- Deploy the application to a cloud platform.
- Add quizzes and personalized learning recommendations.

## Author

**Sathwik**

LearnSphere AI — An AI-powered learning assistant built using Retrieval-Augmented Generation.