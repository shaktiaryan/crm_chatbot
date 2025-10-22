from fastapi import APIRouter, UploadFile, File, Form
from fastapi.responses import JSONResponse
from app.rag.pipeline import RAGPipeline
import os
import tempfile

router = APIRouter()

# Global RAGPipeline instance (should be injected/configured in real app)
rag_pipeline = RAGPipeline()

@router.post("/ingest-policy-document")
async def ingest_policy_document(
    file: UploadFile = File(...),
    document_type: str = Form("auto"),
    source: str = Form(None)
):
    """Ingest a policy document into the RAG knowledge base."""
    # Save uploaded file to a cross-platform temp location
    temp_dir = tempfile.gettempdir()
    temp_path = os.path.join(temp_dir, file.filename)
    with open(temp_path, "wb") as f:
        f.write(await file.read())
    metadata = {"source": source or file.filename}
    result = await rag_pipeline.ingest_document(temp_path, document_type=document_type, metadata=metadata)
    os.remove(temp_path)
    return JSONResponse(content=result)
