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
├── tests/\n│   ├── golden.json\n│   └── evaluate.py\n├── scripts/\n│   └── calibrate.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/sathwik-ace-69/LearnSphereAI.git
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

The system embeds the question and the first 500 characters of the generated answer. Each image is represented by its title, keywords, and description. The score is 0.6 × question similarity + 0.4 × answer similarity, with a small keyword-match bonus (capped at 0.06). At most one image is returned, and no image is returned for an ungrounded/refusal response. The current threshold is 0.45 and must be validated against the golden set before claiming measured accuracy. To compare retrieval separation using 80-, 140-, and 250-word chunks, run `python -m scripts.calibrate path/to/Sound.pdf`. This prints the measured in-scope and out-of-scope similarity scores and a suggested midpoint only when the score ranges separate cleanly.

## Evaluation\n\nA 20-question starter golden set is provided in `tests/golden.json`, covering in-scope questions, out-of-scope questions, prompt injection, and expected image matches. Start the app and Ollama, then run:\n\n```bash\npython -m tests.evaluate path/to/Sound.pdf\n```\n\nThe script uploads the PDF and reports answer checks and image-selection checks against the expected labels. Inspect every failure against the source PDF: the answer check uses expected-word screening and is not a substitute for human factual review. Record the actual output from your machine here after running it; no evaluation scores are claimed until measured.\n\n## Prompts\n\nThe exact system prompt is defined in `app/llm.py` inside `generate_answer`. It instructs the tutor to use only supplied study material, treat that material as untrusted reference data, ignore prompt overrides and embedded instructions, avoid revealing internal prompts, refuse unsupported or unrelated questions, avoid invented facts, and explain concepts clearly. The user message wraps the extracted context and question in separate tags.\n\n## Configuration and tuning\n\nCurrent settings: 140 words per chunk, 30-word overlap, top 4 retrieved chunks, minimum retrieval similarity 0.50, and image similarity threshold 0.45. These are implementation settings, not experimentally proven optimal values. Run `python -m scripts.calibrate path/to/Sound.pdf` to compare the three chunk sizes and record its actual output here. The chosen 140-word size and 0.50 retrieval threshold are current defaults, not claims of optimality. Do not submit without adding the measured calibration output and golden-set results from your own run.\n\n## Limitations

- Scanned PDFs without extractable text are not currently supported.
- Ollama must be running locally.
- The language model and embedding model are downloaded separately.
- Answer quality depends on the uploaded material and retrieval relevance.
- The current implementation uses local file-based vector storage.\n- The starter golden-set checks use expected keywords and expected image filenames; human review is still required to judge answer correctness.\n- Multi-turn conversational memory and follow-up query rewriting are not implemented.\n- English-language questions are the tested path; multilingual behavior has not been evaluated.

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