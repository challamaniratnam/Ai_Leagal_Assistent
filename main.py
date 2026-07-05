import io
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Query
from fastapi.responses import StreamingResponse, Response
from pydantic import BaseModel
from typing import Optional
import pandas as pd
from contextlib import asynccontextmanager

from database import init_db, save_case, get_all_cases, get_case_by_id, delete_case
import legal_engine
import pdf_processor

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize SQLite database on startup
    init_db()
    yield

app = FastAPI(
    title="AI Legal Assistant API",
    description="Backend API supporting natural language legal analysis (focused on Indian Law), PDF text extraction, document summarization, and query history management.",
    version="1.0.0",
    lifespan=lifespan
)

# Request validation schemas
class AnalysisRequest(BaseModel):
    query: str
    doc_context: Optional[str] = ""
    source_pdf: Optional[str] = None

class SummarizeRequest(BaseModel):
    doc_text: str
    file_name: str

@app.get("/api/health")
def health_check():
    """Returns the backend API health status."""
    return {"status": "healthy", "engine": "Gemini API"}

@app.post("/api/analyze")
def analyze_case(request: AnalysisRequest):
    """
    Analyzes a legal situation, saves the query/analysis to the database, and returns the response.
    """
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
    
    # Process with Gemini/Mock
    analysis = legal_engine.analyze_situation(request.query, request.doc_context)
    
    # Save transaction in database
    case_id = save_case(
        query=request.query,
        analysis=analysis,
        source_pdf=request.source_pdf if request.source_pdf else None,
        doc_summary=request.doc_context[:1000] if request.doc_context else None # Store slice of context
    )
    
    return {
        "case_id": case_id,
        "query": request.query,
        "analysis": analysis,
        "source_pdf": request.source_pdf,
        "status": "success"
    }

@app.post("/api/summarize")
def summarize_doc(request: SummarizeRequest):
    """
    Summarizes legal document text and stores the record in database with a reference title.
    """
    if not request.doc_text.strip():
        raise HTTPException(status_code=400, detail="Document text cannot be empty.")
    
    summary = legal_engine.summarize_document(request.doc_text)
    
    # Save to history for dashboard
    case_id = save_case(
        query=f"Document Summarization Request: {request.file_name}",
        analysis=summary,
        source_pdf=request.file_name,
        doc_summary=request.doc_text[:2000] # Save subset of original text
    )
    
    return {
        "case_id": case_id,
        "file_name": request.file_name,
        "summary": summary,
        "status": "success"
    }

@app.post("/api/extract-pdf")
async def extract_pdf_text(file: UploadFile = File(...)):
    """
    Extracts plain text content from an uploaded PDF.
    """
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Uploaded file must be a PDF.")
    
    try:
        content = await file.read()
        extracted_text = pdf_processor.extract_text_from_pdf(content)
        return {
            "filename": file.filename,
            "text": extracted_text,
            "char_count": len(extracted_text)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process PDF: {str(e)}")

@app.get("/api/cases")
def list_cases(q: Optional[str] = Query(None, description="Search term for case history")):
    """
    Retrieves previous cases, optionally filtered by keyword.
    """
    cases = get_all_cases(search_query=q)
    return {"count": len(cases), "cases": cases}

@app.get("/api/cases/{case_id}")
def fetch_case(case_id: int):
    """
    Retrieves a single case record by ID.
    """
    case = get_case_by_id(case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case record not found.")
    return case

@app.delete("/api/cases/{case_id}")
def remove_case(case_id: int):
    """
    Deletes a case record from the database history.
    """
    case = get_case_by_id(case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case record not found.")
    delete_case(case_id)
    return {"status": "success", "message": f"Case {case_id} deleted."}

@app.get("/api/cases/export/csv")
def export_cases_csv(q: Optional[str] = Query(None, description="Search filter for cases to export")):
    """
    Exports cases to CSV.
    """
    cases = get_all_cases(search_query=q)
    if not cases:
        raise HTTPException(status_code=404, detail="No cases found to export.")
    
    # Convert list of dicts to Pandas DataFrame
    df = pd.DataFrame(cases)
    
    # Output to in-memory string buffer
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)
    
    # Return as text/csv response
    response = Response(content=csv_buffer.getvalue(), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=legal_cases_export.csv"
    return response

@app.get("/api/cases/{case_id}/download-pdf")
def download_case_pdf(case_id: int):
    """
    Generates and downloads a beautifully styled PDF of the legal analysis.
    """
    case = get_case_by_id(case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case record not found.")
    
    # Generate the PDF
    pdf_data = pdf_processor.generate_analysis_pdf(
        query=case["query"],
        analysis=case["analysis"],
        date_str=case["timestamp"]
    )
    
    return StreamingResponse(
        io.BytesIO(pdf_data),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=legal_analysis_{case_id}.pdf"}
    )
