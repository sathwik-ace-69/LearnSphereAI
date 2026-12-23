import os
import uuid
import json
import httpx

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import UPLOAD_DIR, INDEX_DIR, MAX_PDF_MB
from app.extract import extract_text
from app.chunker import chunk_text
from app.llm import get_embeddings
from app.store import save_index, load_index
from app.rag import answer_question
from app.images import retrieve_images

app = FastAPI(title="LearnSphere AI")
MAX_QUESTION_LENGTH = 5000

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(INDEX_DIR, exist_ok=True)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(BASE_DIR, "static")
IMAGE_DIR = os.path.join(BASE_DIR, "data", "images")
os.makedirs(IMAGE_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/data/images", StaticFiles(directory=IMAGE_DIR), name="images")


def validate_topic_id(topic_id):
    try:
        uuid.UUID(topic_id)
    except (ValueError, TypeError, AttributeError):
        raise HTTPException(status_code=400, detail="Invalid topic ID format.")

    chunks, vectors = load_index(topic_id)
    if chunks is None:
        raise HTTPException(status_code=404, detail="Study material not found.")
    return chunks, vectors


@app.get("/")
def home():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    content = await file.read()
    if len(content) > MAX_PDF_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"PDF exceeds the {MAX_PDF_MB} MB limit.")
    if not content.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="File is not a real PDF.")

    topic_id = str(uuid.uuid4())
    pdf_path = os.path.join(UPLOAD_DIR, f"{topic_id}.pdf")
    with open(pdf_path, "wb") as pdf:
        pdf.write(content)

    try:
        pages = extract_text(pdf_path)
        if not pages:
            raise HTTPException(
                status_code=422,
                detail="This PDF contains no extractable text. Scanned PDFs are not supported yet."
            )
        chunks = chunk_text(pages)
        if not chunks:
            raise HTTPException(status_code=422, detail="No usable text found in this PDF.")

        texts = ["search_document: " + chunk["text"] for chunk in chunks]
        embeddings = get_embeddings(texts).tolist()
        save_index(topic_id, chunks, embeddings)
    except HTTPException:
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
        raise
    except Exception as error:
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
        raise HTTPException(
            status_code=503,
            detail="PDF processing failed. Check whether Ollama is running and the required embedding model is installed."
        ) from error

    return {
        "message": "PDF uploaded and indexed successfully.",
        "topic_id": topic_id,
        "filename": file.filename,
        "chunks": len(chunks)
    }


@app.post("/chat")
async def chat(topic_id: str = Form(...), question: str = Form(...)):
    question = question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Question cannot be empty.")
    if len(question) > MAX_QUESTION_LENGTH:
        raise HTTPException(
            status_code=422,
            detail=f"Question cannot exceed {MAX_QUESTION_LENGTH} characters."
        )

    validate_topic_id(topic_id)
    try:
        result = answer_question(topic_id, question)
        result["images"] = retrieve_images(
            topic_id, question, result["answer"],
            grounded=result.get("grounded", False)
        )
    except (httpx.HTTPError, ValueError, KeyError) as error:
        raise HTTPException(
            status_code=503,
            detail="The local AI service is unavailable or timed out. Check that Ollama is running and the required models are installed."
        ) from error
    return result


@app.get("/images/{topic_id}")
def get_images(topic_id: str):
    validate_topic_id(topic_id)
    catalog_path = os.path.join(IMAGE_DIR, topic_id, "images.json")
    if not os.path.exists(catalog_path):
        return {"images": []}
    try:
        with open(catalog_path, "r", encoding="utf-8") as file:
            images = json.load(file)
    except (json.JSONDecodeError, OSError) as error:
        raise HTTPException(status_code=500, detail="Unable to read image catalog.") from error
    return {"images": images}
