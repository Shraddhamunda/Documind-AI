import os
import shutil
from fastapi  import FastAPI,UploadFile,File,HTTPException
from services.pdf_service import extract_pages_from_pdf
from pydantic import BaseModel
import tempfile
from services.s3_service import generate_upload_url
from services.s3_service import download_file_from_s3
from services.chunking_service import split_pages_into_chunks
from services.embedding_service import (generate_document_embeddings,generate_question_embedding)
from services.document_service import (save_document,save_document_chunks)
from services.search_service import search_document_chunks
from services.llm_service import generate_answer

app = FastAPI(
    title="DocuMind AI",
    description="AI-powered Document Question Answering System",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Welcome to DocuMind AI"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    os.makedirs("uploads", exist_ok=True)

    file_path = os.path.join("uploads", file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "message": "PDF uploaded successfully",
        "filename": file.filename
    }


@app.post("/extract-text")
async def extract_pdf_text(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    os.makedirs("uploads", exist_ok=True)

    file_path = os.path.join("uploads", file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    extracted_text = extract_pages_from_pdf(file_path)

    return {
        "filename": file.filename,
        "extracted_text": extracted_text
    }

class DocumentUploadRequest(BaseModel):
    filename: str
    content_type: str

@app.post("/documents/generate-upload-url")
def create_upload_url(request: DocumentUploadRequest):

    if not request.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    if request.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Invalid content type"
        )

    result = generate_upload_url(request.filename)

    return {
        "message": "Upload URL generated successfully",
        "upload_url": result["upload_url"],
        "object_key": result["object_key"]
    }

class DocumentProcessRequest(BaseModel):
    object_key: str


@app.post("/documents/extract-text")
def extract_text_from_s3(request: DocumentProcessRequest):

    object_key = request.object_key

    # Only allow objects inside the documents folder
    if not object_key.startswith("documents/"):
        raise HTTPException(
            status_code=400,
            detail="Invalid document location"
        )

    try:
        with tempfile.TemporaryDirectory() as temp_dir:

            file_path = os.path.join(temp_dir, "document.pdf")

            # Download PDF from S3
            download_file_from_s3(object_key, file_path)

            # Extract PDF text
            pages = extract_pages_from_pdf(file_path)
            chunks = split_pages_into_chunks(pages)
            embeddings = generate_document_embeddings(chunks)

            document_id = save_document(
                filename="document.pdf",
                object_key=object_key
            )

            saved_chunks = save_document_chunks(
                document_id,
                chunks,
                embeddings
            )

            return {
                    "message": "Document processed successfully",
                    "document_id": str(document_id),
                    "total_pages": len(pages),
                    "total_chunks": len(chunks),
                    "total_embeddings": len(embeddings),
                    "saved_chunks": saved_chunks,
                    "extracted_pages": pages
                }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(e)}"
        )


class SearchRequest(BaseModel):
    question: str
    document_id: str | None = None


@app.post("/documents/search")
def search_documents(request: SearchRequest):

    query_embedding = generate_question_embedding(request.question)

    print("Type:", type(query_embedding))
    print("Length:", len(query_embedding))
    print("First value:", query_embedding[0])

    results = search_document_chunks(
        query_embedding=query_embedding,
        document_id=request.document_id,
        match_count=5
    )

    context = "\n\n".join(
    result["content"] for result in results
    )

    answer = generate_answer(
        question=request.question,
        sources=results
    )

    if not results:
        return {
            "question": request.question,
            "answer": "I couldn't find relevant information in the uploaded document to answer this question.",
            "total_results": 0,
            "sources": []
        }

    return {
    "question": request.question,
    "answer": answer,
    "total_results": len(results),
    "sources": results
}
