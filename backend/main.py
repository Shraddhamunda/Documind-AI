import os
import shutil
from fastapi  import FastAPI,UploadFile,File,HTTPException
from services.pdf_service import extract_text_from_pdf
from pydantic import BaseModel
from services.s3_service import generate_upload_url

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

    extracted_text = extract_text_from_pdf(file_path)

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
